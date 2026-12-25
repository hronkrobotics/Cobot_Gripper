"""Small stand-ins for rclpy and the message packages, so the node can run without ROS.

Messages have only the official fields and check the types, like the real Python messages do.
This tests the logic of the node. It does not replace a run in ROS.
"""
import sys
import threading
import time
from types import ModuleType, SimpleNamespace


def message(name, constants=(), /, **fields):
    """Message class. A field is a type, or [type] for a list."""
    def fits(value, kind):
        if isinstance(kind, list):
            return isinstance(value, list) and all(isinstance(v, kind[0]) for v in value)
        return isinstance(value, kind)

    class Message:
        __slots__ = tuple(fields)

        def __init__(self, **values):
            for key, kind in fields.items():
                setattr(self, key, values.pop(key, [] if isinstance(kind, list) else kind()))
            assert not values, f'{name} has no field {list(values)}'

        def __setattr__(self, key, value):
            assert key in fields, f'{name} has no field {key}'
            assert fits(value, fields[key]), f'{name}.{key} got {value!r}'
            object.__setattr__(self, key, value)

    Message.__name__ = name
    for key, value in dict(constants).items():
        setattr(Message, key, value)
    return Message


Time = message('Time', sec=int, nanosec=int)
Header = message('Header', stamp=Time, frame_id=str)
JointState = message('JointState', header=Header, name=[str], position=[float], velocity=[float], effort=[float])
KeyValue = message('KeyValue', key=str, value=str)
DiagnosticStatus = message('DiagnosticStatus', {'OK': b'\0', 'WARN': b'\1', 'ERROR': b'\2', 'STALE': b'\3'},
                           level=bytes, name=str, message=str, hardware_id=str, values=[KeyValue])
DiagnosticArray = message('DiagnosticArray', header=Header, status=[DiagnosticStatus])
ParameterDescriptor = message('ParameterDescriptor', description=str, dynamic_typing=bool)
Command = message('GripperCommand', position=float, max_effort=float)
STATE = dict(position=float, effort=float, stalled=bool, reached_goal=bool)
GripperCommand = SimpleNamespace(Goal=message('Goal', command=Command), Feedback=message('Feedback', **STATE),
                                 Result=message('Result', **STATE))
Trigger = SimpleNamespace(Request=message('Request'), Response=message('Response', success=bool, message=str))


class Node:
    overrides = {}                       # parameter values for the next node

    def __init__(self, name):
        self.name, self.topics, self.services, self.actions, self.log = name, {}, {}, {}, []
        self.alive = True

    def declare_parameter(self, name, value, descriptor):
        assert isinstance(descriptor, ParameterDescriptor)
        self.values = getattr(self, 'values', {}) | {name: self.overrides.get(name, value)}
        return self.get_parameter(name)

    def get_parameter(self, name):
        return SimpleNamespace(value=self.values[name])

    def create_publisher(self, kind, topic, depth):
        sent = self.topics[topic] = []

        def publish(message):
            assert isinstance(message, kind)
            sent.append(message)
        return SimpleNamespace(publish=publish)

    def create_timer(self, period, callback, callback_group):
        def run():
            while self.alive:
                with callback_group.lock:
                    callback()
                time.sleep(period)
        threading.Thread(target=run, daemon=True).start()

    def create_service(self, kind, name, callback, *, callback_group):
        self.services[name] = lambda: callback(kind.Request(), kind.Response())

    def get_clock(self):
        return SimpleNamespace(now=lambda: SimpleNamespace(to_msg=Time))

    def get_logger(self):
        return SimpleNamespace(info=self.log.append, error=self.log.append)

    def destroy_node(self):
        self.alive = False


class Goal:
    """Goal handle with the state machine of the real one."""

    def __init__(self, request):
        self.request, self.state, self.feedback, self.result = request, 'executing', [], None

    @property
    def is_cancel_requested(self):
        return self.state == 'canceling'

    def publish_feedback(self, message):
        assert isinstance(message, GripperCommand.Feedback)
        self.feedback.append(message)

    def _end(self, state, allowed):
        assert self.state in allowed, f'{self.state} to {state}'
        self.state = state

    def succeed(self):
        self._end('succeeded', ('executing', 'canceling'))

    def abort(self):
        self._end('aborted', ('executing', 'canceling'))

    def canceled(self):
        self._end('canceled', ('canceling',))

    def cancel(self):
        self._end('canceling', ('executing',))

    def wait(self):
        self.thread.join(20)
        assert isinstance(self.result, GripperCommand.Result)
        return self.state


class ActionServer:
    def __init__(self, node, kind, name, execute_callback, *, callback_group, goal_callback, cancel_callback):
        self.execute, self.accept = execute_callback, goal_callback
        assert cancel_callback(None) == 'accept'
        node.actions[name] = self.send

    def send(self, position, max_effort=0.0):
        """Send a goal. Returns its handle, or None if it was rejected."""
        goal = Goal(GripperCommand.Goal(command=Command(position=position, max_effort=max_effort)))
        if self.accept(goal.request) != 'accept':
            return None

        def run():
            goal.result = self.execute(goal)
        goal.thread = threading.Thread(target=run, daemon=True)
        goal.thread.start()
        return goal


class Group:
    def __init__(self):
        self.lock = threading.Lock()


def install():
    """Put the stand-ins where the node imports them from."""
    def spin(node, executor):
        raise KeyboardInterrupt
    answer = SimpleNamespace(ACCEPT='accept', REJECT='reject')
    modules = {
        'rclpy': dict(init=lambda: None, spin=spin, try_shutdown=lambda: None),
        'rclpy.node': dict(Node=Node),
        'rclpy.action': dict(ActionServer=ActionServer, CancelResponse=answer, GoalResponse=answer),
        'rclpy.callback_groups': dict(MutuallyExclusiveCallbackGroup=Group, ReentrantCallbackGroup=Group),
        'rclpy.executors': dict(ExternalShutdownException=type('ExternalShutdownException', (Exception,), {}),
                                MultiThreadedExecutor=lambda num_threads: None),
        'control_msgs.action': dict(GripperCommand=GripperCommand),
        'diagnostic_msgs.msg': dict(DiagnosticArray=DiagnosticArray, DiagnosticStatus=DiagnosticStatus,
                                    KeyValue=KeyValue),
        'rcl_interfaces.msg': dict(ParameterDescriptor=ParameterDescriptor),
        'sensor_msgs.msg': dict(JointState=JointState),
        'std_srvs.srv': dict(Trigger=Trigger),
    }
    for name, content in modules.items():
        parent = name.split('.')[0]
        sys.modules.setdefault(parent, ModuleType(parent))
        module = sys.modules[name] = ModuleType(name) if '.' in name else sys.modules[parent]
        vars(module).update(content)
