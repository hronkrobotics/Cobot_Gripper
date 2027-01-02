"""ROS 2 node of OLGA Rail, OLGA Link and OLGA Iris. The board says which one it is.

Action    ~/gripper_cmd     control_msgs/action/GripperCommand, position = opening in m, max_effort = N on each finger.
                            OLGA Iris: the opening is the diameter of a round part between the three fingers
Services  ~/activate        std_srvs/srv/Trigger, once after power on. Does not open the fingers
          ~/stop            std_srvs/srv/Trigger, stand still. A grip stays a grip
          ~/park            std_srvs/srv/Trigger, the empty hand goes to where it may wait. Before a break and before the 24 V go off
Topics    joint_states      the joints that robot_state_publisher cannot work out by itself
          /diagnostics      once per second. ERROR with "SWITCH THE 24 V ... OFF": do it at once, the brake on the board is broken

Homing is not here, because somebody must look at the pads: cobot-gripper home rail (or link, or iris), once after the assembly.
"""
import threading
import time

import rclpy
from cobot_gripper import Gripper, GripperError
from cobot_gripper import gripper_registers as reg
from cobot_gripper.geometry import Model
from cobot_gripper.gripper import REST, SETTLE
from control_msgs.action import GripperCommand
from diagnostic_msgs.msg import DiagnosticArray, DiagnosticStatus, KeyValue
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Trigger


class GripperNode(Node):
    def __init__(self):
        super().__init__('cobot_gripper')
        self.port = self.param('port', '/dev/ttyACM0', 'serial device, socket://host:port, sim:rail, sim:link or sim:iris')
        self.slave = self.param('slave_id', reg.SLAVE_ID, 'Modbus id of the gripper')
        self.models = self.param('models', '', 'folder with rail/, link/ and iris/, empty = package cobot_gripper_robots')
        self.use_joint = self.param('goal_is_joint', False, 'goals are the value of the leading joint, for MoveIt')
        self.period = 1 / self.param('rate', 20.0, 'status reads per second, keep it above 2')
        self.param('speed', 60.0, 'mm/s of each finger')
        self.param('force', 30.0, 'N on each finger, used when a goal has max_effort 0')
        self.param('part_width', 0.0, 'mm, how wide the part is, 0 = not known')

        self.gripper = None                  # open connection
        self.kind = None                     # GripperType
        self.model = None                    # joint table, None without the model files
        self.status = None                   # last status, None without a connection
        self.error = None                    # last connection error, '' if all is well
        self.goal = None                     # newest action goal
        self.warnings = []                   # texts for people, renewed once per second
        self.stops = 0                       # calls of ~/stop
        self.lock = threading.Lock()         # one user of the serial port at a time

        self.joints = self.create_publisher(JointState, 'joint_states', 10)
        self.diagnostics = self.create_publisher(DiagnosticArray, '/diagnostics', 10)
        timers, calls = MutuallyExclusiveCallbackGroup(), ReentrantCallbackGroup()
        self.create_timer(self.period, self.poll, timers)
        self.create_timer(1.0, self.diagnose, timers)
        self.create_service(Trigger, '~/activate', self.on_activate, callback_group=calls)
        self.create_service(Trigger, '~/stop', self.on_stop, callback_group=calls)
        self.create_service(Trigger, '~/park', self.on_park, callback_group=calls)
        self.server = ActionServer(self, GripperCommand, '~/gripper_cmd', self.execute, callback_group=calls,
                                   goal_callback=self.accept, cancel_callback=lambda _: CancelResponse.ACCEPT)

    def param(self, name, default, description):
        """Declare a parameter. 50 and 50.0 are both fine for a number."""
        value = self.declare_parameter(
            name, default, ParameterDescriptor(description=description, dynamic_typing=True)).value
        return type(default)(value)

    # ---- serial port ----
    def ask(self, action=Gripper.status):
        """Run action(gripper), then read the status. Connects if needed. Returns None without a gripper."""
        with self.lock:
            try:
                if self.gripper is None:
                    self.connect()
                self.status = action(self.gripper) or self.gripper.status()
                error = ''
            except OSError as e:                          # no such port, cable pulled, no 24 V
                self.close()
                error = str(e)
            if error != self.error:
                if error:
                    self.get_logger().error(error)
                else:
                    self.get_logger().info(f'connected to {self.port}: {self.kind.name.lower()} gripper, {self.status}')
            self.error = error
            return self.status

    def connect(self):
        options = {} if self.port.split(':')[0] == 'sim' else {'slave': self.slave}
        self.gripper = Gripper(self.port, **options)
        s = self.gripper.status()
        if s.ready and s.moving:                          # left over from a goal that was aborted
            self.gripper.stop()
        kind = self.gripper.type
        if kind != self.kind:
            self.kind, self.model = kind, self.load(kind)

    def load(self, kind):
        """The joint table of this gripper. Without it the action works, but there are no joint states."""
        if kind == reg.GripperType.NOT_SET:
            return None
        try:
            folder = self.models
            if not folder:
                from ament_index_python.packages import get_package_share_directory
                folder = get_package_share_directory('cobot_gripper_robots')
            return Model(f'{folder}/{kind.name.lower()}')
        except (OSError, ImportError, LookupError) as e:
            self.get_logger().error(f'no joint_states, the model of the {kind.name.lower()} gripper is missing: {e}')
            return None

    def close(self):
        if self.gripper:
            self.gripper.disconnect()
        self.gripper = self.status = None

    @property
    def stroke(self):
        """mm, fully open."""
        return reg.stroke_of(self.kind)

    @property
    def busy(self):
        s = self.status
        return s is not None and s.moving

    def poll(self):
        s = self.ask()
        if s and s.mm is not None and self.model:         # mm is None before the activation
            message = JointState(name=list(self.model.published), position=[self.model.value(j, s.mm) for j in self.model.published])
            message.header.stamp = self.get_clock().now().to_msg()
            self.joints.publish(message)

    # ---- action ----
    def accept(self, request):
        position, s, problem = request.command.position, self.status, ''
        if s is None:
            problem = f'no gripper on {self.port}'
        elif not s.ready:
            problem = f'{s}. Call ~/activate first'
        elif self.use_joint and not self.model:
            problem = 'goal_is_joint needs the model files'
        elif not self.use_joint and not -.001 <= position <= self.stroke / 1000 + .001:
            problem = f'{position} is outside 0 to {self.stroke / 1000}. Goals are the opening in m'
        elif self.use_joint and not self.in_reach(position):
            problem = f'{position} is outside the limits of {self.model.lead}'
        if problem:
            self.get_logger().error('goal rejected: ' + problem)
        return GoalResponse.REJECT if problem else GoalResponse.ACCEPT

    def in_reach(self, value):
        ends = sorted(self.model.value(self.model.lead, mm) for mm in (0, self.stroke))
        slack = (ends[1] - ends[0]) / 100
        return ends[0] - slack <= value <= ends[1] + slack

    def execute(self, goal):
        command = goal.request.command
        mm = self.model.opening(command.position) if self.use_joint else command.position * 1000
        speed, force, width = (float(self.get_parameter(n).value) for n in ('speed', 'force', 'part_width'))
        if command.max_effort > 0:
            force = min(max(command.max_effort, reg.FORCE_MIN), reg.FORCE_MAX)

        stops = self.stops

        def start(gripper):
            if self.stops != stops:                       # ~/stop came while this goal waited for the port
                raise GripperError('stopped before it started')
            self.goal = goal                              # older goals see this and end
            return gripper.move(min(max(mm, 0.0), self.stroke), speed, force, width, wait=False)
        try:
            self.ask(start)
        except (GripperError, ValueError) as e:           # not active any more, too hot, or a parameter out of range
            self.get_logger().error(str(e))
            goal.abort()
            return GripperCommand.Result()
        settled = None                                    # a held part: the force needs a moment after the first touch
        while self.goal is goal and not goal.is_cancel_requested:
            s = self.status
            settled = (settled or time.perf_counter() + SETTLE) if s and s.holding else None
            if not self.busy and (settled is None or time.perf_counter() > settled):
                break
            goal.publish_feedback(self.report(GripperCommand.Feedback(), force))
            time.sleep(self.period)

        if self.status and self.status.holding:           # what it really does: less than asked if the opening or the heat allow no more
            force = self.read(lambda g: g.details()['FORCE'], force)
        s, result = self.status, self.report(GripperCommand.Result(), force)
        if goal.is_cancel_requested:
            if self.goal is goal:
                self.ask(Gripper.stop)
            goal.canceled()
        elif self.goal is goal and s and (s.arrived or s.holding):
            goal.succeed()
        else:
            goal.abort()                                  # newer goal, ~/stop, fault, blocked while opening or lost connection
        return result

    def report(self, message, force):
        """Fill in a feedback or result. effort is the force that was asked for, at the end the one calculated from the motor current."""
        s = self.status
        if s and s.mm is not None:
            message.position = self.model.value(self.model.lead, s.mm) if self.use_joint else s.mm / 1000
            message.stalled = s.holding
            message.reached_goal = s.arrived
            message.effort = float(force) if s.holding else 0.0
        return message

    # ---- services ----
    def on_activate(self, _, response):
        self.ask(lambda g: g.activate(wait=False))
        while self.busy:
            time.sleep(self.period)
        s = self.status
        response.success = bool(s and s.ready)
        more = self.more() if response.success else {}
        held = more.get('holding') == 'yes'
        response.message = str(s) + (', holding a part' if held else ', parked' if more.get('parked') == 'yes' else '') if response.success else self.reason()
        return response

    def on_stop(self, _, response):
        self.stops += 1
        s = self.ask(Gripper.stop)
        response.success = s is not None
        response.message = str(s or self.error)
        return response

    def on_park(self, _, response):
        self.stops += 1                                   # goals that still wait for the port do not start any more
        self.goal = None                                  # a running one ends
        try:
            self.ask(lambda g: g.park(float(self.get_parameter('speed').value), wait=False) and None)
        except (GripperError, ValueError) as e:           # a part is held, not active
            response.message = str(e)
            return response
        end = None
        while self.busy or end is None or time.perf_counter() < end:
            if not self.busy:
                end = end or time.perf_counter() + REST
                if self.kind != reg.GripperType.LINK or self.read(lambda g: g.parked, False):
                    break
            time.sleep(self.period)
        s = self.status
        parked = self.kind == reg.GripperType.LINK and bool(self.read(lambda g: g.parked, False))
        response.success = bool(s and s.ready and not s.blocked) and (parked or self.kind != reg.GripperType.LINK)
        response.message = (self.error or self.reason() if not s or not s.ready else 'parked, stays open without power' if parked else
                            'may wait here, but this gripper cannot park: without the 24 V its fingers close' if response.success else
                            f'does not stand parked: {s}. Without the 24 V the fingers close')
        return response

    def read(self, question, other):
        """question(gripper), or other if nobody answers."""
        with self.lock:
            try:
                return question(self.gripper) if self.gripper else other
            except (OSError, GripperError):               # poll() and diagnose() report it
                return other

    def reason(self):
        with self.lock:
            try:
                return self.gripper.reason() if self.gripper else self.error
            except OSError as e:
                return str(e)

    # ---- diagnostics ----
    def diagnose(self):
        s = self.status
        report = DiagnosticStatus(name='cobot_gripper', hardware_id=self.port)
        if s is None:
            report.level, report.message = DiagnosticStatus.ERROR, self.error or 'not connected yet'
        else:
            report.level = (DiagnosticStatus.ERROR if s.failed else
                            DiagnosticStatus.OK if s.ready and not s.fault else DiagnosticStatus.WARN)
            report.message = str(s) if s.ready or s.moving else self.reason()
            more = self.more()
            report.values = [KeyValue(key=k, value=v) for k, v in more.items()]
            if self.warnings:
                report.message = '; '.join(([report.message] if s.ready else []) + self.warnings)
                if 'yes' in (more.get('limited'), more.get('heat_warning'), more.get('switch_off_24v')):
                    report.level = max(report.level, DiagnosticStatus.WARN)        # only standing open is no reason yet
        message = DiagnosticArray(status=[report])
        message.header.stamp = self.get_clock().now().to_msg()
        self.diagnostics.publish(message)

    def more(self):
        """Everything from the second half of the status registers and from the reserve, as text. Also sets self.warnings."""
        def everything(g):
            d = g.details()
            r = g.reserve(d['GRIPPER_TYPE'])
            return d, r, g.warnings(d, r)
        values, reserve, self.warnings = self.read(everything, ({}, None, []))
        if not values:
            return {}
        kind = reg.GripperType(values['GRIPPER_TYPE'])
        if kind != self.kind:                             # homed while this node was running
            self.kind, self.model = kind, self.load(kind)
        words = {k: reg.text(v) for k, v in values.items() if type(v) in reg.TEXTS} | {'GRIPPER_TYPE': self.kind.name if self.kind is not None else ''}
        flags = {k.lower(): 'yes' if values[k] else 'no' for k in ('HOLDING', 'PART_LOST', 'LIMITED', 'PARKED', 'HEAT_WARNING', 'LONG_HOLD', 'SWITCH_OFF_24V')}
        flags |= {k: 'not known' if v is None else f'{v:g}' for k, v in vars(reserve).items()}
        return flags | {k.lower(): words.get(k) or ('not known' if v is None else f'{v:g}') for k, v in values.items() if k in reg.VALUES}


def main():
    rclpy.init()
    node = GripperNode()
    try:
        rclpy.spin(node, MultiThreadedExecutor(num_threads=4))
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node.busy:
            node.ask(Gripper.stop)
        with node.lock:
            node.close()                                  # a grip stays a grip
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
