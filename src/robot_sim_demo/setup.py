from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'robot_sim_demo'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.sdf')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Farm Robot Team',
    maintainer_email='developer@example.invalid',
    description='ROS 2 Jazzy farm robot simulation only: DDS, fake sensors, RViz, Gazebo.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'status_pub = robot_sim_demo.status_publisher:main',
            'status_sub = robot_sim_demo.status_subscriber:main',
            'fake_sensors = robot_sim_demo.fake_sensors:main',
            'track_adapter = robot_sim_demo.track_adapter:main',
            'action_server = robot_sim_demo.action_server:main',
            'action_client = robot_sim_demo.action_client:main',
        ],
    },
)
