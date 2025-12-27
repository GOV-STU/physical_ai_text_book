# Part II Exercises: The Robotic Nervous System (ROS 2)

## Exercise 2.1: ROS 2 Node Communication
**Difficulty**: Beginner

Create a simple ROS 2 publisher node that publishes temperature readings (simulated) every 2 seconds to a topic called "temperature_data". Then create a subscriber node that subscribes to this topic and logs the received temperatures. Include proper error handling and logging.

## Exercise 2.2: Custom Message Definition
**Difficulty**: Beginner

Define a custom ROS 2 message type for representing a robot's joint state that includes position, velocity, and effort for 6 joints. Create the .msg file and write a simple publisher that sends messages of this type.

## Exercise 2.3: ROS 2 Service Implementation
**Difficulty**: Intermediate

Implement a ROS 2 service that calculates the distance between two 2D points. The service should accept two points as input (x, y coordinates) and return the Euclidean distance. Create both the service definition and client/server implementations.

## Exercise 2.4: Action Server for Robot Movement
**Difficulty**: Intermediate

Create a ROS 2 action server that simulates moving a robot to a target location. The action should provide feedback on the robot's progress and return the final result. Include the ability to cancel the action if needed.

## Exercise 2.5: URDF Robot Design
**Difficulty**: Advanced

Design a URDF file for a simple 3-DOF robotic arm. Include proper joint definitions, visual/collision geometry, and inertial properties. Validate your URDF file and test it in RViz. Explain your design choices for each joint type and link dimension.