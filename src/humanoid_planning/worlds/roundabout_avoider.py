import math
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist


class RoundaboutAvoider(Node):
    def __init__(self):
        super().__init__("roundabout_avoider")
        self.sub = self.create_subscription(
            LaserScan, "/laser1", self.scan_callback, 10
        )
        self.pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.front_thresh = 0.9
        self.side_thresh = 0.65

    def sector_min(self, msg: LaserScan, deg_start: float, deg_end: float) -> float:
        vals = []
        for i, r in enumerate(msg.ranges):
            if not math.isfinite(r) or r < msg.range_min or r > msg.range_max:
                continue
            angle_deg = math.degrees(msg.angle_min + i * msg.angle_increment)
            if deg_start <= angle_deg <= deg_end:
                vals.append(r)
        return min(vals) if vals else msg.range_max

    def scan_callback(self, msg: LaserScan):
        front = self.sector_min(msg, -25.0, 25.0)
        left = self.sector_min(msg, 25.0, 85.0)
        right = self.sector_min(msg, -85.0, -25.0)

        cmd = Twist()
        if front < self.front_thresh:
            cmd.linear.x = 0.05
            cmd.angular.z = 0.6 if left > right else -0.6
        else:
            cmd.linear.x = 0.30
            if left < self.side_thresh:
                cmd.angular.z = -0.35
            elif right < self.side_thresh:
                cmd.angular.z = 0.35
            else:
                cmd.angular.z = 0.25

        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = RoundaboutAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
