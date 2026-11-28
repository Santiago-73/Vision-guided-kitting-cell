# Vision-guided kitting cell

A robot arm in simulation that spots parts with a camera and moves to whichever one you tell it to. Made with ROS 2, Gazebo and MoveIt 2.

I made this to learn how the whole thing fits together: a camera, some perception, and a robot that actually does something with what it sees. It all runs in simulation. The setup is a little "kitting" station, basically a robot that grabs the parts a next step would need.

For now it doesn't grab anything, it just moves the arm over the part you pick. You can send it to one part by colour, or tell it to do all three in a row.

## Demo

![demo](docs/demo.gif)

*The GIF plays at 3x speed. [Full video](docs/demo.mp4).*

## How it works

1. Gazebo runs the arm, an overhead depth camera and the parts.
2. A bridge passes the camera images from Gazebo into ROS 2.
3. A node finds each part by its colour, uses the depth to get where it is in 3D, and turns that into the robot's coordinates. Then it publishes each part's position.
4. Another node takes the part you asked for and tells MoveIt to move the arm there.

```mermaid
flowchart LR
    G[Gazebo: arm, camera, parts] --> B[bridge] --> D[perception] --> P[pick] --> M[MoveIt 2] --> G
```

The colour detection is the easy way out and would break with real parts. The idea is to swap it for a proper trained model later, but I haven't got to that yet.

## How to run it

Install ROS 2 Jazzy and these:

```bash
sudo apt install ros-jazzy-desktop ros-jazzy-ros-gz ros-jazzy-cv-bridge \
                 ros-jazzy-ur-simulation-gz ros-jazzy-moveit \
                 ros-jazzy-tf2-ros ros-jazzy-tf2-geometry-msgs python3-opencv
```

pymoveit2 isn't a package, so clone it into your workspace:

```bash
cd ~/ros2_ws/src
git clone https://github.com/AndrejOrsula/pymoveit2.git
```

Build it:

```bash
cd ~/ros2_ws
colcon build
source install/setup.bash
```

Launch everything, then hit Play in the Gazebo window:

```bash
ros2 launch celda_kitting celda.launch.py
```

And in another terminal, move the arm:

```bash
ros2 run celda_kitting pick verde     # one part: roja / verde / azul
ros2 run celda_kitting pick todas     # all three
```

## Still to do

- Actually pick the parts up and drop them off (needs a gripper, and grabbing things in Gazebo is a pain, so it's on hold).
- Swap the colour detection for a trained model.
- Put the parts in random spots instead of fixed ones.

Made by Santiago — https://github.com/Santiago-73
