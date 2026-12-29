"""Educational ROS 2 Action example; Fibonacci is NOT navigation."""
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse
from rclpy.node import Node
from example_interfaces.action import Fibonacci


class ExampleActionServer(Node):
    def __init__(self):
        super().__init__('example_action_server')
        self.server = ActionServer(
            self, Fibonacci, '/demo/fibonacci',
            execute_callback=self.execute,
            cancel_callback=lambda _: CancelResponse.ACCEPT,
        )

    def execute(self, goal_handle):
        order = max(1, min(int(goal_handle.request.order), 30))
        sequence = [0, 1]
        feedback = Fibonacci.Feedback()
        for _ in range(order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = Fibonacci.Result()
                result.sequence = sequence
                return result
            sequence.append(sequence[-1] + sequence[-2])
            feedback.sequence = sequence
            goal_handle.publish_feedback(feedback)
            time.sleep(0.2)  # tutorial only; do not block real motor callbacks
        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = sequence
        return result


def main(args=None):
    rclpy.init(args=args)
    node = ExampleActionServer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
