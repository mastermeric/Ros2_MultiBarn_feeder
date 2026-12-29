"""Pure Python ON/OFF track logic for unit tests and Gazebo approximation.

No GPIO, no ROS and no physical stop guarantees. Not suitable for real motors.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class TrackState:
    left: int  # 0 (off) or 1 (on)
    right: int  # 0 (off) or 1 (on)


def select_tracks(linear_x: float, angular_z: float) -> TrackState:
    """Choose one of stop / forward / left / right for forward-only tracks."""
    if angular_z > 0.2:
        return TrackState(0, 1)
    if angular_z < -0.2:
        return TrackState(1, 0)
    if linear_x > 0.05:
        return TrackState(1, 1)
    return TrackState(0, 0)


def approximate_twist(state: TrackState) -> tuple[float, float]:
    """Return (linear m/s, angular rad/s) for TOY Gazebo wheel dynamics."""
    if state.left and state.right:
        return (0.25, 0.0)
    if not state.left and state.right:
        return (0.10, 0.65)
    if state.left and not state.right:
        return (0.10, -0.65)
    return (0.0, 0.0)
