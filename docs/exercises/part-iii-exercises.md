# Part III Exercises: Digital Twins & Robot Brains

## Exercise 3.1: Gazebo World Creation
**Difficulty**: Beginner

Create a Gazebo world file with a simple environment containing at least 3 different objects (e.g., a box, a cylinder, and a sphere) with different physical properties (mass, friction, restitution). Include proper lighting and spawn a simple robot model in the environment.

## Exercise 3.2: Sensor Simulation in Gazebo
**Difficulty**: Beginner

Configure a robot model in Gazebo with both a camera sensor and a LIDAR sensor. Set appropriate parameters for each sensor (resolution, range, update rate) and verify that the sensors publish data to ROS topics when the simulation runs.

## Exercise 3.3: Unity Robot Controller
**Difficulty**: Intermediate

Create a Unity scene with a simple robot model that can be controlled via keyboard inputs. Implement basic physics interactions and create a simple navigation task (e.g., moving the robot to a target location while avoiding obstacles).

## Exercise 3.4: Isaac Sim Robot Spawning
**Difficulty**: Intermediate

Using Isaac Sim's Python API, write a script that spawns a robot in the environment, moves it to a specific location, and collects sensor data from its onboard sensors. Include proper initialization and cleanup procedures.

## Exercise 3.5: Isaac ROS Navigation Pipeline
**Difficulty**: Advanced

Design and implement a complete navigation pipeline using Isaac ROS and Navigation2. This should include sensor processing, costmap generation, path planning, and robot control. Test the pipeline in simulation with various obstacle configurations and analyze the performance.