"""Small DDS subscriber; validates the demo JSON contract."""
import json
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class StatusSubscriber(Node):
    def __init__(self):
        super().__init__('status_subscriber')
        self.create_subscription(String, '/demo/status', self.receive, 10)

    def receive(self, msg):
        try:
            data = json.loads(msg.data)
            self.get_logger().info(
                f"SUB robot={data['robot_id']} seq={data['sequence']} "
                f"state={data['state']}"
            )
        except (ValueError, KeyError, TypeError) as exc:
            self.get_logger().warning(f'Invalid demo status: {exc}')


def main(args=None):
    rclpy.init(args=args)
    node = StatusSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
