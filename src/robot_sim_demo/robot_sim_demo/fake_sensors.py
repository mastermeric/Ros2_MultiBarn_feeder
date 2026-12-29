"""ROS-only dummy data to learn LaserScan, Odometry, IMU, NavSatFix and TF.

Do not run simultaneously with gazebo.launch.py: both publish /scan, /odom, /tf.
The obstacle is deliberately a synthetic reading; not a geometric world.
"""
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, LaserScan, NavSatFix, NavSatStatus
from std_msgs.msg import UInt8MultiArray
from std_srvs.srv import SetBool
from tf2_ros import TransformBroadcaster


def yaw_quaternion(yaw):
    return math.sin(yaw / 2.0), math.cos(yaw / 2.0)


class FakeSensors(Node):
    def __init__(self):
        super().__init__('fake_sensors')
        self.scan_pub = self.create_publisher(LaserScan, '/scan', qos_profile_sensor_data)
        self.imu_pub = self.create_publisher(Imu, '/imu', qos_profile_sensor_data)
        self.fix_pub = self.create_publisher(NavSatFix, '/fix', qos_profile_sensor_data)
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self.tf = TransformBroadcaster(self)
        self.create_subscription(UInt8MultiArray, '/tracks/onoff', self.on_tracks, 10)
        self.create_service(SetBool, '/demo/set_motion', self.set_motion)

        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0
        self.left = 0
        self.right = 0
        self.movement_enabled = True
        self.dt = 0.1
        self.create_timer(self.dt, self.tick)

    def on_tracks(self, msg):
        if len(msg.data) >= 2:
            self.left, self.right = int(msg.data[0]), int(msg.data[1])

    def set_motion(self, req, res):
        self.movement_enabled = bool(req.data)
        res.success = True
        res.message = 'Fake movement enabled' if req.data else 'Fake movement paused'
        return res

    def tick(self):
        stamp = self.get_clock().now().to_msg()
        left = self.left if self.movement_enabled else 0
        right = self.right if self.movement_enabled else 0
        v = 0.125 * (left + right)
        w = 0.65 * (right - left)
        self.yaw += w * self.dt
        self.x += v * math.cos(self.yaw) * self.dt
        self.y += v * math.sin(self.yaw) * self.dt
        qz, qw = yaw_quaternion(self.yaw)

        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.orientation.z = qz
        odom.pose.pose.orientation.w = qw
        odom.twist.twist.linear.x = v
        odom.twist.twist.angular.z = w
        self.odom_pub.publish(odom)

        transform = TransformStamped()
        transform.header.stamp = stamp
        transform.header.frame_id = 'odom'
        transform.child_frame_id = 'base_link'
        transform.transform.translation.x = self.x
        transform.transform.translation.y = self.y
        transform.transform.rotation.z = qz
        transform.transform.rotation.w = qw
        self.tf.sendTransform(transform)

        scan = LaserScan()
        scan.header.stamp = stamp
        scan.header.frame_id = 'laser'
        scan.angle_min = -math.pi
        scan.angle_max = math.pi
        scan.angle_increment = math.pi / 180.0
        scan.time_increment = 0.0
        scan.scan_time = self.dt
        scan.range_min = 0.15
        scan.range_max = 10.0
        scan.ranges = [4.0] * 361
        # Fake obstacle directly ahead: a few rays at 2.0 m.
        for idx in range(178, 183):
            scan.ranges[idx] = 2.0
        self.scan_pub.publish(scan)

        imu = Imu()
        imu.header.stamp = stamp
        imu.header.frame_id = 'base_link'
        imu.orientation.z = qz
        imu.orientation.w = qw
        imu.angular_velocity.z = w
        imu.linear_acceleration.z = 9.81  # illustrative stationary gravity
        self.imu_pub.publish(imu)

        fix = NavSatFix()
        fix.header.stamp = stamp
        fix.header.frame_id = 'gnss'
        fix.status.status = NavSatStatus.STATUS_FIX
        fix.status.service = NavSatStatus.SERVICE_GPS
        # Arbitrary demo origin; NOT a live GPS measurement and NOT RTK FIX.
        fix.latitude = 41.0 + (self.y / 111_000.0)
        fix.longitude = 29.0 + (self.x / (111_000.0 * math.cos(math.radians(41))))
        fix.altitude = 0.0
        self.fix_pub.publish(fix)


def main(args=None):
    rclpy.init(args=args)
    node = FakeSensors()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
