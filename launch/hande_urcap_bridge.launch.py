from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    args = [
        DeclareLaunchArgument('robot_ip', default_value='10.18.1.106',
                              description='UR controller IP (the URCap serves port 63352 there)'),
        DeclareLaunchArgument('port', default_value='63352',
                              description='URCap socket port'),
        DeclareLaunchArgument('auto_activate', default_value='false',
                              description='activate at start-up (fingers close and open once)'),
        DeclareLaunchArgument('tf_prefix', default_value='',
                              description='prefix for the finger joint names'),
        DeclareLaunchArgument('speed', default_value='128',
                              description='finger speed, 0-255'),
        DeclareLaunchArgument('default_effort', default_value='50.0',
                              description='grip force in N when a goal has no effort'),
        DeclareLaunchArgument('pos_open', default_value='0',
                              description='URCap position count at fully open'),
        DeclareLaunchArgument('pos_closed', default_value='255',
                              description='URCap position count at fully closed'),
        DeclareLaunchArgument('goal_timeout', default_value='5.0',
                              description='maximum seconds for a gripper move'),
        DeclareLaunchArgument('publish_rate', default_value='20.0',
                              description='joint-state publish rate in Hz'),
    ]
    bridge = Node(
        package='hande_urcap_bridge', executable='hande_urcap_bridge.py', output='screen',
        parameters=[{
            'robot_ip': LaunchConfiguration('robot_ip'),
            'port': ParameterValue(LaunchConfiguration('port'), value_type=int),
            'auto_activate': ParameterValue(LaunchConfiguration('auto_activate'), value_type=bool),
            'tf_prefix': LaunchConfiguration('tf_prefix'),
            'speed': ParameterValue(LaunchConfiguration('speed'), value_type=int),
            'default_effort': ParameterValue(LaunchConfiguration('default_effort'), value_type=float),
            'pos_open': ParameterValue(LaunchConfiguration('pos_open'), value_type=int),
            'pos_closed': ParameterValue(LaunchConfiguration('pos_closed'), value_type=int),
            'goal_timeout': ParameterValue(LaunchConfiguration('goal_timeout'), value_type=float),
            'publish_rate': ParameterValue(LaunchConfiguration('publish_rate'), value_type=float),
        }])
    return LaunchDescription(args + [bridge])
