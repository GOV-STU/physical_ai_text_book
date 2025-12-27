#!/usr/bin/env python3
"""
Simple Navigation Example for ROS 2
This example demonstrates basic navigation concepts in ROS 2
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, PoseStamped, Point
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from std_msgs.msg import String
import math
import numpy as np


class SimpleNavigator(Node):
    """
    A simple navigation node that demonstrates ROS 2 navigation concepts
    """
    def __init__(self):
        super().__init__('simple_navigator')

        # Publisher for velocity commands
        self.cmd_vel_publisher = self.create_publisher(Twist, 'cmd_vel', 10)

        # Subscriber for odometry
        self.odom_subscription = self.create_subscription(
            Odometry,
            'odom',
            self.odom_callback,
            10
        )

        # Subscriber for laser scan
        self.scan_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            10
        )

        # Subscriber for navigation goals
        self.goal_subscription = self.create_subscription(
            PoseStamped,
            'goal_pose',
            self.goal_callback,
            10
        )

        # Timer for control loop
        self.timer = self.create_timer(0.1, self.control_loop)

        # Robot state
        self.current_pose = None
        self.current_twist = None
        self.scan_data = None
        self.current_goal = None
        self.navigating = False

        # Navigation parameters
        self.linear_speed = 0.2
        self.angular_speed = 0.3
        self.arrival_threshold = 0.3
        self.avoidance_distance = 0.5

        self.get_logger().info('Simple Navigator initialized')

    def odom_callback(self, msg):
        """
        Callback function for odometry data
        """
        self.current_pose = msg.pose.pose
        self.current_twist = msg.twist.twist

    def scan_callback(self, msg):
        """
        Callback function for laser scan data
        """
        self.scan_data = msg

    def goal_callback(self, msg):
        """
        Callback function for navigation goals
        """
        self.current_goal = msg.pose
        self.navigating = True
        self.get_logger().info(f'Received navigation goal: ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f})')

    def get_range_readings(self, angle_min, angle_max, ranges):
        """
        Extract range readings in a specific angular range
        """
        if not ranges:
            return []

        # Calculate indices for the specified angle range
        angle_increment = (angle_max - angle_min) / len(ranges)
        min_idx = int(-angle_min / angle_increment) if angle_min < 0 else 0
        max_idx = int(angle_max / angle_increment) if angle_max > 0 else len(ranges)

        # Ensure indices are within bounds
        min_idx = max(0, min_idx)
        max_idx = min(len(ranges), max_idx)

        return ranges[min_idx:max_idx]

    def detect_obstacles(self):
        """
        Detect obstacles using laser scan data
        """
        if not self.scan_data:
            return False, float('inf')

        # Get the front 30 degrees of the scan
        front_ranges = self.get_range_readings(-0.26, 0.26, list(self.scan_data.ranges))

        if not front_ranges:
            return False, float('inf')

        # Remove invalid readings (inf or nan)
        valid_ranges = [r for r in front_ranges if not (math.isinf(r) or math.isnan(r))]

        if not valid_ranges:
            return False, float('inf')

        min_distance = min(valid_ranges) if valid_ranges else float('inf')

        # Check if there's an obstacle in the way
        obstacle_detected = min_distance < self.avoidance_distance

        return obstacle_detected, min_distance

    def calculate_navigation_command(self):
        """
        Calculate navigation command based on current pose and goal
        """
        if not self.current_pose or not self.current_goal:
            return 0.0, 0.0  # Stop if no pose or goal

        # Calculate goal position relative to current position
        dx = self.current_goal.position.x - self.current_pose.position.x
        dy = self.current_goal.position.y - self.current_pose.position.y
        distance_to_goal = math.sqrt(dx**2 + dy**2)

        # Check if we've reached the goal
        if distance_to_goal < self.arrival_threshold:
            self.navigating = False
            self.get_logger().info('Reached navigation goal!')
            return 0.0, 0.0

        # Calculate desired orientation to goal
        desired_orientation = math.atan2(dy, dx)

        # Get current orientation from quaternion
        current_orientation = self.get_yaw_from_quaternion(self.current_pose.orientation)

        # Calculate orientation error
        orientation_error = desired_orientation - current_orientation
        # Normalize to [-pi, pi]
        orientation_error = math.atan2(math.sin(orientation_error), math.cos(orientation_error))

        # Check for obstacles
        obstacle_detected, min_distance = self.detect_obstacles()

        if obstacle_detected:
            # Implement simple obstacle avoidance
            self.get_logger().info(f'Obstacle detected at {min_distance:.2f}m, avoiding...')
            # Turn away from obstacle
            angular_cmd = self.angular_speed if min_distance < self.avoidance_distance else 0.0
            linear_cmd = 0.0  # Stop forward motion when avoiding
        else:
            # Navigate toward goal
            linear_cmd = min(self.linear_speed, distance_to_goal * 0.5)  # Proportional to distance
            angular_cmd = min(max(orientation_error * 1.0, -self.angular_speed), self.angular_speed)

        return linear_cmd, angular_cmd

    def get_yaw_from_quaternion(self, quaternion):
        """
        Extract yaw (rotation around Z axis) from quaternion
        """
        # Convert quaternion to Euler angles (only need yaw)
        siny_cosp = 2 * (quaternion.w * quaternion.z + quaternion.x * quaternion.y)
        cosy_cosp = 1 - 2 * (quaternion.y * quaternion.y + quaternion.z * quaternion.z)
        yaw = math.atan2(siny_cosp, cosy_cosp)
        return yaw

    def control_loop(self):
        """
        Main control loop for navigation
        """
        if not self.navigating or not self.current_goal:
            # Stop the robot if not navigating
            cmd_vel = Twist()
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.0
            self.cmd_vel_publisher.publish(cmd_vel)
            return

        # Calculate navigation command
        linear_cmd, angular_cmd = self.calculate_navigation_command()

        # Create and publish velocity command
        cmd_vel = Twist()
        cmd_vel.linear.x = linear_cmd
        cmd_vel.angular.z = angular_cmd

        self.cmd_vel_publisher.publish(cmd_vel)

        # Log current state
        if self.current_pose:
            self.get_logger().debug(
                f'Position: ({self.current_pose.position.x:.2f}, {self.current_pose.position.y:.2f}), '
                f'Command: Linear={linear_cmd:.2f}, Angular={angular_cmd:.2f}'
            )


class SimpleLaserProcessor(Node):
    """
    A node that processes laser scan data and detects obstacles
    """
    def __init__(self):
        super().__init__('simple_laser_processor')

        # Subscriber for laser scan
        self.scan_subscription = self.create_subscription(
            LaserScan,
            'scan',
            self.scan_callback,
            10
        )

        # Publisher for obstacle information
        self.obstacle_publisher = self.create_publisher(String, 'obstacle_status', 10)

        # Publisher for safety commands
        self.safety_publisher = self.create_publisher(Twist, 'safety_cmd', 10)

        self.get_logger().info('Simple Laser Processor initialized')

    def scan_callback(self, msg):
        """
        Process incoming laser scan data
        """
        # Get front-facing ranges (30 degrees total: -15 to +15 degrees)
        angle_increment = msg.angle_increment
        front_start = int((0 - msg.angle_min) / angle_increment)
        front_range_size = int(0.26 / angle_increment)  # ~15 degrees on each side

        if front_start + front_range_size < len(msg.ranges):
            front_ranges = msg.ranges[front_start - front_range_size//2 : front_start + front_range_size//2]
        else:
            front_ranges = msg.ranges[:len(msg.ranges)//20]  # Fallback to first 5% of ranges

        # Filter out invalid values
        valid_ranges = [r for r in front_ranges if not (math.isinf(r) or math.isnan(r)) and r > 0]

        if valid_ranges:
            min_distance = min(valid_ranges)
            obstacle_status = f"Obstacle detected at {min_distance:.2f}m"

            # Check if obstacle is too close
            if min_distance < 0.5:
                obstacle_status += " - EMERGENCY STOP!"
                # Publish emergency stop command
                stop_cmd = Twist()
                stop_cmd.linear.x = 0.0
                stop_cmd.angular.z = 0.0
                self.safety_publisher.publish(stop_cmd)
        else:
            min_distance = float('inf')
            obstacle_status = "No obstacles detected"

        # Publish obstacle status
        status_msg = String()
        status_msg.data = obstacle_status
        self.obstacle_publisher.publish(status_msg)

        self.get_logger().info(obstacle_status)


def main(args=None):
    """
    Main function to run the navigation example
    """
    rclpy.init(args=args)

    # Create both nodes
    navigator = SimpleNavigator()
    laser_processor = SimpleLaserProcessor()

    try:
        # Run both nodes
        executor = rclpy.executors.MultiThreadedExecutor()
        executor.add_node(navigator)
        executor.add_node(laser_processor)

        try:
            executor.spin()
        except KeyboardInterrupt:
            pass

    finally:
        navigator.destroy_node()
        laser_processor.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()