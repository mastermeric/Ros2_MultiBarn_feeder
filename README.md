# ROS2 based MultiBarn long range feeder Robot

A simulation workspace for **ROS 2 Jazzy**, Python (`rclpy`), **DDS Pub/Sub**, **RViz 2**, and **Gazebo Harmonic** on **Ubuntu 24.04 / WSL 2**. It uses dummy sensor data and a toy differential-drive robot to explore message contracts and basic ON/OFF track commands. **No Jetson, hardware GPIO, real Unitree L2, physical GNSS, Flutter, or live motor control.**


## Communication model

```text
Python status publisher -- ROS 2 / DDS topic --> Python status subscriber
                            /demo/status [std_msgs/String]

Virtual sensors OR Gazebo -- ROS 2 topics --> RViz
                     /scan  [sensor_msgs/LaserScan]
                     /odom  [nav_msgs/Odometry]
                     /imu   [sensor_msgs/Imu]
                     /fix   [sensor_msgs/NavSatFix]  (Virtual mode only)

/cmd_vel [geometry_msgs/Twist] -> Python track_adapter
                             -> /tracks/onoff [UInt8MultiArray: left,right]
                             -> /sim/cmd_vel -> ros_gz_bridge -> Gazebo DiffDrive
```

ROS 2 Topics use **publish/subscribe**, like event-driven messaging; unlike RabbitMQ, standard DDS discovery does **not** require a central broker. Gazebo has its own transport; `ros_gz_bridge` connects the two transports. The track adapter is a **simulation approximation**, not physical motor safety logic.

## Setup (WSL 2, Ubuntu 24.04, ROS 2 Jazzy)

The workspace is designed to be placed at `~/robot_ws` (copy the repository contents into that directory). The host ROS 2 packages are assumed already installed.

```bash
source /opt/ros/jazzy/setup.bash
cd ~/robot_ws
colcon build --symlink-install
source install/setup.bash
```

If dependencies are missing, use the official ROS 2 Jazzy installation and then:

```bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-rviz2 ros-jazzy-tf2-ros \
  ros-jazzy-example-interfaces ros-jazzy-std-srvs python3-colcon-common-extensions
```

## 1 — DDS Pub/Sub (two terminals)

```bash
ros2 run robot_sim_demo status_pub
ros2 run robot_sim_demo status_sub
```

Inspect the topic: `ros2 topic info /demo/status -v`.

## 2 — Virtual sensors + RViz (two terminals)

```bash
ros2 launch robot_sim_demo fake.launch.py
ros2 launch robot_sim_demo rviz.launch.py
```

See `/scan`, `/odom`, `/imu`, `/fix`, and `/tf`. RViz should use **Fixed Frame = odom**. Try a 2-second forward command from another terminal:

```bash
ros2 topic pub --rate 10 /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.2}, angular: {z: 0.0}}'
# Ctrl+C to stop; /tracks/onoff will return to 0,0 after 0.5 s
```

Or pause virtual movement using a ROS 2 **Service**:

```bash
ros2 service call /demo/set_motion std_srvs/srv/SetBool '{data: false}'
```

## 3 — Gazebo + RViz (two terminals)

**Stop `fake.launch.py` first.** The virtual (fake) node and Gazebo must not publish `/scan` and `/odom` simultaneously.

```bash
ros2 launch robot_sim_demo gazebo.launch.py
ros2 launch robot_sim_demo rviz.launch.py
```

From another terminal, send the same `/cmd_vel` command above. The virtual robot should respond in Gazebo. Use `ros2 topic hz /scan`, `ros2 topic echo /odom --once` and `ros2 topic info /scan -v` to check data and QoS. Gazebo may need software rendering in some WSLg configurations. **The included SDF is a toy model, not yet validated against real tracked-robot physics.**

## 4 — Action example (educational only)

```bash
ros2 run robot_sim_demo action_server
ros2 run robot_sim_demo action_client
```

This example uses the standard Fibonacci action **only to demonstrate goal, feedback and result**; it is **not** a Nav2 navigation action.

## Files

```text
robot_ws/
├── README.md
├── src/robot_sim_demo/
│   ├── robot_sim_demo/     # Python DDS, sensors, track adapter, action
│   ├── launch/             # fake.launch.py, gazebo.launch.py, rviz.launch.py
│   ├── worlds/             # tiny Gazebo farm scene (.sdf)
│   ├── config/             # ROS <-> Gazebo bridge (.yaml)
│   └── rviz/               # RViz display settings (.rviz)
├── schemas/                # example JSON status schema
├── docs/                   # message data types and notes
└── future/                 # TODO-only Python method stubs
```

## Deferred (not implemented)

- **Yem hacmi / feed volume:** TODO only.
- **Flutter/Web remote map, barn enable/disable, animal goals:** TODO only; no Flutter app or internet-facing gateway.
- **Nav2/SLAM, GNSS–LiDAR handover, real encoder slip correction:** planned for later sprints.
- **Safety, watchdog, hardware motor drivers, Jetson CSI / CUDA:** not included and must be validated separately.

> Start with ROS 2 Pub/Sub and RViz. Gazebo is the next controlled simulation step; no physical robot should be driven by this repository.

## Optional pure-Python unit test

```bash
cd ~/robot_ws
PYTHONPATH=src/robot_sim_demo python3 -m unittest discover -s tests -v
```



## Sİmulation Tools 

- Simulation tools RViz and Gazebo must be available beforehand starting the system.

<img width="1559" height="1255" alt="Rviz" src="https://github.com/user-attachments/assets/ef5f9804-8965-49b6-a17c-886523d08ced" />



<img width="1557" height="1249" alt="gazebo_install" src="https://github.com/user-attachments/assets/a9a394c4-3fb8-42fb-a36f-efb7e138c981" />

