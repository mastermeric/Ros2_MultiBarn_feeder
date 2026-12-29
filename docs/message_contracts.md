# ROS 2 Simulation — Message Contracts

These are **standard ROS 2 message types**; no custom `.msg` files are required in this starter repo.

| ROS topic / API | Type | Producer | Consumer | Purpose |
|---|---|---|---|---|
| `/demo/status` | `std_msgs/msg/String` (JSON) | `status_pub` | `status_sub` | Basic DDS pub/sub. See `schemas/status_v1.schema.json`. |
| `/scan` | `sensor_msgs/msg/LaserScan` | `fake_sensors` **or** Gazebo bridge | RViz / future SLAM | Virtual 2D lidar ranges (metres) and angles (radians). |
| `/imu` | `sensor_msgs/msg/Imu` | `fake_sensors` **or** Gazebo bridge | future localization | Quaternion, angular velocity, linear acceleration. |
| `/fix` | `sensor_msgs/msg/NavSatFix` | `fake_sensors` | future localization | **Made-up** test latitude/longitude; never an RTK fix. |
| `/odom` | `nav_msgs/msg/Odometry` | `fake_sensors` **or** Gazebo bridge | RViz / future Nav2 | Position, orientation, velocity estimates. |
| `/tf` | `tf2_msgs/msg/TFMessage` | TF publisher or Gazebo bridge | RViz | `odom -> base_link`; plus static `base_link -> laser`. |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | ROS CLI / later Nav2 | `track_adapter` | Requested linear and angular velocity. |
| `/tracks/onoff` | `std_msgs/msg/UInt8MultiArray` | `track_adapter` | `fake_sensors`, monitoring | `data=[left,right]`, each 0/1. Demo only. |
| `/sim/cmd_vel` | `geometry_msgs/msg/Twist` | `track_adapter` | Gazebo bridge | Toy quantized speed forwarded into Gazebo. |
| `/demo/set_motion` | `std_srvs/srv/SetBool` | User -> `fake_sensors` | Service | Pause or resume fake movement. |
| `/demo/fibonacci` | `example_interfaces/action/Fibonacci` | Action client -> server | Action | Educational asynchronous goal/feedback/result. |
| `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo bridge | Simulated nodes | Use `use_sim_time=true` in Gazebo-driven nodes. |

## QoS (Quality of Service)

- `/scan`, `/imu`, `/fix` in fake mode: `qos_profile_sensor_data` = **best effort**, volatile, keep last (small depth).
- `/demo/status`, `/odom`, `/cmd_vel`, `/tracks/onoff`: default `rclpy` queue depth 10 (typically **reliable**, volatile).
- In ROS, **requested / offered QoS must be compatible**; reliable-only subscribers may not receive best-effort scans.
- Inspect: `ros2 topic info /scan -v`. Use `ros2 topic echo /scan --qos-reliability best_effort --once` when inspecting sensor streams.
- DDS is the ROS transport under the hood. Gazebo Transport is a **different** transport linked by `ros_gz_bridge`.

## Frame conventions

```text
odom  --> base_link  --> laser
                    --> gnss (fake mode)
```

`odom` is a local smooth-but-drifting reference; `base_link` is fixed to the body; `laser` and `gnss` are sensor locations on the robot. No `map` frame, LiDAR mapping, loop closure or localization correction is implemented here.

## Important simulation boundaries

- Fake `/scan` returns a synthetic frontal obstacle but does **not** raycast the Gazebo world.
- Gazebo `/scan` is a simulated **2D** lidar, not a Unitree L2 3D `PointCloud2` driver.
- `track_adapter` does **not** perform closed-loop track control, slip estimation or physical emergency stop.
- `NavSatFix` dummy coordinates are not grounded real measurements; in particular `STATUS_FIX` here must not be interpreted as RTK FIX.
- The toy Gazebo model approximates motion with wheels; real tracked vehicle dynamics differ.
