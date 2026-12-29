"""ROS-only dummy LiDAR + GNSS + IMU + odometry, no Gazebo dependency."""
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='robot_sim_demo', executable='fake_sensors', output='screen'),
        Node(package='robot_sim_demo', executable='track_adapter', output='screen'),
        Node(
            package='tf2_ros', executable='static_transform_publisher',
            arguments=['--x', '0.18', '--y', '0', '--z', '0.10',
                       '--frame-id', 'base_link', '--child-frame-id', 'laser'],
            output='screen',
        ),
        Node(
            package='tf2_ros', executable='static_transform_publisher',
            arguments=['--x', '-0.08', '--y', '0', '--z', '0.14',
                       '--frame-id', 'base_link', '--child-frame-id', 'gnss'],
            output='screen',
        ),
    ])
