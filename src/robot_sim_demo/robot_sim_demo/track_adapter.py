"""Simulation-only adapter: /cmd_vel -> left/right ON/OFF + quantized Gazebo Twist.

This is not hardware motor control, odometry, or safety certification.
"""
import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import UInt8MultiArray
from robot_sim_demo.control_logic import TrackState, select_tracks, approximate_twist


class TrackAdapter(Node):
    DEADMAN_SECONDS = 0.5

    def __init__(self):
        super().__init__('track_adapter')
        self.onoff_pub = self.create_publisher(UInt8MultiArray, '/tracks/onoff', 10)
        self.gazebo_pub = self.create_publisher(Twist, '/sim/cmd_vel', 10)
        self.create_subscription(Twist, '/cmd_vel', self.on_command, 10)
        self.last_command_at = 0.0
        self.left = 0
        self.right = 0
        self.create_timer(0.1, self.tick)

    def on_command(self, msg):
        self.last_command_at = time.monotonic()
        state = select_tracks(msg.linear.x, msg.angular.z)
        self.left, self.right = state.left, state.right

    def tick(self):
        if time.monotonic() - self.last_command_at > self.DEADMAN_SECONDS:
            self.left, self.right = 0, 0

        state = UInt8MultiArray()
        state.data = [self.left, self.right]  # left, right; each 0 or 1
        self.onoff_pub.publish(state)

        # Toy movement approximation for Gazebo DiffDrive, not motor physics.
        twist = Twist()
        twist.linear.x, twist.angular.z = approximate_twist(
            TrackState(self.left, self.right)
        )
        self.gazebo_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = TrackAdapter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
