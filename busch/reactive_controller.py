#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist


class ReactiveController(Node):
    def __init__(self):
        super().__init__("reactive_controller")

        # Parameters
        self.declare_parameter("max_speed", 0.1)  # Meters/sec
        self.declare_parameter("turn_speed", 0.7)  # Rad/sec
        self.declare_parameter("threshold", 0.3)  # How much "obstacle" triggers a turn

        self.subscription = self.create_subscription(
            Float32MultiArray, "/visual_features", self.features_callback, 10
        )

        self.publisher_ = self.create_publisher(Twist, "/cmd_vel", 10)

        self.get_logger().info("Reactive Controller Started.")

    def features_callback(self, msg):
        feats = msg.data
        left_den = feats[3]
        center_den = feats[4]
        right_den = feats[5]
        proximity = feats[6]

        thresh = self.get_parameter("threshold").value
        max_speed = self.get_parameter("max_speed").value
        turn_speed = self.get_parameter("turn_speed").value

        cmd = Twist()

        if proximity > 0.7: 
            self.get_logger().warning(f"TOO CLOSE! Reversing (Prox: {proximity:.2f})")
            cmd.linear.x = -0.05  # Back up slowly
            # Turn slightly away from the densest side while reversing
            if left_den > right_den:
                cmd.angular.z = -turn_speed * 0.5
            else:
                cmd.angular.z = turn_speed * 0.5

        # Case 1: Center is blocked
        elif center_den > thresh:
            self.get_logger().info(f"OBSTACLE CENTER! ({center_den:.2f})")
            cmd.linear.x = 0.0
            # Turn away from the side that has more obstacles
            if left_den > right_den:
                cmd.angular.z = -turn_speed  # Turn Right
            else:
                cmd.angular.z = turn_speed  # Turn Left

        # Case 2: Left side blocked
        elif left_den > thresh:
            self.get_logger().info("Avoiding Left...")
            cmd.linear.x = 0.0  # Stop
            cmd.angular.z = -turn_speed * 0.5  # Turn Right gently

        # Case 3: Right side blocked
        elif right_den > thresh:
            self.get_logger().info("Avoiding Right...")
            cmd.linear.x = 0.0  # Stop
            cmd.angular.z = turn_speed * 0.5  # Turn Left gently

        # Case 4: All Clear
        else:
            cmd.linear.x = max_speed
            cmd.angular.z = 0.0

        self.publisher_.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ReactiveController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
