import csv
import glob
from rclpy.serialization import deserialize_message
from rosbag2_py import SequentialReader, StorageOptions, ConverterOptions
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist

def main():
    # Find all clip folders
    bag_folders = glob.glob("data_clip_*")
    if not bag_folders:
        print("Error: No data_clip folders found!")
        return

    print(f"Found {len(bag_folders)} clips. Processing...")

    with open('training_data.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        # Header: 7 Inputs, 2 Outputs
        writer.writerow(['l_pres','c_pres','r_pres','l_den','c_den','r_den','prox','lin_x','ang_z'])

        for bag in bag_folders:
            reader = SequentialReader()
            reader.open(
                StorageOptions(uri=bag, storage_id='sqlite3'),
                ConverterOptions('', '')
            )
            
            # Simple synchronization: Use the last seen features for each command
            last_feats = None
            
            while reader.has_next():
                (topic, data, t) = reader.read_next()
                
                if topic == '/visual_features':
                    last_feats = deserialize_message(data, Float32MultiArray).data
                
                elif topic == '/cmd_vel' and last_feats is not None:
                    cmd = deserialize_message(data, Twist)
                    # Filter: Only save if we are actually moving (ignore idle noise)
                    if abs(cmd.linear.x) > 0.01 or abs(cmd.angular.z) > 0.01:
                        row = list(last_feats) + [cmd.linear.x, cmd.angular.z]
                        writer.writerow(row)
    
    print("Success! Created 'training_data.csv'")

if __name__ == "__main__":
    main()