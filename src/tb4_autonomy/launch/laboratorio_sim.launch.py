"""Inicia el laboratorio reconstruido y TurtleBot4 estándar en ROS 2 Humble.

Este lanzamiento mantiene el mundo personalizado fuera de /opt/ros/humble.
No inicia AMCL, SLAM, Nav2 ni RViz2: primero valida control y sensores.
"""
from pathlib import Path
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable, SetLaunchConfiguration
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    laboratorio = Path(get_package_share_directory('tb4_autonomy')) / 'worlds'
    mundo = laboratorio / 'laboratorio.sdf'
    if not mundo.is_file():
        raise FileNotFoundError(f'Falta el mundo de Gazebo: {mundo}')

    tb_bringup = Path(get_package_share_directory('turtlebot4_ignition_bringup'))
    tb_description = Path(get_package_share_directory('turtlebot4_description'))
    create_description = Path(get_package_share_directory('irobot_create_description'))
    create_bringup = Path(get_package_share_directory('irobot_create_ignition_bringup'))
    tb_gui = Path(get_package_share_directory('turtlebot4_ignition_gui_plugins'))
    create_gui = Path(get_package_share_directory('irobot_create_ignition_plugins'))
    ros_ign = Path(get_package_share_directory('ros_ign_gazebo'))

    recursos = [
        str(laboratorio),
        str(tb_bringup / 'worlds'),
        str(create_bringup / 'worlds'),
        str(tb_description.parent.resolve()),
        str(create_description.parent.resolve()),
    ]
    if os.environ.get('IGN_GAZEBO_RESOURCE_PATH'):
        recursos.append(os.environ['IGN_GAZEBO_RESOURCE_PATH'])

    gui_plugins = [str(tb_gui / 'lib'), str(create_gui / 'lib')]
    if os.environ.get('IGN_GUI_PLUGIN_PATH'):
        gui_plugins.append(os.environ['IGN_GUI_PLUGIN_PATH'])

    gui_config = tb_bringup / 'gui' / 'standard' / 'gui.config'
    ign_args = PythonExpression([
        repr('laboratorio.sdf -r -v 4 -s'),
        " if '", LaunchConfiguration('headless'),
        "' == 'true' else ",
        repr(f'laboratorio.sdf -r -v 4 --gui-config {gui_config}')
    ])

    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false',
                              choices=['true', 'false']),
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH', ':'.join(recursos)),
        SetEnvironmentVariable('IGN_GUI_PLUGIN_PATH', ':'.join(gui_plugins)),
        SetLaunchConfiguration('world', 'laboratorio'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(ros_ign / 'launch' / 'ign_gazebo.launch.py')),
            launch_arguments={'ign_args': ign_args}.items(),
        ),
        Node(
            package='ros_gz_bridge', executable='parameter_bridge',
            name='clock_bridge', output='screen',
            arguments=['/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock'],
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(tb_bringup / 'launch' / 'turtlebot4_spawn.launch.py')
            ),
            launch_arguments={
                'gazebo': 'ignition',
                'world': 'laboratorio',
                'model': 'standard',
                'x': '-0.950', 'y': '0.500', 'z': '0.1', 'yaw': '0.0',
                'rviz': 'false', 'localization': 'false',
                'slam': 'false', 'nav2': 'false', 'use_sim_time': 'true',
            }.items(),
        ),
    ])
