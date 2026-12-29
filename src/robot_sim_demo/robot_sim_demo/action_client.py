"""Send a goal to the educational Fibonacci Action server."""
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from example_interfaces.action import Fibonacci


class ExampleActionClient(Node):
    def __init__(self):
        super().__init__('example_action_client')
        self.client = ActionClient(self, Fibonacci, '/demo/fibonacci')

    def run_goal(self, order=5):
        self.client.wait_for_server()
        goal = Fibonacci.Goal()
        goal.order = order
        future = self.client.send_goal_async(goal, feedback_callback=self.feedback)
        rclpy.spin_until_future_complete(self, future)
        handle = future.result()
        if not handle.accepted:
            self.get_logger().warning('Goal rejected')
            return
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info(f'Result: {list(result_future.result().result.sequence)}')

    def feedback(self, message):
        self.get_logger().info(f'Feedback: {list(message.feedback.sequence)}')


def main(args=None):
    rclpy.init(args=args)
    node = ExampleActionClient()
    try:
        node.run_goal()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
