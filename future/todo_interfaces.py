"""Roadmap placeholders ONLY. These functions have no implementation or I/O.

The remote API will eventually live behind authentication/authorization and a
safe Jetson-side mission gateway, not an exposed public DDS/rosbridge endpoint.
"""


class FeedVolumeTodo:
    def calculate_volume(self, point_cloud):
        """TODO: 3D feed surface reconstruction + ground reference + uncertainty."""
        pass


class RemoteControlTodo:
    def publish_robot_status(self):
        """TODO: expose selected ROS telemetry to a secure backend."""
        pass

    def send_navigation_goal(self, pose):
        """TODO: submit validated Nav2 action goal (after geofence checks)."""
        pass

    def set_barn_enabled(self, barn_id, enabled):
        """TODO: manage remote mission filters, not sensor hardware."""
        pass

    def navigate_to_animal(self, animal_id):
        """TODO: map a detected animal to a safe target pose."""
        pass

    def request_stop(self):
        """TODO: request operational stop; never replace physical E-stop."""
        pass
