# 9. Writing ROS 2 Nodes with Python (rclpy)

## Introduction

Python provides an excellent environment for developing ROS 2 nodes, offering rapid prototyping capabilities and a rich ecosystem of libraries for robotics applications. The rclpy package provides Python bindings for the ROS 2 client library, enabling developers to create nodes, publishers, subscribers, services, and actions in Python. This chapter explores the practical aspects of developing ROS 2 nodes using Python.

## Learning Objectives

- Create and structure ROS 2 Python packages
- Implement nodes with publishers, subscribers, services, and actions
- Apply best practices for Python node development
- Debug and test ROS 2 Python nodes effectively

## Conceptual Foundations

### rclpy Architecture

rclpy provides Python access to ROS 2 functionality:
- **Node Interface**: Core node functionality and lifecycle management
- **Publisher/Subscriber**: Topic-based communication
- **Service/Client**: Synchronous request/response communication
- **Action Server/Client**: Asynchronous goal-oriented communication
- **Parameter System**: Runtime configuration management
- **Timer Interface**: Periodic callback execution

### Python Package Structure

ROS 2 Python packages follow standard Python conventions:
- **setup.py**: Package configuration and dependencies
- **package.xml**: ROS package metadata
- **nodes/**: Node implementation files
- **msg/**, **srv/**, **action/**: Custom message definitions
- **launch/**: Launch file definitions
- **test/**: Unit and integration tests

## Technical Explanation

### Node Creation

Creating a ROS 2 node in Python involves:
- **Inheritance**: Subclassing rclpy.Node
- **Initialization**: Setting up publishers, subscribers, and services
- **Lifecycle**: Managing node initialization and cleanup
- **Spinning**: Processing callbacks and events

### Message Handling

Python message handling includes:
- **Import**: Importing message types from appropriate packages
- **Creation**: Instantiating message objects
- **Serialization**: Automatic conversion to/from binary format
- **Type Safety**: Runtime type checking

### Callback Management

Callback execution patterns:
- **Synchronous**: Callbacks execute in the main thread
- **Asynchronous**: Using async/await for non-blocking operations
- **Threading**: Using multiple threads for concurrent processing
- **Timers**: Periodic execution of functions

## Practical Examples

```
// Example: Complete ROS 2 node with multiple interfaces in Python
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from example_interfaces.srv import SetBool
from example_interfaces.action import Fibonacci
from rclpy.action import ActionServer, GoalResponse, CancelResponse
import threading
import time

class RobotController(Node):
    def __init__(self):
        super().__init__('robot_controller')

        # QoS profile for reliable communication
        qos_profile = QoSProfile(depth=10)

        # Publishers
        self.cmd_vel_publisher = self.create_publisher(Twist, 'cmd_vel', qos_profile)
        self.status_publisher = self.create_publisher(String, 'robot_status', qos_profile)

        # Subscribers
        self.laser_subscription = self.create_subscription(
            LaserScan, 'laser_scan', self.laser_callback, qos_profile)

        # Services
        self.enable_service = self.create_service(
            SetBool, 'enable_robot', self.enable_callback)

        # Actions
        self.fibonacci_action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            self.execute_fibonacci_goal)

        # Parameters
        self.declare_parameter('max_linear_velocity', 0.5)
        self.declare_parameter('max_angular_velocity', 1.0)
        self.declare_parameter('safety_distance', 0.5)

        # Internal state
        self.enabled = True
        self.linear_velocity = 0.0
        self.angular_velocity = 0.0

        # Timer for periodic updates
        self.timer = self.create_timer(0.1, self.timer_callback)

        self.get_logger().info('Robot controller node initialized')

    def laser_callback(self, msg):
        """Process laser scan data"""
        if not self.enabled:
            return

        # Find minimum distance
        min_distance = min(msg.ranges) if msg.ranges else float('inf')

        # Simple obstacle avoidance
        if min_distance < self.get_parameter('safety_distance').value:
            # Stop robot if obstacle too close
            self.linear_velocity = 0.0
            self.angular_velocity = 0.5  # Turn to avoid
        else:
            # Move forward
            self.linear_velocity = self.get_parameter('max_linear_velocity').value
            self.angular_velocity = 0.0

        # Publish status
        status_msg = String()
        status_msg.data = f'Min dist: {min_distance:.2f}, Vel: {self.linear_velocity:.2f}'
        self.status_publisher.publish(status_msg)

    def enable_callback(self, request, response):
        """Service callback to enable/disable robot"""
        self.enabled = request.data
        response.success = True
        response.message = f'Robot {"enabled" if self.enabled else "disabled"}'
        self.get_logger().info(response.message)
        return response

    def execute_fibonacci_goal(self, goal_handle):
        """Action callback for Fibonacci sequence generation"""
        self.get_logger().info('Executing Fibonacci goal...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Fibonacci goal canceled')
                return Fibonacci.Result()

            feedback_msg.sequence.append(
                feedback_msg.sequence[i] + feedback_msg.sequence[i-1])

            goal_handle.publish_feedback(feedback_msg)
            time.sleep(0.5)  # Simulate work

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        return result

    def timer_callback(self):
        """Publish velocity commands periodically"""
        if self.enabled:
            cmd_msg = Twist()
            cmd_msg.linear.x = float(self.linear_velocity)
            cmd_msg.angular.z = float(self.angular_velocity)
            self.cmd_vel_publisher.publish(cmd_msg)

def main(args=None):
    rclpy.init(args=args)

    robot_controller = RobotController()

    try:
        rclpy.spin(robot_controller)
    except KeyboardInterrupt:
        robot_controller.get_logger().info('Interrupted by user')
    finally:
        robot_controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Package Structure Example

```
robot_controller/
├── package.xml
├── setup.py
├── setup.cfg
├── resource/
│   └── robot_controller
├── robot_controller/
│   ├── __init__.py
│   └── robot_controller_node.py
├── launch/
│   └── robot_controller_launch.py
└── test/
    └── test_copyright.py
```

### Setup.py Example

```python
from setuptools import setup
import os
from glob import glob

package_name = 'robot_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
         glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='your.email@example.com',
    description='Robot controller package',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'robot_controller = robot_controller.robot_controller_node:main',
        ],
    },
)
```

## System Integration Perspective

### Best Practices

- **Error Handling**: Implement proper exception handling
- **Logging**: Use ROS 2 logging facilities appropriately
- **Resource Management**: Clean up resources properly
- **Threading**: Use threading carefully to avoid race conditions
- **Testing**: Implement unit and integration tests

### Performance Considerations

- **Message Frequency**: Balance update rate with computational load
- **Memory Management**: Avoid memory leaks in long-running nodes
- **CPU Usage**: Optimize callbacks for real-time performance
- **Network Usage**: Consider bandwidth when publishing large messages

## Diagram Placeholders

![Diagram: ROS 2 Python node architecture with rclpy components](./img/ch9-python-node-architecture.png)

![Diagram: Package structure and dependencies for ROS 2 Python packages](./img/ch9-package-structure.png)

## Summary

- rclpy provides Python access to ROS 2 functionality
- Nodes can include publishers, subscribers, services, actions, and parameters
- Proper package structure enables distribution and reuse
- Best practices ensure robust and maintainable code

## Exercises

1. **Implementation**: Create a ROS 2 Python node that subscribes to sensor data and publishes actuator commands based on a simple control algorithm.

2. **Design**: Design a Python package structure for a mobile robot that includes nodes for sensor processing, motion control, and navigation planning.

3. **Analysis**: Implement a ROS 2 Python node that demonstrates proper error handling and logging practices. Include examples of catching exceptions and logging different severity levels.

4. **Application**: Create a ROS 2 Python service that performs a computational task (e.g., path planning) and returns the result. Include proper parameter configuration for tuning the algorithm.

5. **Problem-solving**: Design a ROS 2 Python node that manages multiple threads for different tasks (e.g., sensor processing, control, and communication) while ensuring thread safety for shared resources.