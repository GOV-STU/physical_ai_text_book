# 8. Services, Actions, and Parameters

## Introduction

Beyond the publish/subscribe model, ROS 2 provides additional communication patterns that enable synchronous requests, goal-oriented operations, and configuration management. Services provide synchronous request/response communication, actions enable asynchronous goal-oriented interactions with feedback, and parameters allow runtime configuration of nodes. Understanding these communication patterns is essential for building robust and configurable robotics applications.

## Learning Objectives

- Implement and use ROS 2 services for synchronous communication
- Design and execute ROS 2 actions for goal-oriented tasks
- Configure and manage parameters for runtime system configuration
- Choose appropriate communication patterns for different use cases

## Conceptual Foundations

### Services

Services provide synchronous communication:
- **Request/Response Pattern**: Client sends request, server responds
- **Synchronous Execution**: Client waits for response
- **One-to-One Communication**: Direct client-server interaction
- **Error Handling**: Built-in error reporting mechanism

### Actions

Actions enable goal-oriented communication:
- **Goal-Feedback-Result Pattern**: Asynchronous with continuous feedback
- **Long-running Operations**: Suitable for extended tasks
- **Preemption**: Ability to cancel ongoing actions
- **Status Reporting**: Continuous status updates during execution

### Parameters

Parameters enable configuration management:
- **Runtime Configuration**: Change node behavior without restart
- **Type Safety**: Strongly typed parameter values
- **Parameter Descriptions**: Validation and documentation
- **Parameter Events**: Notification of parameter changes

## Technical Explanation

### Service Architecture

Service communication involves:
- **Service Definitions**: Defined in .srv files with request and response
- **Service Servers**: Implement the service functionality
- **Service Clients**: Request service execution
- **DDS Layer**: Handles request/response routing

### Action Architecture

Action communication includes:
- **Action Definitions**: Defined in .action files with goal, feedback, and result
- **Action Servers**: Execute long-running goals
- **Action Clients**: Send goals and receive feedback
- **Goal Management**: Handle goal acceptance, execution, and cancellation

### Parameter System

The parameter system provides:
- **Dynamic Configuration**: Change parameters at runtime
- **Parameter Validation**: Type checking and value validation
- **Parameter Callbacks**: React to parameter changes
- **Parameter Descriptors**: Define parameter constraints and documentation

## Practical Examples

```
// Example: ROS 2 service server in Python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MinimalService(Node):
    def __init__(self):
        super().__init__('minimal_service')
        self.srv = self.create_service(
            AddTwoInts,
            'add_two_ints',
            self.add_two_ints_callback
        )

    def add_two_ints_callback(self, request, response):
        response.sum = request.a + request.b
        self.get_logger().info(f'Returning {response.sum}')
        return response

def main(args=None):
    rclpy.init(args=args)
    minimal_service = MinimalService()
    rclpy.spin(minimal_service)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

```
// Example: ROS 2 service client in Python
import rclpy
from rclpy.node import Node
from example_interfaces.srv import AddTwoInts

class MinimalClient(Node):
    def __init__(self):
        super().__init__('minimal_client')
        self.cli = self.create_client(AddTwoInts, 'add_two_ints')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Service not available, waiting again...')
        self.req = AddTwoInts.Request()

    def send_request(self, a, b):
        self.req.a = a
        self.req.b = b
        future = self.cli.call_async(self.req)
        return future

def main(args=None):
    rclpy.init(args=args)
    minimal_client = MinimalClient()

    future = minimal_client.send_request(1, 2)
    rclpy.spin_until_future_complete(minimal_client, future)

    response = future.result()
    minimal_client.get_logger().info(f'Result: {response.sum}')

    minimal_client.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

```
// Example: ROS 2 action server in Python
import rclpy
from rclpy.action import ActionServer
from rclpy.node import Node
from example_interfaces.action import Fibonacci

class FibonacciActionServer(Node):
    def __init__(self):
        super().__init__('fibonacci_action_server')
        self._action_server = ActionServer(
            self,
            Fibonacci,
            'fibonacci',
            self.execute_callback
        )

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')

        feedback_msg = Fibonacci.Feedback()
        feedback_msg.sequence = [0, 1]

        for i in range(1, goal_handle.request.order):
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal canceled')
                return Fibonacci.Result()

            feedback_msg.sequence.append(
                feedback_msg.sequence[i] + feedback_msg.sequence[i-1]
            )

            goal_handle.publish_feedback(feedback_msg)
            time.sleep(1)

        goal_handle.succeed()
        result = Fibonacci.Result()
        result.sequence = feedback_msg.sequence
        return result
```

### Parameter Example

```
// Example: Parameter management in Python
import rclpy
from rclpy.node import Node

class ParameterNode(Node):
    def __init__(self):
        super().__init__('parameter_node')

        # Declare parameters with default values and descriptions
        self.declare_parameter('robot_name', 'my_robot')
        self.declare_parameter('max_velocity', 1.0)
        self.declare_parameter('safety_margin', 0.5)

        # Get parameter values
        self.robot_name = self.get_parameter('robot_name').value
        self.max_velocity = self.get_parameter('max_velocity').value
        self.safety_margin = self.get_parameter('safety_margin').value

        # Set up parameter callback
        self.add_on_set_parameters_callback(self.parameter_callback)

    def parameter_callback(self, params):
        for param in params:
            if param.name == 'max_velocity' and param.type_ == Parameter.Type.PARAMETER_DOUBLE:
                if param.value > 5.0:
                    return SetParametersResult(successful=False, reason='Max velocity too high')
        return SetParametersResult(successful=True)
```

## System Integration Perspective

### Communication Pattern Selection

- **Services**: Use for synchronous operations that return a result quickly
- **Actions**: Use for long-running operations that need feedback or cancellation
- **Parameters**: Use for configuration that may change during operation

### Best Practices

- **Service Design**: Keep service operations relatively fast
- **Action Design**: Provide meaningful feedback during execution
- **Parameter Design**: Validate parameter values and provide clear descriptions

## Diagram Placeholders

![Diagram: Service communication architecture showing client-server interaction](./img/ch8-service-architecture.png)

![Diagram: Action communication with goal, feedback, and result flow](./img/ch8-action-communication-flow.png)

## Summary

- Services provide synchronous request/response communication
- Actions enable goal-oriented communication with feedback and cancellation
- Parameters allow runtime configuration of nodes
- Each communication pattern serves specific use cases in robotics applications

## Exercises

1. **Implementation**: Create a ROS 2 service that calculates the distance between two points in 2D space. Implement both the service server and client.

2. **Design**: Design a ROS 2 action for moving a robot to a specific location. Define the goal (target position), feedback (current progress), and result (success/failure).

3. **Analysis**: Compare the use of services, actions, and topics for different scenarios. When would you use each communication pattern?

4. **Application**: Create a parameter server that manages robot configuration parameters like maximum speed, safety margins, and operational modes. Implement a node that uses these parameters.

5. **Problem-solving**: Design a system where a robot needs to perform multiple long-running tasks sequentially, but the user should be able to cancel or modify the sequence. How would you structure this using ROS 2 communication patterns?