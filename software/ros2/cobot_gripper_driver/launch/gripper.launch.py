"""Starts the gripper driver.

    ros2 launch cobot_gripper_driver gripper.launch.py port:=/dev/ttyACM0
    ros2 launch cobot_gripper_driver gripper.launch.py port:=sim:link view:=link      no hardware, with the model in RViz
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def view(context):
    """The gripper alone in RViz."""
    kind = LaunchConfiguration('view').perform(context)
    if kind == 'none':
        return []
    folder = LaunchConfiguration('models').perform(context) or FindPackageShare('cobot_gripper_robots').perform(context)
    with open(f'{folder}/{kind}/{kind}_ros.urdf', encoding='utf-8') as f:
        text = f.read()
    return [Node(package='robot_state_publisher', executable='robot_state_publisher',
                 parameters=[{'robot_description': ParameterValue(text, value_type=str)}]),
            Node(package='rviz2', executable='rviz2', arguments=['-f', 'flange'])]


def generate_launch_description():
    config = PathJoinSubstitution([FindPackageShare('cobot_gripper_driver'), 'config', 'gripper.yaml'])

    def text(name):
        return ParameterValue(LaunchConfiguration(name), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='/dev/ttyACM0', description='serial device, socket://host:port, sim:rail, sim:link or sim:iris'),
        DeclareLaunchArgument('config', default_value=config, description='parameter file'),
        DeclareLaunchArgument('models', default_value='', description='folder with rail/, link/ and iris/, default: package cobot_gripper_robots'),
        DeclareLaunchArgument('view', default_value='none', choices=['none', 'rail', 'link', 'iris'], description='show this gripper in RViz'),
        Node(package='cobot_gripper_driver', executable='gripper_node', name='cobot_gripper', output='screen',
             parameters=[LaunchConfiguration('config'), {'port': text('port'), 'models': text('models')}]),
        OpaqueFunction(function=view),
    ])
