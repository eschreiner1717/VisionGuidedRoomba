# Learned Reactive Navigation Controller (ROS 2)

Evan Schreiner

## Overview
This repository contains an independent graduate project exploring learned
and rule-based control strategies for mobile robot navigation in cluttered
environments. The system integrates classical reactive control with learned
policies trained from expert demonstrations.

This project was developed as a self-directed graduate extension and is
independent of any undergraduate course assignments.

## Features
- Rule-based obstacle avoidance controller
- Learned controller trained from teleoperation demonstrations
- ROS 2 launch configuration for simulation testing

## Dependencies

### System & Middleware
- **ROS 2 (Humble or compatible)**
  - rclpy
  - geometry_msgs
  - sensor_msgs
  - std_msgs
  - ament_index_python
- **Python ≥ 3.8**

### Machine Learning
- **PyTorch**
  - Used for neural network definition, training, and inference
  - Includes `torch`, `torch.nn`, and `torch.optim`
- **scikit-learn**
  - Used for dataset splitting during training (`train_test_split`)

### Computer Vision
- **OpenCV**
  - HSV color segmentation
  - Contour detection and spatial density analysis
- **cv_bridge**
  - ROS ↔ OpenCV image conversion

### Data & Utilities
- **NumPy**
  - Numerical operations and feature normalization
- **Pandas**
  - Loading and preprocessing recorded training data
- **OS / pathlib**
  - File and model path resolution

### Hardware / Simulation
- RGB camera publishing to `/camera/image_raw`
- Differential-drive robot interface publishing to `/cmd_vel`

### Optional
- **RViz / image_view**
  - Visualization of debug image output on `/visual_features/debug_view`


## Runtime Architecture
- `visual_features_node`: Extracts 7-dimensional obstacle features from RGB images
- `reactive_controller`: Rule-based obstacle avoidance controller
- `learned_controller`: Neural network controller

## Build
```bash
colcon build
```

## Run
```bash
ros2 launch busch project.launch.py
```

