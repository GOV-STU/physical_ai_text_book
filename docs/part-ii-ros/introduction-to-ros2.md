# 6. Introduction to ROS 2

## Introduction

Robot Operating System 2 (ROS 2) represents the next generation of robotics middleware, designed to address the limitations of ROS 1 while providing enhanced capabilities for modern robotics applications. ROS 2 provides a flexible framework for developing robot applications, offering tools for hardware abstraction, device drivers, libraries, visualizers, message-passing, package management, and more. This chapter introduces the fundamental concepts and architecture of ROS 2.

## Learning Objectives

- Understand the core concepts and architecture of ROS 2
- Identify the key differences between ROS 1 and ROS 2
- Recognize the benefits of ROS 2 for robotics development
- Explain the role of ROS 2 in the broader robotics ecosystem

## Conceptual Foundations

ROS 2 is built on several core concepts:

- **Nodes**: Independent processes that perform computation
- **Topics**: Named buses over which nodes exchange messages
- **Services**: Synchronous request/response communication
- **Actions**: Asynchronous goal-oriented communication with feedback
- **Parameters**: Configuration values that can be changed at runtime
- **Packages**: Organizational units for code and resources

ROS 2 uses DDS (Data Distribution Service) as its underlying communication layer, providing improved real-time capabilities and security features.

## Technical Explanation

### ROS 2 Architecture

ROS 2 architecture includes:

- **DDS Implementation**: Provides communication between nodes
- **ROS Client Libraries**: rclcpp (C++), rclpy (Python), and others
- **ROS Middleware**: Implements ROS concepts on top of DDS
- **Tools and Utilities**: Command-line tools, visualization tools, etc.

### Key Improvements over ROS 1

- **Real-time Support**: Better real-time performance and determinism
- **Security**: Built-in security features including authentication and encryption
- **Multi-robot Systems**: Better support for multiple robots
- **Cross-platform**: Improved Windows and macOS support
- **Quality of Service**: Configurable communication policies
- **Lifecycle Management**: Better node lifecycle management

### Communication Patterns

ROS 2 supports multiple communication patterns:
- **Publish/Subscribe**: Asynchronous message passing
- **Service/Client**: Synchronous request/response
- **Action/Client**: Asynchronous goal-oriented communication

## Practical Examples

```
// Example: Simple ROS 2 publisher in Python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('minimal_publisher')
        self.publisher = self.create_publisher(String, 'topic', 10)
        timer_period = 0.5  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        self.i = 0

    def timer_callback(self):
        msg = String()
        msg.data = 'Hello World: %d' % self.i
        self.publisher.publish(msg)
        self.get_logger().info('Publishing: "%s"' % msg.data)
        self.i += 1

def main(args=None):
    rclpy.init(args=args)
    minimal_publisher = MinimalPublisher()
    rclpy.spin(minimal_publisher)
    minimal_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

```
// Example: Simple ROS 2 subscriber in Python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__('minimal_subscriber')
        self.subscription = self.create_subscription(
            String,
            'topic',
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info('I heard: "%s"' % msg.data)

def main(args=None):
    rclpy.init(args=args)
    minimal_subscriber = MinimalSubscriber()
    rclpy.spin(minimal_subscriber)
    minimal_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## System Integration Perspective

ROS 2 integration considerations include:

- **Middleware Selection**: Choosing appropriate DDS implementation
- **Network Configuration**: Setting up multi-robot communication
- **Security Configuration**: Implementing authentication and encryption
- **Quality of Service**: Configuring communication policies
- **Package Management**: Managing dependencies and releases

## Diagram Placeholders

![Diagram: ROS 2 architecture showing nodes, topics, services, and DDS layer](./img/ch6-ros2-architecture.png)

![Diagram: Communication patterns in ROS 2 (publish/subscribe, service, action)](./img/ch6-ros2-communication-patterns.png)

## Summary

- ROS 2 provides improved real-time capabilities and security over ROS 1
- Core concepts include nodes, topics, services, actions, and parameters
- Built on DDS for enhanced communication capabilities
- Better support for multi-robot systems and cross-platform development

## Exercises

1. **Conceptual**: Explain the main differences between ROS 1 and ROS 2. Why was ROS 2 developed as a complete rewrite rather than an incremental update?

2. **Analysis**: Compare the publish/subscribe, service, and action communication patterns in ROS 2. When would you use each pattern?

3. **Design**: Create a simple ROS 2 system with three nodes: a sensor node publishing data, a processing node subscribing to the data and performing calculations, and an actuator node that receives commands from the processing node.

4. **Application**: Research the different DDS implementations available for ROS 2 (e.g., Fast DDS, Cyclone DDS, RTI Connext) and compare their features and use cases.

5. **Problem-solving**: Design a ROS 2 system for a robot that needs to operate both in simulation and on real hardware. What considerations would you need to address for this dual operation?