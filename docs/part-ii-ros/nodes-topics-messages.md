# 7. Nodes, Topics, and Messages

## Introduction

The publish/subscribe communication pattern forms the backbone of ROS 2 communication, enabling decoupled, asynchronous interaction between nodes. Understanding nodes, topics, and messages is fundamental to developing effective ROS 2 applications. This chapter explores these core concepts in detail, including their implementation, design patterns, and best practices.

## Learning Objectives

- Define and implement ROS 2 nodes with proper lifecycle management
- Design and use topics for asynchronous communication
- Create and manage message types for data exchange
- Apply best practices for node and topic design

## Conceptual Foundations

### Nodes

Nodes are the fundamental execution units in ROS 2:
- **Execution Context**: Each node runs as an independent process or thread
- **Communication Interface**: Nodes interact through topics, services, and actions
- **Resource Management**: Each node manages its own resources and lifecycle
- **Modularity**: Nodes encapsulate specific functionality

### Topics

Topics enable asynchronous communication:
- **Publish/Subscribe Pattern**: One-to-many communication model
- **Named Communication Channels**: Identified by string names
- **Message Types**: Strongly typed communication
- **Quality of Service**: Configurable delivery guarantees

### Messages

Messages define data structures for communication:
- **Interface Definition**: Defined in .msg files
- **Serialization**: Automatic serialization/deserialization
- **Type Safety**: Compile-time type checking
- **Cross-Language**: Available across all supported languages

## Technical Explanation

### Node Lifecycle

ROS 2 nodes have a well-defined lifecycle:
- **Unconfigured**: Node created but not configured
- **Inactive**: Configured but not active
- **Active**: Running and processing callbacks
- **Finalized**: Node is shutting down

### Topic Communication

Topic communication involves:
- **Publishers**: Send messages to topics
- **Subscribers**: Receive messages from topics
- **DDS Layer**: Handles message distribution
- **Quality of Service**: Configurable policies for reliability and performance

### Message Types

Common message types include:
- **Primitive Types**: bool, int8, int16, int32, int64, uint8, uint16, uint32, uint64, float32, float64, string, char, byte
- **Complex Types**: Custom messages with nested fields
- **Standard Messages**: Defined in common interfaces (std_msgs, geometry_msgs, sensor_msgs)

## Practical Examples

```
// Example: Node with publisher and subscriber in Python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import LaserScan

class CommunicationNode(Node):
    def __init__(self):
        super().__init__('communication_node')

        # Create publisher
        self.publisher = self.create_publisher(
            String,
            'robot_status',
            10
        )

        # Create subscriber
        self.subscription = self.create_subscription(
            LaserScan,
            'laser_scan',
            self.laser_callback,
            10
        )

        # Timer for periodic publishing
        self.timer = self.create_timer(1.0, self.publish_status)
        self.counter = 0

    def laser_callback(self, msg):
        # Process laser scan data
        min_range = min(msg.ranges)
        self.get_logger().info(f'Min range: {min_range}')

        # Publish status update
        status_msg = String()
        status_msg.data = f'Processing scan {self.counter}, min range: {min_range}'
        self.publisher.publish(status_msg)
        self.counter += 1

    def publish_status(self):
        status_msg = String()
        status_msg.data = f'Node status: Running - {self.counter}'
        self.publisher.publish(status_msg)

def main(args=None):
    rclpy.init(args=args)
    node = CommunicationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Custom Message Definition

```
# Custom message: RobotPose.msg
# File: msg/RobotPose.msg
float64 x
float64 y
float64 theta
string frame_id
time timestamp
```

## System Integration Perspective

### Design Patterns

- **Producer-Consumer**: Publishers produce data, subscribers consume it
- **Event Notification**: Topics for broadcasting events
- **Sensor Data Distribution**: Sharing sensor readings across nodes
- **State Broadcasting**: Publishing robot state for visualization

### Best Practices

- **Topic Naming**: Use consistent, descriptive names
- **Message Design**: Keep messages focused and efficient
- **Quality of Service**: Choose appropriate QoS settings for use case
- **Node Design**: Keep nodes focused on single responsibilities

## Diagram Placeholders

![Diagram: Node-topic communication architecture in ROS 2](./img/ch7-node-topic-architecture.png)

![Diagram: Message flow between publisher and subscriber nodes](./img/ch7-message-flow-diagram.png)

## Summary

- Nodes are the fundamental execution units in ROS 2
- Topics enable asynchronous publish/subscribe communication
- Messages define strongly-typed data structures for communication
- Quality of Service settings allow customization of delivery guarantees

## Exercises

1. **Implementation**: Create a ROS 2 node that publishes temperature sensor readings and another node that subscribes to these readings and logs any readings outside a normal range.

2. **Design**: Design a custom message type for representing robot joint states with position, velocity, and effort for multiple joints. Explain your design choices.

3. **Analysis**: Explain when you would use Quality of Service settings like reliability (reliable vs. best-effort) and durability (volatile vs. transient_local) for different types of topics.

4. **Application**: Create a ROS 2 system where multiple sensor nodes publish data to a single fusion node that combines the sensor data into a unified representation.

5. **Problem-solving**: Design a ROS 2 architecture for a robot with multiple sensors (camera, LIDAR, IMU) where each sensor has its own node, and a perception node that needs to synchronize data from all sensors. How would you handle timing and synchronization issues?