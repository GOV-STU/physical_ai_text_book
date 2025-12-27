"""
Robot Control Examples for Physical AI & Humanoid Robotics Textbook

This module demonstrates various robot control concepts using Python,
including basic movement, sensor processing, and control algorithms.
"""

import numpy as np
import math
import time
from typing import List, Tuple, Dict, Any


class RobotController:
    """
    A basic robot controller demonstrating fundamental control concepts
    """
    def __init__(self, dt: float = 0.01):
        """
        Initialize the robot controller

        Args:
            dt: Time step for control loop
        """
        self.dt = dt
        self.position = np.array([0.0, 0.0])  # x, y position
        self.velocity = np.array([0.0, 0.0])  # x, y velocity
        self.orientation = 0.0  # Robot orientation in radians
        self.linear_velocity = 0.0  # Forward velocity
        self.angular_velocity = 0.0  # Angular velocity

    def move_to_point(self, target_pos: np.ndarray, kp: float = 1.0) -> Tuple[float, float]:
        """
        Calculate control commands to move to a target position

        Args:
            target_pos: Target position [x, y]
            kp: Proportional gain

        Returns:
            Tuple of (linear_velocity, angular_velocity)
        """
        # Calculate error vector
        error = target_pos - self.position
        distance = np.linalg.norm(error)

        if distance < 0.1:  # Close enough to target
            return 0.0, 0.0

        # Calculate desired orientation
        desired_orientation = math.atan2(error[1], error[0])

        # Calculate orientation error
        orientation_error = desired_orientation - self.orientation
        # Normalize angle to [-pi, pi]
        orientation_error = math.atan2(math.sin(orientation_error), math.cos(orientation_error))

        # Proportional control for angular velocity
        angular_vel = kp * orientation_error

        # Linear velocity based on distance (slow down when close)
        linear_vel = min(0.5, distance * 0.5)  # Max 0.5 m/s

        return linear_vel, angular_vel

    def update_state(self, linear_vel: float, angular_vel: float):
        """
        Update robot state based on control inputs

        Args:
            linear_vel: Linear velocity command
            angular_vel: Angular velocity command
        """
        self.linear_velocity = linear_vel
        self.angular_velocity = angular_vel

        # Update orientation
        self.orientation += angular_vel * self.dt

        # Update position based on current orientation
        self.position[0] += linear_vel * math.cos(self.orientation) * self.dt
        self.position[1] += linear_vel * math.sin(self.orientation) * self.dt

        # Update velocity
        self.velocity[0] = linear_vel * math.cos(self.orientation)
        self.velocity[1] = linear_vel * math.sin(self.orientation)


class PathPlanner:
    """
    Simple path planning for robotics applications
    """
    @staticmethod
    def calculate_astar_path(start: Tuple[int, int], goal: Tuple[int, int],
                           obstacles: List[Tuple[int, int]], grid_size: int = 20) -> List[Tuple[int, int]]:
        """
        Calculate path using A* algorithm (simplified version)

        Args:
            start: Starting position (row, col)
            goal: Goal position (row, col)
            obstacles: List of obstacle positions
            grid_size: Size of the grid

        Returns:
            List of positions representing the path
        """
        # For simplicity, we'll implement a basic version
        # In practice, this would be a full A* implementation
        path = [start]

        # Simple direct path (ignoring obstacles for this example)
        current = list(start)
        goal_list = list(goal)

        while current != goal_list:
            # Move towards goal
            if current[0] < goal_list[0]:
                current[0] += 1
            elif current[0] > goal_list[0]:
                current[0] -= 1

            if current[1] < goal_list[1]:
                current[1] += 1
            elif current[1] > goal_list[1]:
                current[1] -= 1

            path.append(tuple(current))

            # Stop if we hit an obstacle
            if tuple(current) in obstacles:
                print(f"Path blocked by obstacle at {current}")
                break

        return path


class SensorProcessor:
    """
    Process sensor data for robotics applications
    """
    def __init__(self):
        self.laser_data = []
        self.camera_data = None

    def process_laser_scan(self, ranges: List[float], angle_min: float = -math.pi,
                          angle_max: float = math.pi, angle_increment: float = 0.1) -> Dict[str, Any]:
        """
        Process LIDAR scan data to detect obstacles

        Args:
            ranges: List of distance measurements
            angle_min: Minimum angle of the scan
            angle_max: Maximum angle of the scan
            angle_increment: Angular increment between measurements

        Returns:
            Dictionary with obstacle information
        """
        obstacles = []
        min_distance = float('inf')

        for i, distance in enumerate(ranges):
            if 0.1 < distance < 10.0:  # Valid range
                angle = angle_min + i * angle_increment
                x = distance * math.cos(angle)
                y = distance * math.sin(angle)
                obstacles.append((x, y, distance))

                if distance < min_distance:
                    min_distance = distance

        return {
            'obstacles': obstacles,
            'min_distance': min_distance,
            'obstacle_count': len(obstacles)
        }

    def detect_objects_in_image(self, image_array: np.ndarray) -> List[Dict[str, Any]]:
        """
        Simple object detection in image (simulated)

        Args:
            image_array: Image data as numpy array

        Returns:
            List of detected objects
        """
        # In a real implementation, this would use computer vision algorithms
        # For this example, we'll simulate object detection
        objects = []

        # Simulate detection of some objects
        if image_array is not None:
            # Create some simulated detections
            objects = [
                {'class': 'person', 'confidence': 0.9, 'bbox': [100, 100, 200, 200], 'center': [150, 150]},
                {'class': 'cup', 'confidence': 0.8, 'bbox': [300, 200, 350, 250], 'center': [325, 225]}
            ]

        return objects


def demo_robot_control():
    """
    Demonstrate basic robot control concepts
    """
    print("=== Robot Control Demo ===")

    # Initialize controller
    robot = RobotController(dt=0.1)
    sensor_processor = SensorProcessor()

    # Set a target position
    target = np.array([5.0, 3.0])

    print(f"Robot starting at: {robot.position}")
    print(f"Target position: {target}")

    # Simulate control loop
    for step in range(100):
        # Calculate control commands
        linear_vel, angular_vel = robot.move_to_point(target, kp=1.0)

        # Update robot state
        robot.update_state(linear_vel, angular_vel)

        # Print current state every 10 steps
        if step % 10 == 0:
            print(f"Step {step}: Position={robot.position}, Orientation={robot.orientation:.2f}")
            print(f"  Velocities: Linear={linear_vel:.2f}, Angular={angular_vel:.2f}")

        # Check if we reached the target
        distance_to_target = np.linalg.norm(robot.position - target)
        if distance_to_target < 0.2:
            print(f"Reached target at step {step}! Final position: {robot.position}")
            break

        time.sleep(0.01)  # Small delay to simulate real-time control


def demo_path_planning():
    """
    Demonstrate path planning concepts
    """
    print("\n=== Path Planning Demo ===")

    planner = PathPlanner()

    start = (0, 0)
    goal = (10, 10)
    obstacles = [(5, 5), (5, 6), (6, 5)]  # Obstacle positions

    path = planner.calculate_astar_path(start, goal, obstacles)

    print(f"Path from {start} to {goal}:")
    for i, pos in enumerate(path):
        print(f"  Step {i}: {pos}")

    print(f"Total path length: {len(path)} steps")


def demo_sensor_processing():
    """
    Demonstrate sensor processing concepts
    """
    print("\n=== Sensor Processing Demo ===")

    processor = SensorProcessor()

    # Simulate LIDAR data (360 degree scan with 1 degree increments)
    lidar_ranges = [2.0 + 0.5 * math.sin(i * math.pi / 180) for i in range(360)]

    # Process the scan
    scan_info = processor.process_laser_scan(lidar_ranges)

    print(f"LIDAR Scan Results:")
    print(f"  Obstacles detected: {scan_info['obstacle_count']}")
    print(f"  Minimum distance: {scan_info['min_distance']:.2f}m")

    # Simulate image processing
    dummy_image = np.random.rand(480, 640, 3)  # Simulated image
    objects = processor.detect_objects_in_image(dummy_image)

    print(f"\nObject Detection Results:")
    for obj in objects:
        print(f"  {obj['class']} with confidence {obj['confidence']:.2f} at {obj['center']}")


if __name__ == "__main__":
    demo_robot_control()
    demo_path_planning()
    demo_sensor_processing()