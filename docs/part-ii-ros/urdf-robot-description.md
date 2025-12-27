# 10. URDF & Robot Description

## Introduction

Unified Robot Description Format (URDF) is the standard XML-based format for representing robot models in ROS. URDF describes the physical and visual properties of a robot, including its kinematic structure, visual appearance, collision geometry, and inertial properties. Understanding URDF is essential for robot simulation, visualization, and control in ROS-based systems.

## Learning Objectives

- Understand the structure and components of URDF files
- Create URDF descriptions for simple and complex robots
- Define visual, collision, and inertial properties
- Apply URDF in simulation and visualization tools

## Conceptual Foundations

### URDF Components

URDF describes robots through several key elements:

- **Links**: Rigid bodies that make up the robot structure
- **Joints**: Connections between links with specific degrees of freedom
- **Visual Elements**: Appearance for visualization and rendering
- **Collision Elements**: Geometry for collision detection
- **Inertial Elements**: Mass properties for physics simulation
- **Materials**: Visual properties like color and texture

### Robot Kinematics

URDF represents robot kinematics through:
- **Kinematic Chains**: Series of connected links and joints
- **Tree Structure**: Hierarchical representation of robot parts
- **Base Frame**: Root of the kinematic tree
- **End Effectors**: Terminal links for interaction

## Technical Explanation

### Link Definition

Links specify rigid bodies with:
- **Inertial Properties**: Mass, center of mass, and inertia tensor
- **Visual Properties**: Shape, geometry, and material for display
- **Collision Properties**: Shape and geometry for collision detection

### Joint Definition

Joints connect links with specific motion types:
- **Fixed**: No motion between links
- **Revolute**: Single axis rotation with limits
- **Continuous**: Unlimited single axis rotation
- **Prismatic**: Single axis translation with limits
- **Floating**: Six degrees of freedom
- **Planar**: Motion in a plane

### Mathematical Representation

URDF uses transformation matrices to represent:
- **Joint Transforms**: Position and orientation of joint relative to parent
- **Link Poses**: Position and orientation of link elements
- **Kinematic Chains**: Forward and inverse kinematics calculations

## Practical Examples

```
<!-- Example: Simple 2-DOF manipulator URDF -->
<?xml version="1.0"?>
<robot name="simple_arm">
  <!-- Base link -->
  <link name="base_link">
    <visual>
      <geometry>
        <cylinder length="0.1" radius="0.1"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <cylinder length="0.1" radius="0.1"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="1"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>
  </link>

  <!-- First joint -->
  <joint name="joint1" type="revolute">
    <parent link="base_link"/>
    <child link="link1"/>
    <origin xyz="0 0 0.05" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <!-- First link -->
  <link name="link1">
    <visual>
      <geometry>
        <box size="0.05 0.05 0.3"/>
      </geometry>
      <material name="red">
        <color rgba="1 0 0 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.05 0.05 0.3"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.5"/>
      <inertia ixx="0.005" ixy="0" ixz="0" iyy="0.005" iyz="0" izz="0.001"/>
    </inertial>
  </link>

  <!-- Second joint -->
  <joint name="joint2" type="revolute">
    <parent link="link1"/>
    <child link="link2"/>
    <origin xyz="0 0 0.15" rpy="0 0 0"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <!-- Second link -->
  <link name="link2">
    <visual>
      <geometry>
        <box size="0.05 0.05 0.2"/>
      </geometry>
      <material name="green">
        <color rgba="0 1 0 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <box size="0.05 0.05 0.2"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.3"/>
      <inertia ixx="0.002" ixy="0" ixz="0" iyy="0.002" iyz="0" izz="0.0005"/>
    </inertial>
  </link>

  <!-- End effector -->
  <joint name="ee_joint" type="fixed">
    <parent link="link2"/>
    <child link="end_effector"/>
    <origin xyz="0 0 0.1" rpy="0 0 0"/>
  </joint>

  <link name="end_effector">
    <visual>
      <geometry>
        <sphere radius="0.02"/>
      </geometry>
      <material name="yellow">
        <color rgba="1 1 0 1"/>
      </material>
    </visual>
    <collision>
      <geometry>
        <sphere radius="0.02"/>
      </geometry>
    </collision>
    <inertial>
      <mass value="0.01"/>
      <inertia ixx="0.000001" ixy="0" ixz="0" iyy="0.000001" iyz="0" izz="0.000001"/>
    </inertial>
  </link>
</robot>
```

### Xacro for Complex URDFs

```
<!-- Example: Xacro macro for repeated elements -->
<?xml version="1.0"?>
<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="xacro_arm">

  <!-- Define properties -->
  <xacro:property name="M_PI" value="3.1415926535897931" />

  <!-- Macro for creating arm segments -->
  <xacro:macro name="arm_segment" params="name parent xyz length radius">
    <joint name="${name}_joint" type="revolute">
      <parent link="${parent}"/>
      <child link="${name}_link"/>
      <origin xyz="${xyz}" rpy="0 0 0"/>
      <axis xyz="0 1 0"/>
      <limit lower="-${M_PI/2}" upper="${M_PI/2}" effort="100" velocity="1"/>
    </joint>

    <link name="${name}_link">
      <visual>
        <geometry>
          <cylinder length="${length}" radius="${radius}"/>
        </geometry>
        <origin xyz="0 0 ${length/2}" rpy="0 0 0"/>
        <material name="light_grey">
          <color rgba="0.8 0.8 0.8 1.0"/>
        </material>
      </visual>
      <collision>
        <geometry>
          <cylinder length="${length}" radius="${radius}"/>
        </geometry>
        <origin xyz="0 0 ${length/2}" rpy="0 0 0"/>
      </collision>
      <inertial>
        <mass value="0.5"/>
        <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.001"/>
      </inertial>
    </link>
  </xacro:macro>

  <!-- Base link -->
  <link name="base_link">
    <visual>
      <geometry>
        <cylinder length="0.1" radius="0.1"/>
      </geometry>
      <material name="blue">
        <color rgba="0 0 1 1"/>
      </material>
    </visual>
    <inertial>
      <mass value="1"/>
      <inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/>
    </inertial>
  </link>

  <!-- Create arm segments using macro -->
  <xacro:arm_segment name="segment1" parent="base_link" xyz="0 0 0.05" length="0.3" radius="0.05"/>
  <xacro:arm_segment name="segment2" parent="segment1_link" xyz="0 0 0.3" length="0.25" radius="0.04"/>

</robot>
```

## System Integration Perspective

### Tools and Visualization

- **RViz**: Visualize robot models and sensor data
- **Gazebo**: Physics simulation with URDF models
- **URDF Viewer**: Simple visualization tools
- **MoveIt**: Motion planning with URDF robot models

### Best Practices

- **Hierarchical Structure**: Organize links and joints logically
- **Consistent Naming**: Use clear, consistent naming conventions
- **Proper Inertials**: Include realistic inertial properties
- **Collision vs Visual**: Separate collision and visual geometry appropriately
- **Xacro for Complexity**: Use Xacro for complex or repetitive models

## Diagram Placeholders

![Diagram: URDF structure showing links, joints, and their relationships](./img/ch10-urdf-structure.png)

![Diagram: Example robot model with URDF components visualization](./img/ch10-urdf-robot-model.png)

## Summary

- URDF describes robot structure, appearance, and physics properties
- Links and joints form the kinematic structure
- Visual, collision, and inertial elements define robot properties
- Xacro enables parameterized and reusable URDF definitions

## Exercises

1. **Implementation**: Create a URDF file for a simple mobile robot with a rectangular body and four wheels. Include visual and collision properties.

2. **Design**: Design a URDF for a 6-DOF robotic arm. Define the kinematic chain, joint limits, and appropriate inertial properties.

3. **Analysis**: Explain the differences between visual, collision, and inertial elements in URDF. Why are all three necessary?

4. **Application**: Create a Xacro file that defines a parameterized robot model. Show how changing parameters affects the resulting URDF.

5. **Problem-solving**: Design a URDF for a humanoid robot with multiple limbs. Consider the challenges of representing a complex kinematic structure and how to organize the model hierarchically.