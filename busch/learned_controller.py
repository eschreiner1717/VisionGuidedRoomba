#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist
import torch
import torch.nn as nn
import os
from ament_index_python.packages import get_package_share_directory

# --- 1. Define the SAME Architecture as Training ---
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
        # Apply specific scaling
        lin_x = self.sigmoid(x[:, 0]) * 0.25 # Max speed 0.25 m/s
        ang_z = self.tanh(x[:, 1]) * 0.5     # Max turn 0.5 rad/s
        return torch.stack((lin_x, ang_z), dim=1)

# --- 2. The ROS Node ---
class LearnedController(Node):
    def __init__(self):
        super().__init__('learned_controller')

        # Load Model
        self.model = ObstacleNet()
        
        # FIND THE MODEL FILE:
        # We assume you put model.pth in the 'models' folder of your package
        pkg_share = get_package_share_directory('busch')
        # If running from source, you might need to adjust this path or copy model.pth to /tmp/model.pth
        # For simplicity in the lab, hardcoding to your source path is often easiest if share fails:
        # model_path = "/home/pi/ros2_ws/src/busch/models/obstacle_net.pth"
        
        # Proper ROS way (requires putting model in setup.py data_files):
        # model_path = os.path.join(pkg_share, 'models', 'obstacle_net.pth')

        # EMERGENCY FALLBACK for Monday Morning:
        # Just put the path to where you saved it!
        model_path = '/home/student/ros2_ws/src/busch/models/obstacle_net.pth' 
        
        try:
            self.model.load_state_dict(torch.load(model_path))
            self.model.eval() # Set to inference mode
            self.get_logger().info(f"Successfully loaded model from {model_path}")
        except Exception as e:
            self.get_logger().error(f"Failed to load model: {e}")
            self.get_logger().error("Did you copy model.pth to the models folder?")

        # Subscribers / Publishers
        self.subscription = self.create_subscription(
            Float32MultiArray,
            '/visual_features',
            self.features_callback,
            10)
        
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info('Learned Controller (Neural Net) Started.')

    def features_callback(self, msg):
        # 1. Prepare Input
        features = msg.data # List of 7 floats
        input_tensor = torch.FloatTensor(features).unsqueeze(0) # Add batch dim -> [1, 7]

        # 2. Inference
        with torch.no_grad():
            output = self.model(input_tensor) # -> [1, 2]
        
        lin_x = output[0, 0].item()
        ang_z = output[0, 1].item()

        # 3. Publish
        cmd = Twist()
        cmd.linear.x = float(lin_x)
        cmd.angular.z = float(ang_z)
        self.publisher_.publish(cmd)

        # Optional: Debug Print
        # self.get_logger().info(f"Model sees features, output: Lin {lin_x:.2f} Ang {ang_z:.2f}")

def main(args=None):
    rclpy.init(args=args)
    node = LearnedController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()