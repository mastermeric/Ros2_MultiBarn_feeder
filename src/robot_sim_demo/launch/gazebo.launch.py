"""Gazebo Harmonic virtual robot + ros_gz_bridge + ON/OFF adapter.

Simulation only. Do NOT start fake.launch.py at the same time.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('robot_sim_demo')
    gz_share = get_package_share_directory('ros_gz_sim')
    world = os.path.join(share, 'worlds', 'farm_demo.sdf')
    bridge_yaml = os.path.join(share, 'config', 'bridge.yaml')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gz_share, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': f'-r {world}',
            'on_exit_shutdown': 'true',
        }.items(),
    )

    return LaunchDescription([
        gazebo,
        Node(
            package='ros_gz_bridge', executable='parameter_bridge',
            name='ros_gz_bridge',
            parameters=[{'config_file': bridge_yaml, 'use_sim_time': True}],
            output='screen',
        ),
        Node(
            package='robot_sim_demo', executable='track_adapter',
            output='screen',
        ),
        Node(
            package='tf2_ros', executable='static_transform_publisher',
            arguments=['--x', '0.18', '--y', '0', '--z', '0.10',
                       '--frame-id', 'base_link', '--child-frame-id', 'laser'],
            output='screen',
        ),
    ])
