#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import SetEnvironmentVariable


def generate_launch_description():
    """
    Generates the launch description for the grad project system.
    This launch file starts the following nodes:
     - v4l2_camera_node
    """
    pkg_share = get_package_share_directory('busch')
    calib_file_path = os.path.join(pkg_share, 'config', 'ost.yaml')
    calib_url = f"file://{calib_file_path}"

    SetEnvironmentVariable('ROS_DOMAIN_ID', '100'),

    camera_node = Node(
        package="v4l2_camera",
        executable="v4l2_camera_node",
        name="camera_node",
        parameters=[
            {
                "video_device": "/dev/video0",  # Change if needed
                "camera_info_url": calib_url,
                "image_size": [800, 600],
                "pixel_format": "YUYV",
                "frame_rate": 30.0,
            }
        ],
        remappings=[
            ("image_raw", "/camera/image_raw"),
            ("camera_info", "/camera/camera_info"),
        ],
    )

    return LaunchDescription([camera_node])
