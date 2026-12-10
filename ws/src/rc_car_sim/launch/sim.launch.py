from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (Command, LaunchConfiguration,
                                  PathJoinSubstitution, PythonExpression)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('rc_car_sim')
    xacro_file = PathJoinSubstitution([pkg, 'urdf', 'rc_car.urdf.xacro'])
    world_file = PathJoinSubstitution([pkg, 'worlds', 'track.sdf'])
    bridge_cfg = PathJoinSubstitution([pkg, 'config', 'bridge.yaml'])
    rviz_cfg = PathJoinSubstitution([pkg, 'config', 'rc_car.rviz'])

    gui = LaunchConfiguration('gui')
    rviz = LaunchConfiguration('rviz')

    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    # "-r": start running, "-s": server only (no Gazebo window)
    gz_flags = PythonExpression(["'-r -v 2 ' + ('' if '", gui, "' == 'true' else '-s ')"])
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py'])),
        launch_arguments={'gz_args': [gz_flags, world_file]}.items())

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
        output='screen')

    spawn = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'rc_car', '-topic', 'robot_description',
                   '-x', '-1.0', '-y', '-1.6', '-z', '0.06', '-Y', '0.0'],
        output='screen')

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': bridge_cfg}],
        output='screen')

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_cfg],
        parameters=[{'use_sim_time': True}],
        condition=IfCondition(rviz),
        output='screen')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true',
                              description='Open the Gazebo window (false = headless)'),
        DeclareLaunchArgument('rviz', default_value='true',
                              description='Open RViz2'),
        gz_sim,
        robot_state_publisher,
        spawn,
        bridge,
        rviz_node,
    ])