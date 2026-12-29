"""Small DDS publisher: similar to sending a JSON status over TCP, but via ROS topic."""
import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class StatusPublisher(Node):
    def __init__(self):
        super().__init__('status_publisher')
        self.publisher = self.create_publisher(String, '/demo/status', 10)
        self.sequence = 0
        self.create_timer(1.0, self.publish_status)

    def publish_status(self):
        data = {
            'schema_version': 1,
            'robot_id': 'farm-sim-01',
            'sequence': self.sequence,
            'mode': 'SIMULATION',
            'state': 'READY',
        }
        msg = String()
        msg.data = json.dumps(data, ensure_ascii=False)
        self.publisher.publish(msg)
        self.get_logger().info(f'PUB {msg.data}')
        self.sequence += 1


def main(args=None):
    rclpy.init(args=args)
    node = StatusPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
