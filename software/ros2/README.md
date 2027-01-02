# ROS 2 Humble

A driver with the usual `GripperCommand` action, for OLGA Link, OLGA Rail and OLGA Iris.

> **Not run in ROS yet**: [what was checked](#what-was-checked). Springs close the fingers without power, so hands out. Not a safety device. [All warnings](../README.md)

**On a Dobot V3 controller** the wrist port is not a serial device for the PC, so this node cannot use it. Take +24 V and GND from wrist pins 5 and 8, and run A and B along the arm to a USB to RS485 adapter.

## Quick start, no hand needed

    mkdir -p ~/ws/src && cd ~/ws/src
    git clone https://github.com/hronkrobotics/Cobot_Gripper cobot_gripper
    pip install ./cobot_gripper/software/host
    cd .. && rosdep install --from-paths src/cobot_gripper/software/ros2 src/cobot_gripper/dev/simulation/robots --ignore-src -y
    colcon build --base-paths src/cobot_gripper/software/ros2 src/cobot_gripper/dev/simulation/robots
    source install/setup.bash

    ros2 launch cobot_gripper_driver gripper.launch.py port:=sim:link view:=link

RViz opens empty: Add > RobotModel, topic `/robot_description`. In a second terminal:

    source ~/ws/install/setup.bash
    ros2 service call /cobot_gripper/activate std_srvs/srv/Trigger
    ros2 action send_goal /cobot_gripper/gripper_cmd control_msgs/action/GripperCommand "{command: {position: 0.05, max_effort: 15.0}}"

For OLGA Rail: `port:=sim:rail view:=rail`. For OLGA Iris: `port:=sim:iris view:=iris`.

## With a real hand

It must be tested and homed on a PC first ([how to see that](../host/README.md#with-a-hand)). The node never does the homing, because somebody must look at the fingers. Wiring: the page of your robot, [UR](../robot/ur/README.md) or [Dobot](../robot/dobot_cr3/README.md).

1. `ros2 launch cobot_gripper_driver gripper.launch.py port:=/dev/ttyUSB0 view:=link`
2. Call activate and send a goal, as above.

| Connection | `port:=` |
|---|---|
| USB cable to the gripper, its 5 V wire cut | `/dev/ttyACM0` (default) |
| USB to RS485 adapter | `/dev/ttyUSB0` |
| UR e-Series tool port, URCap forwarder | `socket://ROBOT_IP:54321` |
| the same through the UR driver with `use_tool_communication:=true` | `/tmp/ttyUR` |
| simulated | `sim:rail`, `sim:link`, `sim:iris`, or `socket://127.0.0.1:5020` with `cobot-gripper sim link --part 60` |

If the port is not allowed: `sudo usermod -aG dialout $USER`, then log in again.

## The driver

| Name | Type | Notes |
|---|---|---|
| `/cobot_gripper/activate` | service, `std_srvs/Trigger` | once after power on. Does not open the fingers, a held part stays held |
| `/cobot_gripper/stop` | service, `std_srvs/Trigger` | the fingers stand still, a grip stays a grip, a running goal is aborted |
| `/cobot_gripper/park` | service, `std_srvs/Trigger` | the empty hand goes to where it may wait for ever. **Call it before a long break, before you switch the robot off, and before you press the stop button on purpose.** OLGA Link then stays open without power. OLGA Rail and OLGA Iris cannot do that, the answer says so. Refused while a part is held |
| `/cobot_gripper/gripper_cmd` | action, `control_msgs/GripperCommand` | `position` = opening in **meters**, on OLGA Iris only 0.01 more than the part. `max_effort` = N on each finger, 5 to 100, 0 = use the parameter `force` |
| `/joint_states` | `sensor_msgs/JointState` | the leading joint, and those that do not follow it by a fixed ratio. `robot_state_publisher` adds the others |
| `/diagnostics` | `diagnostic_msgs/DiagnosticArray` | once per second: state, fault and its reason, supply voltage, temperature, type, and as yes or no `holding`, `part_lost`, `limited`, `parked`, `heat_warning`, `switch_off_24v`. Also `heat` in %, `wait_opening` and `possible_force`. **Watch `holding` and `part_lost` while the arm carries a part:** the result of the goal is older |

The action has no field for speed or for the width of the part. They are parameters and count for the next goal:

    ros2 param set /cobot_gripper speed 100.0
    ros2 param set /cobot_gripper part_width 60.0

A goal succeeds when the fingers reach the opening (`reached_goal`) or hold a part (`stalled`). It is aborted by a newer goal, the stop service, a fault, something in the way while opening, or a lost connection. `effort` in the result is the force on each finger, calculated from the motor current. Nothing measures it. It is less than you asked for if the part is too wide for that force or the motor is warm, `limited` is then `yes`.

**Level ERROR with the text "SWITCH THE 24 V OF THE GRIPPER OFF NOW":** the brake on the gripper board is broken and gets very hot. The node cannot switch the 24 V. Let your robot program do it when it sees `switch_off_24v` = `yes`, for example with the `set_io` service of the UR driver.

**"no reply from the gripper" for more than 4 s** needs the same: switch the 24 V off. Nobody commands the motor any more then. The node only reports it and goes on asking, so your robot program has to watch it. Why: [rule 6](../robot/README.md#the-same-rules-on-every-robot).

All parameters with their units are in `cobot_gripper_driver/config/gripper.yaml`.

## On a robot arm

The root link of the model is `flange`, all joints are 0 when the gripper is closed, `tcp` is between the fingertips when closed. The tips of OLGA Link move about 20 mm toward the robot while it opens fully, and forward again while it closes. The model does that by itself. For your own sums: `cobot_gripper.geometry.tip_height()`. Mass and center of mass for the robot: `cobot-gripper load link`.

**Many arms already have a link called `flange`, the one of the UR packages for example.** To only look at both together, start a second `robot_state_publisher` with the parameter `frame_prefix: gripper/` and tie them:

    ros2 run tf2_ros static_transform_publisher --frame-id tool0 --child-frame-id gripper/flange

For MoveIt you need one model: copy the URDF, rename its `flange` to `gripper_flange`, include it in the xacro of your robot and add a fixed joint from `tool0` to it.

MoveIt sends the value of the leading joint, not the opening. Set `goal_is_joint: true` in the config file and use the leading joint:

    moveit_simple_controller_manager:
      controller_names: [cobot_gripper]
      cobot_gripper:
        type: GripperCommand
        action_ns: gripper_cmd
        default: true
        joints: [jawR_joint]     # OLGA Rail. OLGA Link: inR_joint. OLGA Iris: arm1_joint

Let the setup assistant switch off collision checks between the gripper's own links.

## The packages

| Package | Where | What it does |
|---|---|---|
| `cobot_gripper_driver` | here | node for the real or the simulated hand: action, joint states, diagnostics, services |
| `cobot_gripper_robots` | [dev/simulation/robots](../../dev/simulation/robots/README.md) | the robot models, made from the CAD: `rail/`, `link/`, `iris/` |

**The model folders `rail/`, `link/` and `iris/` come from the CAD.** If one is missing: `python mechanical/cadkit/export_robot.py rail` (or `link`, or `iris`). Without it the action works, only `joint_states` stays empty. If you do not want the whole repository in the workspace, copy the one folder: `cp -r dev/simulation/robots ~/ws/src/cobot_gripper_robots`.

## What was checked

* The node with stand-ins for `rclpy` and the messages, against the simulated gripper, all three types: `python -m pytest cobot_gripper_driver`.
* If the models are there, the same command also checks that the joint names and limits in the tables fit the URDF, and that all meshes exist.
* Launch files, XML and YAML were only parsed. Building with colcon, RViz and MoveIt are **not tested**.
