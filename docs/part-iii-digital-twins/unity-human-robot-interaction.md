# 13. Unity for Human-Robot Interaction

## Introduction

Unity has emerged as a powerful platform for creating immersive simulations and human-robot interaction (HRI) applications. Its advanced rendering capabilities, physics engine, and cross-platform support make it an excellent choice for developing realistic virtual environments where humans and robots can interact safely. Unity's Machine Learning Agents (ML-Agents) toolkit further enables the development of AI-driven robotic behaviors within the simulation environment.

## Learning Objectives

- Understand Unity's capabilities for robotics simulation and HRI
- Implement physics-based robot simulation in Unity
- Create interactive environments for human-robot interaction
- Utilize Unity ML-Agents for AI-driven robot behaviors
- Design intuitive interfaces for human-robot interaction

## Conceptual Foundations

### Unity in Robotics Context

Unity offers several advantages for robotics applications:

- **High-Fidelity Graphics**: Realistic rendering for visual simulation
- **Physics Engine**: Accurate physics simulation with configurable properties
- **Cross-Platform Support**: Deployment to various platforms and devices
- **Asset Store**: Extensive library of 3D models and components
- **Scripting**: Flexible C# scripting for custom behaviors
- **XR Support**: Virtual and augmented reality capabilities

### Human-Robot Interaction Principles

Effective HRI in Unity involves:

- **Intuitive Interfaces**: Natural interaction paradigms for humans
- **Realistic Robot Behavior**: Believable robot responses and actions
- **Safety Simulation**: Safe interaction boundaries and protocols
- **Feedback Mechanisms**: Clear communication of robot state and intentions
- **Adaptive Interaction**: Robot responses that adapt to human behavior

### Simulation Fidelity Trade-offs

Unity simulation considerations:
- **Visual Fidelity**: Realistic appearance vs. computational cost
- **Physics Accuracy**: Simulation accuracy vs. real-time performance
- **Sensor Simulation**: Realistic sensor models vs. computational efficiency
- **Network Latency**: Remote operation considerations

## Technical Explanation

### Unity Robotics Components

Unity robotics integration includes:
- **Robot Framework**: Components for robot kinematics and control
- **Sensor Simulation**: Camera, LIDAR, and other sensor models
- **Physics Simulation**: Accurate collision detection and response
- **ROS Integration**: Communication with ROS-based systems
- **XR Components**: Virtual and augmented reality interfaces

### ML-Agents for Robotics

Unity ML-Agents provides:
- **Reinforcement Learning**: Training AI agents in simulation
- **Curriculum Learning**: Progressive difficulty training
- **Multi-Agent Systems**: Training multiple agents simultaneously
- **Observation Spaces**: Custom observation configurations
- **Action Spaces**: Discrete and continuous action spaces

### Physics Simulation

Unity physics for robotics includes:
- **Rigidbody Components**: Physical properties of robot parts
- **Joint Constraints**: Mechanical joint simulation
- **Collision Detection**: Accurate collision handling
- **Material Properties**: Surface properties and friction

## Practical Examples

```
// Example: Basic robot controller in Unity C#
using UnityEngine;
using System.Collections;

public class RobotController : MonoBehaviour
{
    [Header("Robot Configuration")]
    public float moveSpeed = 5.0f;
    public float turnSpeed = 100.0f;
    public Transform[] joints; // Robot joint transforms

    [Header("Sensor Simulation")]
    public float sensorRange = 10.0f;
    public LayerMask obstacleLayer;

    [Header("ROS Integration")]
    public bool enableROS = false;

    private Rigidbody rb;
    private Vector3 targetPosition;
    private Quaternion targetRotation;

    void Start()
    {
        rb = GetComponent<Rigidbody>();
        targetPosition = transform.position;
        targetRotation = transform.rotation;
    }

    void Update()
    {
        // Handle user input for direct control
        HandleUserInput();

        // Sensor simulation
        SimulateSensors();

        // Update joint positions (simplified)
        UpdateJoints();
    }

    void FixedUpdate()
    {
        // Move robot toward target
        MoveRobot();
    }

    void HandleUserInput()
    {
        // Keyboard input for testing
        float moveX = Input.GetAxis("Horizontal");
        float moveZ = Input.GetAxis("Vertical");

        if (enableROS)
        {
            // Handle ROS commands instead of keyboard
            // This would connect to ROS topics
        }

        // Calculate target movement
        Vector3 movement = new Vector3(moveX, 0, moveZ).normalized;
        targetPosition += transform.TransformDirection(movement) * moveSpeed * Time.deltaTime;
    }

    void SimulateSensors()
    {
        // Simulate proximity sensors
        RaycastHit hit;
        Vector3[] sensorDirections = {
            transform.forward,      // Front
            transform.right,        // Right
            -transform.forward,     // Back
            -transform.right        // Left
        };

        for (int i = 0; i < sensorDirections.Length; i++)
        {
            if (Physics.Raycast(transform.position, sensorDirections[i], out hit, sensorRange, obstacleLayer))
            {
                // Process sensor reading
                float distance = hit.distance;
                Debug.DrawRay(transform.position, sensorDirections[i] * distance, Color.red);

                // Trigger obstacle avoidance if needed
                if (distance < 1.0f)
                {
                    AvoidObstacle(sensorDirections[i]);
                }
            }
            else
            {
                Debug.DrawRay(transform.position, sensorDirections[i] * sensorRange, Color.green);
            }
        }
    }

    void AvoidObstacle(Vector3 direction)
    {
        // Simple obstacle avoidance
        targetPosition += transform.TransformDirection(-Vector3.Cross(direction, Vector3.up)) * 2.0f;
    }

    void MoveRobot()
    {
        // Smooth movement toward target
        Vector3 direction = (targetPosition - transform.position).normalized;
        rb.MovePosition(transform.position + direction * moveSpeed * Time.deltaTime);

        // Smooth rotation toward target
        Quaternion targetLook = Quaternion.LookRotation(direction, Vector3.up);
        rb.MoveRotation(Quaternion.Slerp(transform.rotation, targetLook, turnSpeed * Time.deltaTime));
    }

    void UpdateJoints()
    {
        // Update joint positions based on robot state
        // This would connect to actual robot joint control
        foreach (Transform joint in joints)
        {
            // Apply joint transformations
            // In a real system, this would be driven by robot controller
        }
    }
}
```

### ML-Agents Robot Training Example

```
// Example: ML-Agents robot for navigation
using Unity.MLAgents;
using Unity.MLAgents.Sensors;
using Unity.MLAgents.Actuators;
using UnityEngine;

public class NavigationRobotAgent : Agent
{
    [Header("Navigation Configuration")]
    public Transform target;
    public float moveSpeed = 5.0f;
    public float rotationSpeed = 100.0f;

    [Header("Obstacle Detection")]
    public float sensorRange = 5.0f;
    public LayerMask obstacleLayer;

    private Rigidbody rb;
    private Vector3 initialPosition;

    public override void Initialize()
    {
        rb = GetComponent<Rigidbody>();
        initialPosition = transform.position;
    }

    public override void OnEpisodeBegin()
    {
        // Reset robot position
        rb.velocity = Vector3.zero;
        rb.angularVelocity = Vector3.zero;
        transform.position = initialPosition;

        // Randomize target position
        float randomX = Random.Range(-8f, 8f);
        float randomZ = Random.Range(-8f, 8f);
        target.position = new Vector3(randomX, 0.5f, randomZ);
    }

    public override void CollectObservations(VectorSensor sensor)
    {
        // Agent position and rotation
        sensor.AddObservation(transform.position);
        sensor.AddObservation(transform.rotation.eulerAngles);

        // Target position relative to agent
        Vector3 targetDirection = (target.position - transform.position).normalized;
        sensor.AddObservation(targetDirection);

        // Distance to target
        float distanceToTarget = Vector3.Distance(transform.position, target.position);
        sensor.AddObservation(distanceToTarget);

        // Sensor readings (simulated LIDAR)
        for (int i = 0; i < 8; i++)
        {
            float angle = i * 45f * Mathf.Deg2Rad;
            Vector3 direction = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
            RaycastHit hit;

            if (Physics.Raycast(transform.position, direction, out hit, sensorRange, obstacleLayer))
            {
                sensor.AddObservation(hit.distance / sensorRange); // Normalized distance
            }
            else
            {
                sensor.AddObservation(1.0f); // No obstacle detected
            }
        }
    }

    public override void OnActionReceived(ActionBuffers actions)
    {
        // Actions: [0] - Move forward/backward, [1] - Rotate left/right
        float moveAction = actions.ContinuousActions[0];
        float rotateAction = actions.ContinuousActions[1];

        // Apply movement
        Vector3 movement = transform.forward * moveAction * moveSpeed * Time.deltaTime;
        rb.MovePosition(rb.position + movement);

        // Apply rotation
        float rotation = rotateAction * rotationSpeed * Time.deltaTime;
        rb.MoveRotation(rb.rotation * Quaternion.Euler(0, rotation, 0));

        // Calculate distance to target
        float distanceToTarget = Vector3.Distance(transform.position, target.position);

        // Reward system
        float reward = 0f;

        // Positive reward for getting closer to target
        SetReward(1.0f / Mathf.Max(distanceToTarget, 1.0f));

        // Negative reward for hitting obstacles
        if (IsObstacleNearby())
        {
            SetReward(-1.0f);
            EndEpisode();
        }

        // Positive reward for reaching target
        if (distanceToTarget < 1.0f)
        {
            SetReward(10.0f);
            EndEpisode();
        }

        // Small penalty for taking too long
        SetReward(-0.01f);
    }

    public override void Heuristic(in ActionBuffers actionsOut)
    {
        // Manual control for testing
        var continuousActionsOut = actionsOut.ContinuousActions;
        continuousActionsOut[0] = Input.GetAxis("Vertical"); // Move
        continuousActionsOut[1] = Input.GetAxis("Horizontal"); // Rotate
    }

    bool IsObstacleNearby()
    {
        Collider[] nearbyColliders = Physics.OverlapSphere(transform.position, 0.5f, obstacleLayer);
        return nearbyColliders.Length > 0;
    }
}
```

## System Integration Perspective

### Best Practices

- **Performance Optimization**: Balance visual quality with real-time performance
- **Modular Design**: Create reusable components for different robot types
- **ROS Integration**: Use Unity Robotics packages for ROS communication
- **User Experience**: Design intuitive interfaces for HRI scenarios
- **Validation**: Compare Unity simulation results with real-world data

### Integration Strategies

- **Bridge Architecture**: Connect Unity with ROS/Ros2 systems
- **Cloud Deployment**: Deploy Unity applications to cloud platforms
- **XR Integration**: Implement VR/AR interfaces for immersive HRI
- **Multi-Agent Systems**: Simulate multiple robots and humans simultaneously

## Diagram Placeholders

![Diagram: Unity robotics architecture showing ML-Agents, physics, and sensor simulation](./img/ch13-unity-robotics-architecture.png)

![Diagram: Human-robot interaction interface in Unity environment](./img/ch13-hri-interface-design.png)

## Summary

- Unity provides high-fidelity graphics and physics for robotics simulation
- ML-Agents enables AI training for robotic behaviors
- Human-robot interaction requires intuitive interface design
- ROS integration enables connection with real robotic systems

## Exercises

1. **Implementation**: Create a Unity scene with a simple robot that can navigate to targets while avoiding obstacles. Implement basic sensor simulation.

2. **Design**: Design a Unity-based interface for teleoperating a real robot. Consider how to display robot state, sensor data, and provide intuitive controls.

3. **Analysis**: Compare Unity with other simulation platforms (Gazebo, Webots, MuJoCo) for different robotics applications. What are the trade-offs?

4. **Application**: Create a Unity ML-Agents training environment for a robot manipulation task. Define appropriate observation and action spaces.

5. **Problem-solving**: Design a Unity-based training system for human-robot collaboration tasks. How would you simulate both human and robot behaviors in the same environment?