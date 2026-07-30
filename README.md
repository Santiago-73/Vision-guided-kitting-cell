# Vision-Guided Robotic Kitting Cell

**A simulated robotic cell that finds parts with a camera and autonomously moves to them — built with ROS 2, Gazebo and MoveIt 2.**

*Kitting* is the task of gathering the specific set of parts a downstream assembly station needs. This project implements a small kitting cell in simulation: an overhead RGB-D camera looks into the workspace, a perception pipeline detects each part and computes its position in the robot's coordinate frame, and a UR5e arm is commanded to move to it — closing the full loop from **perception to motion**.

Built as a personal project to develop an end-to-end robotics skill set: perception, coordinate transforms, motion planning and ROS 2 system integration.

## Demo

*(video coming soon)*

## How it works

The system is a set of ROS 2 nodes communicating over topics. A camera image becomes a robot movement in four stages:

1. **Simulation (Gazebo Harmonic)** — the UR5e, an overhead RGB-D camera and the parts live in a physics world. The camera publishes colour and depth images on Gazebo's internal transport.
2. **Gazebo → ROS 2 bridge** — re-publishes those images as ROS 2 topics (`/camara/image`, `/camara/depth_image`) so the nodes can read them.
3. **Perception node** — detects each part by colour, reads the depth at that pixel to get a 3D point in the camera frame, and uses **TF2** to transform it into the robot's base frame. It publishes the target part's pose on `/objetivo`.
4. **Pick node** — subscribes to `/objetivo` and commands **MoveIt 2** (via pymoveit2) to plan a collision-free trajectory and move the arm to the detected part.

```mermaid
flowchart LR
    G[Gazebo: UR5e, RGB-D camera, parts]
    BR[ros_gz bridge]
    DET[Perception node]
    PICK[Pick node]
    MI[MoveIt 2]
    G -->|colour + depth images| BR
    BR -->|image topics| DET
    DET -->|part pose in robot frame| PICK
    PICK -->|pose goal| MI
    MI -->|joint trajectory| G
```

Detection currently uses colour segmentation as a first, working detector. It is designed to be replaced by a model trained on synthetic data generated from the simulator itself (see Roadmap), since an off-the-shelf detector does not recognise these custom parts.

## Tech stack

- **ROS 2 Jazzy** (Ubuntu 24.04)
- **Gazebo Harmonic** — physics and sensor simulation
- **MoveIt 2** + **pymoveit2** — motion planning and Python control
- **Universal Robots UR5e** — simulated arm
- **OpenCV** + **cv_bridge** — image processing
- **TF2** — coordinate-frame transforms
- **Python (rclpy)** — nodes

## Running it

**Prerequisites** — ROS 2 Jazzy plus:

```bash
sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz ros-jazzy-cv-bridge \
                 ros-jazzy-ur-simulation-gz ros-jazzy-moveit \
                 ros-jazzy-tf2-ros ros-jazzy-tf2-geometry-msgs python3-opencv
```

This project uses [pymoveit2](https://github.com/AndrejOrsula/pymoveit2), cloned into the workspace:

```bash
cd ~/ros2_ws/src
git clone https://github.com/AndrejOrsula/pymoveit2.git
```

**Build:**

```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```

**Launch the cell** (one command — starts the simulation, the bridge and the perception node). Press **Play** in the Gazebo window:

```bash
ros2 launch celda_kitting celda.launch.py
```

**Trigger a pick** in a second terminal — the arm moves to the part the camera detected:

```bash
ros2 run celda_kitting pick
```

## Roadmap

- [x] UR5e motion planning with MoveIt 2
- [x] Custom Gazebo world with an overhead RGB-D camera
- [x] Perception: part detection + 3D pose from colour and depth
- [x] Coordinate transform (camera frame → robot base frame) with TF2
- [x] Closed loop: the arm moves to the part detected by the camera
- [x] Single-command launch
- [ ] Full pick-and-place: grasp, lift and place in a tray (gripper + dynamic parts)
- [ ] Process all parts in sequence
- [ ] Replace colour detection with a model trained on synthetic data (domain randomisation)

## Author

**Santiago** — [github.com/Santiago-73](https://github.com/Santiago-73)
