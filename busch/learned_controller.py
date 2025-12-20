#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist
import torch
import torch.nn as nn
import os
from ament_index_python.packages import get_package_share_directory


class ObstacleNet(nn.Module):
    def __init__(self):
        super(ObstacleNet, self).__init__()
        self.fc1 = nn.Linear(7, 16)
        self.fc2 = nn.Linear(16, 8)
        self.fc3 = nn.Linear(8, 2)
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()
        self.tanh = nn.Tanh()

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)

        lin_x = self.sigmoid(x[:, 0]) * 0.20  # Max speed 0.20 m/s
        ang_z = self.tanh(x[:, 1]) * 1.00  # Max turn 1.00 rad/s
        return torch.stack((lin_x, ang_z), dim=1)


class LearnedController(Node):
    def __init__(self):
        super().__init__("learned_controller")

        # Load Model
        self.model = ObstacleNet()
        pkg_share = get_package_share_directory("busch")
        model_path = os.path.join(pkg_share, "models", "model2.pth")

        # EMERGENCY FALLBACK: Just put the path
        # model_path = '/home/student/ros2_ws/src/busch/models/model.pth'

        try:
            self.model.load_state_dict(torch.load(model_path))
            self.model.eval()
            self.get_logger().info(f"Successfully loaded model from {model_path}")
        except Exception as e:
            self.get_logger().error(f"Failed to load model: {e}")
            self.get_logger().error("Did you copy model.pth to the models folder?")

        # Subscribers / Publishers
        self.subscription = self.create_subscription(
            Float32MultiArray, "/visual_features", self.features_callback, 10
        )

        self.publisher_ = self.create_publisher(Twist, "/cmd_vel", 10)

        self.get_logger().info("Learned Controller (Neural Net) Started.")

    def features_callback(self, msg):
        features = msg.data
        input_tensor = torch.FloatTensor(features).unsqueeze(
            0
        )  # Add batch dim -> [1, 7]

        # Inference
        with torch.no_grad():
            output = self.model(input_tensor)  # -> [1, 2]

        lin_x = output[0, 0].item()
        ang_z = output[0, 1].item()

        # Publish
        cmd = Twist()
        cmd.linear.x = float(lin_x)
        cmd.angular.z = float(ang_z)
        self.publisher_.publish(cmd)

        # Debug Print
        # self.get_logger().info(f"Model sees features, output: Lin {lin_x:.2f} Ang {ang_z:.2f}")


def main(args=None):
    rclpy.init(args=args)
    node = LearnedController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
