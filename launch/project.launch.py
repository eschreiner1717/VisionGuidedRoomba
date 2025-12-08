#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import SetEnvironmentVariable
from launch.actions import SetEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import AnyLaunchDescriptionSource


def generate_launch_description():
    """
    Generates the launch description for the grad project system.
    """
    # Get config data
    pkg_share = get_package_share_directory("busch")
    calib_file_path = os.path.join(pkg_share, "config", "ost234.yaml")
    calib_url = f"file://{calib_file_path}"

    # Get roomba driver
    create_pkg_share = get_package_share_directory("create_bringup")
    create_launch_path = os.path.join(create_pkg_share, "launch", "create_2.launch.xml")

    # Actions

    set_domain = SetEnvironmentVariable("ROS_DOMAIN_ID", "100")

    create_driver = IncludeLaunchDescription(
        AnyLaunchDescriptionSource(create_launch_path)
    )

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

    visual_features_node = Node(
        package="busch",
        executable="visual_features",
        name="visual_features_node",
        parameters=[
            {
                "hue_min": 0,
                "hue_max": 179,
                "sat_min": 100,
                "val_min": 60,
                "debug_gui": True,
            }
        ],
    )

    # reactive_controller = Node(
    #     package="busch",
    #     executable="reactive_controller",
    #     name="reactive_controller",
    #     parameters=[{"max_speed": 0.2, "turn_speed": 0.5, "threshold": 0.4}],
    # )

    learned_controller = Node(
        package="busch",
        executable="learned_controller",
        name="learned_controller",
    )

    return LaunchDescription(
        [
            set_domain,
            create_driver,
            camera_node,
            visual_features_node,
            # reactive_controller,
            learned_controller,
        ]
    )
