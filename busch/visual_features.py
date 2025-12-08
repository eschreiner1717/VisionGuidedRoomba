#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
import cv2
import numpy as np


class VisualFeaturesNode(Node):
    def __init__(self):
        super().__init__("visual_features_node")

        self.subscription = self.create_subscription(
            Image, "/camera/image_raw", self.image_callback, 10
        )

        self.publisher = self.create_publisher(
            Float32MultiArray, "/visual_features", 10
        )

        self.debug_publisher = self.create_publisher(
            Image, "/visual_features/debug_view", 10
        )

        # Parameters
        # Hue (all colors)
        self.declare_parameter("hue_min", 0)
        self.declare_parameter("hue_max", 179)

        # Saturation (filters out dark objects like the floor)
        self.declare_parameter("sat_min", 100)

        # Value (ignore dark shadows)
        self.declare_parameter("val_min", 60)

        # Filter out noise
        self.declare_parameter("min_contour_area", 100)

        self.declare_parameter('debug_gui', True) # Set to False for the real demo

        self.bridge = CvBridge()
        self.get_logger().info(
            "Visual Features Node Started. Waiting for camera data..."
        )

    def image_callback(self, msg):
        try:
            # Convert ROS Image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except Exception as e:
            self.get_logger().error(f"CV Bridge failed: {e}")
            return

        h_min = self.get_parameter('hue_min').value
        h_max = self.get_parameter('hue_max').value
        s_min = self.get_parameter('sat_min').value
        v_min = self.get_parameter('val_min').value
        min_area = self.get_parameter('min_contour_area').value
        debug = self.get_parameter('debug_gui').value

        # Image Processing
        height, width, _ = cv_image.shape
        hsv = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        lower_bound = np.array([h_min, s_min, v_min])
        upper_bound = np.array([h_max, 255, 255])

        raw_mask = cv2.inRange(hsv, lower_bound, upper_bound)

        contours, _ = cv2.findContours(raw_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        mask = np.zeros_like(raw_mask)

        # Draw only the big contours onto the clean mask
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > min_area:
                # Draw this contour as solid white (255) on the clean mask
                cv2.drawContours(mask, [cnt], -1, 255, thickness=cv2.FILLED)
        

        # Sector Analysis (Where is it?)
        # Classify obstacles as being in thirds of the image
        w_third = width // 3
        left_slice = mask[:, :w_third]
        center_slice = mask[:, w_third:2*w_third]
        right_slice = mask[:, 2*w_third:]

        left_density = cv2.countNonZero(left_slice) / (height * w_third)
        center_density = cv2.countNonZero(center_slice) / (height * w_third)
        right_density = cv2.countNonZero(right_slice) / (height * w_third)

        # Obstacle Presence (Binary Threshold)
        # If more than n% of the view is filled, it's an obstacle
        presence_thresh = 0.05
        left_pres = 1.0 if left_density > presence_thresh else 0.0
        center_pres = 1.0 if center_density > presence_thresh else 0.0
        right_pres = 1.0 if right_density > presence_thresh else 0.0

        # Proximity
        # Finds the "lowest" white pixel in the mask (closest to robot)
        # Determines how far an obstacle is away.
        proximity = 0.0
        if np.any(mask):
            # Get indices of all white pixels
            y_indices, _ = np.nonzero(mask)
            max_y = np.max(y_indices)
            proximity = max_y / height # Normalize 0.0 (top) to 1.0 (bottom/close)

        # Publish
        features = [left_pres, center_pres, right_pres, 
                    left_density, center_density, right_density, 
                    proximity]
        
        msg_out = Float32MultiArray()
        msg_out.data = features
        self.publisher.publish(msg_out)

        if debug:
            self.publish_debug_image(cv_image, mask, width, w_third, features)


    def publish_debug_image(self, img, mask, width, w_third, feats):
        # Draw lines
        cv2.line(img, (w_third, 0), (w_third, img.shape[0]), (0, 255, 0), 2)
        cv2.line(img, (2*w_third, 0), (2*w_third, img.shape[0]), (0, 255, 0), 2)
        
        # Annotate text
        text = f"L:{feats[3]:.2f} C:{feats[4]:.2f} R:{feats[5]:.2f}"
        cv2.putText(img, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(img, f"Prox: {feats[6]:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Optional: Highlight the mask on the main image for better visibility
        # Make the mask red and overlay it
        colored_mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
        colored_mask[:, :, 0] = 0 # Zero out Blue
        colored_mask[:, :, 1] = 0 # Zero out Green
        # (Red channel remains from the grayscale conversion)
        
        # Blend: 70% original image, 30% red mask
        debug_output = cv2.addWeighted(img, 0.7, colored_mask, 0.3, 0)

        # Publish
        out_msg = self.bridge.cv2_to_imgmsg(debug_output, encoding="bgr8")
        self.debug_publisher.publish(out_msg)



def main(args=None):
    rclpy.init(args=args)
    node = VisualFeaturesNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()