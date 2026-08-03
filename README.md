# Vision-guided kitting cell

A simulated robot arm that finds parts with a camera and moves to the one you ask for. Built with ROS 2, Gazebo and MoveIt 2.

I built this to get hands-on with the whole robotics stack at once: perception, coordinate frames, motion planning, and tying it together in ROS 2. It runs entirely in simulation. The idea is a small kitting cell, the kind of station that gathers the parts a later assembly step needs.

The arm doesn't grip anything yet. It locates a part with the overhead camera, works out where that part is in its own coordinate frame, and moves the tool above it. You can send it to one part by colour, or have it visit all three in sequence.

## How it works

A camera frame turns into an arm movement in four steps:

1. Gazebo simulates the arm, an overhead RGB-D camera and the parts. The camera publishes colour and depth images on Gazebo's own transport.
2. A bridge re-publishes those images as ROS 2 topics so the nodes can read them.
3. The perception node finds each part by colour, reads the depth at that pixel to get a 3D point, and uses TF2 to convert it from the camera's frame into the robot's base frame. It publishes each part's position on its own topic.
4. The pick node takes the position of the part you asked for and tells MoveIt 2 to plan a path and move the arm there.

```mermaid
flowchart LR
    G[Gazebo: arm, camera, parts] -->|color + depth| B[ros_gz bridge]
    B -->|image topics| D[perception node]
    D -->|part position| P[pick node]
    P -->|pose goal| M[MoveIt 2]
    M -->|trajectory| G
```

One caveat on the perception: detecting parts by colour is simple and works here, but it wouldn't survive swapping the parts for real ones. It's a stand-in. The plan is to replace it with a model trained on images generated from the simulator itself, which is where the more interesting machine-learning work would be. That part isn't done yet.

## Built with

- ROS 2 Jazzy on Ubuntu 24.04
- Gazebo Harmonic for the physics and camera simulation
- MoveIt 2 for motion planning, driven from Python with pymoveit2
- A Universal Robots UR5e (simulated)
- OpenCV and cv_bridge for the image processing
- TF2 for the coordinate transforms

## Running it

You need ROS 2 Jazzy and a few packages:

```bash
sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz ros-jazzy-cv-bridge \
                 ros-jazzy-ur-simulation-gz ros-jazzy-moveit \
                 ros-jazzy-tf2-ros ros-jazzy-tf2-geometry-msgs python3-opencv
```

pymoveit2 isn't packaged, so clone it into the workspace next to this one:

```bash
cd ~/ros2_ws/src
git clone https://github.com/AndrejOrsula/pymoveit2.git
```

Build and source:

```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```

Start the cell. This brings up Gazebo, the bridge and the perception node. Press Play in the Gazebo window once it opens:

```bash
ros2 launch celda_kitting celda.launch.py
```

In a second terminal, send the arm to a part:

```bash
ros2 run celda_kitting pick verde     # one part, by colour: roja / verde / azul
ros2 run celda_kitting pick todas     # all three, one after another
```

## What works and what doesn't

Working:
- UR5e planning and moving with MoveIt 2
- Overhead RGB-D camera in a custom Gazebo world
- Colour detection plus depth, giving each part's 3D position
- Camera-to-robot frame transform with TF2
- The arm moving to the detected part, by colour or in sequence
- One command to launch everything

Not yet:
- Actually grasping and placing the parts. This needs a gripper and dynamic objects, and grasp physics in Gazebo is finicky, so it's on hold.
- Replacing colour detection with a model trained on synthetic data.
- Randomising the part positions instead of fixing them.

## Author

Santiago — https://github.com/Santiago-73
