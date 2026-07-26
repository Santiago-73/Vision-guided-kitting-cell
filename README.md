# Vision-Guided Robotic Kitting Cell

**A simulated robotic cell that locates parts with a camera and computes where to pick them — built with ROS 2, Gazebo and MoveIt 2.**

*Kitting* is the task of gathering the specific set of parts a downstream assembly station needs. This project implements a small kitting cell in simulation: an overhead RGB-D camera looks into a workspace, a perception node detects the parts and computes their position in 3D space, and a UR5e arm plans collision-free motions with MoveIt 2.

Developed as a personal project to build an end-to-end robotics skill set — perception, motion planning and ROS 2 integration — around a realistic industrial pick-and-place task.

> **Status: work in progress.** Perception (detection → 3D pose) and robot motion planning both work independently. Integrating them into a single closed pick-and-place loop is the current milestone — see the [Roadmap](#roadmap).

## What it does

The system runs as a set of ROS 2 nodes communicating over topics:

1. **Simulation (Gazebo Harmonic)** — a custom world with an overhead RGB-D camera and coloured parts on the work surface.
2. **Gazebo ↔ ROS 2 bridge** — exposes the camera's colour and depth images as ROS 2 topics.
3. **Perception node** (`detector_piezas`) — subscribes to the colour and depth images, detects each part, and converts its pixel location into a 3D position (in metres) using the pinhole camera model.
4. **Motion planning (MoveIt 2)** — plans and executes collision-free trajectories for a UR5e arm.

Detection currently uses colour segmentation as a first, working detector. It is designed to be replaced by a model trained on synthetic data generated from the simulator itself (see Roadmap), since an off-the-shelf detector does not recognise these custom parts.

## Tech stack

- **ROS 2 Jazzy** (Ubuntu 24.04)
- **Gazebo Harmonic** — physics and sensor simulation
- **MoveIt 2** — motion planning
- **Universal Robots UR5e** — simulated arm
- **OpenCV** + **cv_bridge** — image processing
- **Python (rclpy)** — nodes

## Repository layout

```
celda_k
