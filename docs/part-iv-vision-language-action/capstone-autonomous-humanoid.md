# 20. Capstone: The Autonomous Humanoid

## Introduction

The Autonomous Humanoid represents the culmination of all concepts explored throughout this textbook, integrating Physical AI, robotics systems, simulation, ROS, digital twins, and Vision-Language-Action capabilities into a unified, intelligent system. This capstone chapter synthesizes the knowledge from all previous chapters to design, implement, and validate an autonomous humanoid robot capable of complex tasks in real-world environments. The Autonomous Humanoid embodies the principles of multimodal intelligence, adaptive behavior, and safe human-robot interaction.

## Learning Objectives

- Integrate all concepts from the textbook into a cohesive humanoid robot system
- Design a multimodal perception system combining vision, language, and action
- Implement autonomous decision-making for complex humanoid tasks
- Validate the system through simulation and real-world testing
- Evaluate the performance and safety of the autonomous humanoid

## Conceptual Foundations

### Humanoid Robot Architecture

The autonomous humanoid integrates multiple subsystems:

- **Physical Platform**: Humanoid morphology with multiple degrees of freedom
- **Perception System**: Multimodal sensors for environment understanding
- **Cognition Engine**: AI system for reasoning and decision making
- **Action System**: Motor control for physical interaction
- **Communication Interface**: Natural interaction with humans
- **Safety System**: Ensuring safe operation in human environments

### Multimodal Integration

The humanoid system combines:
- **Visual Processing**: Scene understanding and object recognition
- **Auditory Processing**: Speech recognition and sound localization
- **Tactile Sensing**: Contact and force feedback
- **Proprioception**: Body state awareness
- **Language Understanding**: Natural language interaction
- **Action Execution**: Coordinated motor control

### Autonomy Levels

The humanoid achieves different levels of autonomy:
- **Task Autonomy**: Independent execution of specific tasks
- **Behavioral Autonomy**: Adaptive behavior based on context
- **Social Autonomy**: Appropriate interaction with humans
- **Cognitive Autonomy**: Independent decision making in novel situations

## Technical Explanation

### System Architecture

The humanoid system architecture includes:
- **Sensor Fusion Layer**: Integration of multiple sensor modalities
- **World Modeling**: Dynamic representation of environment and self
- **Planning and Control**: High-level task planning and low-level control
- **Learning System**: Continuous adaptation and improvement
- **Human-Robot Interface**: Natural interaction modalities
- **Safety Management**: Risk assessment and mitigation

### Hardware Requirements

For a full-scale autonomous humanoid:
- **Actuation System**: High-torque motors for joint control
- **Sensing System**: Cameras, microphones, IMUs, force/torque sensors
- **Computing Platform**: High-performance embedded computers
- **Power System**: Long-lasting, safe power management
- **Communication System**: Wireless connectivity for remote operations

### Software Integration

The software stack includes:
- **Real-time Control**: Low-latency motor control and sensor processing
- **Perception Pipeline**: Visual, auditory, and tactile processing
- **Cognitive System**: Planning, reasoning, and learning
- **Human Interface**: Natural language and gesture recognition
- **Safety Framework**: Continuous monitoring and emergency responses

## Practical Examples

```
# Example: Autonomous Humanoid System Integration
import numpy as np
import torch
import rospy
from sensor_msgs.msg import Image, JointState, Imu
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from cv_bridge import CvBridge
import speech_recognition as sr
import pyttsx3
import threading
import queue
import time
from typing import Dict, List, Any, Optional

class AutonomousHumanoid:
    def __init__(self):
        # Initialize ROS node
        rospy.init_node('autonomous_humanoid', anonymous=True)

        # Initialize subsystems
        self.cv_bridge = CvBridge()
        self.speech_recognizer = sr.Recognizer()
        self.text_to_speech = pyttsx3.init()

        # State variables
        self.current_pose = None
        self.joint_states = None
        self.camera_image = None
        self.audio_queue = queue.Queue()
        self.command_queue = queue.Queue()

        # Humanoid configuration
        self.joint_names = [
            'head_pan', 'head_tilt', 'left_shoulder', 'left_elbow',
            'right_shoulder', 'right_elbow', 'left_hip', 'left_knee',
            'left_ankle', 'right_hip', 'right_knee', 'right_ankle'
        ]
        self.num_joints = len(self.joint_names)

        # Initialize perception systems
        self.setup_subscribers()

        # Initialize AI systems
        self.setup_ai_systems()

        # Initialize safety systems
        self.safety_enabled = True
        self.emergency_stop = False

        print("Autonomous Humanoid initialized")

    def setup_subscribers(self):
        """Setup ROS subscribers for sensor data"""
        # Subscribe to joint states
        rospy.Subscriber('/joint_states', JointState, self.joint_state_callback)

        # Subscribe to camera feed
        rospy.Subscriber('/camera/rgb/image_raw', Image, self.camera_callback)

        # Subscribe to IMU data
        rospy.Subscriber('/imu/data', Imu, self.imu_callback)

        # Subscribe to pose estimates
        rospy.Subscriber('/robot_pose', PoseStamped, self.pose_callback)

        print("Subscribers configured")

    def setup_ai_systems(self):
        """Setup AI and cognitive systems"""
        # Vision system (simulated)
        self.vision_system = VisionSystem()

        # Language system (simulated)
        self.language_system = LanguageSystem()

        # Decision making system
        self.decision_maker = AutonomousDecisionMaker()

        # Action planner
        self.action_planner = ActionPlanner()

        print("AI systems configured")

    def joint_state_callback(self, data):
        """Callback for joint state updates"""
        self.joint_states = {
            'position': dict(zip(data.name, data.position)),
            'velocity': dict(zip(data.name, data.velocity)),
            'effort': dict(zip(data.name, data.effort))
        }

    def camera_callback(self, data):
        """Callback for camera image"""
        try:
            self.camera_image = self.cv_bridge.imgmsg_to_cv2(data, "bgr8")
        except Exception as e:
            print(f"Error processing camera image: {e}")

    def imu_callback(self, data):
        """Callback for IMU data"""
        self.imu_data = {
            'orientation': [data.orientation.x, data.orientation.y, data.orientation.z, data.orientation.w],
            'angular_velocity': [data.angular_velocity.x, data.angular_velocity.y, data.angular_velocity.z],
            'linear_acceleration': [data.linear_acceleration.x, data.linear_acceleration.y, data.linear_acceleration.z]
        }

    def pose_callback(self, data):
        """Callback for robot pose"""
        self.current_pose = {
            'position': [data.pose.position.x, data.pose.position.y, data.pose.position.z],
            'orientation': [data.pose.orientation.x, data.pose.orientation.y, data.pose.orientation.z, data.pose.orientation.w]
        }

    def listen_for_commands(self):
        """Continuously listen for voice commands"""
        with sr.Microphone() as source:
            self.speech_recognizer.adjust_for_ambient_noise(source)

            while not rospy.is_shutdown():
                try:
                    print("Listening for commands...")
                    audio = self.speech_recognizer.listen(source, timeout=1.0)

                    # Recognize speech
                    command_text = self.speech_recognizer.recognize_google(audio)
                    print(f"Heard command: {command_text}")

                    # Add to command queue
                    self.command_queue.put(command_text)

                except sr.WaitTimeoutError:
                    # No speech detected, continue listening
                    continue
                except sr.UnknownValueError:
                    print("Could not understand audio")
                    continue
                except sr.RequestError as e:
                    print(f"Speech recognition error: {e}")
                    continue

    def process_commands(self):
        """Process commands from the queue"""
        while not rospy.is_shutdown():
            try:
                # Get command from queue
                if not self.command_queue.empty():
                    command = self.command_queue.get_nowait()

                    # Process the command
                    self.execute_command(command)

            except queue.Empty:
                # No command in queue, continue
                time.sleep(0.1)
                continue

    def execute_command(self, command: str):
        """Execute a natural language command"""
        print(f"Processing command: {command}")

        # Use language system to parse command
        parsed_command = self.language_system.parse_command(command)

        if parsed_command['type'] == 'navigation':
            self.execute_navigation_command(parsed_command)
        elif parsed_command['type'] == 'manipulation':
            self.execute_manipulation_command(parsed_command)
        elif parsed_command['type'] == 'interaction':
            self.execute_interaction_command(parsed_command)
        elif parsed_command['type'] == 'information':
            self.execute_information_command(parsed_command)
        else:
            self.speak_response("I don't understand that command.")

    def execute_navigation_command(self, command: Dict[str, Any]):
        """Execute navigation commands"""
        target_location = command.get('target_location', 'unknown')

        if target_location == 'unknown':
            self.speak_response("I need to know where to go.")
            return

        # Plan navigation
        navigation_plan = self.action_planner.plan_navigation(target_location, self.current_pose)

        if navigation_plan:
            self.speak_response(f"Going to {target_location}.")

            # Execute navigation
            success = self.execute_navigation_plan(navigation_plan)

            if success:
                self.speak_response(f"I have reached {target_location}.")
            else:
                self.speak_response("I couldn't reach the destination safely.")
        else:
            self.speak_response(f"I cannot navigate to {target_location}.")

    def execute_manipulation_command(self, command: Dict[str, Any]):
        """Execute manipulation commands"""
        action = command.get('action', 'unknown')
        object_name = command.get('object', 'unknown')

        # Use vision system to locate object
        object_pose = self.vision_system.locate_object(object_name, self.camera_image)

        if object_pose is None:
            self.speak_response(f"I cannot find the {object_name}.")
            return

        # Plan manipulation
        manipulation_plan = self.action_planner.plan_manipulation(
            action, object_pose, self.joint_states
        )

        if manipulation_plan:
            self.speak_response(f"Performing {action} on the {object_name}.")

            # Execute manipulation
            success = self.execute_manipulation_plan(manipulation_plan)

            if success:
                self.speak_response(f"Successfully performed {action} on the {object_name}.")
            else:
                self.speak_response(f"Could not perform {action} on the {object_name}.")
        else:
            self.speak_response(f"I cannot perform {action} on the {object_name}.")

    def execute_interaction_command(self, command: Dict[str, Any]):
        """Execute interaction commands"""
        interaction_type = command.get('interaction_type', 'unknown')

        if interaction_type == 'greeting':
            self.speak_response("Hello! How can I help you today?")
        elif interaction_type == 'question':
            question = command.get('content', 'unknown')
            response = self.answer_question(question)
            self.speak_response(response)
        elif interaction_type == 'story':
            story = command.get('content', 'random')
            self.tell_story(story)

    def execute_information_command(self, command: Dict[str, Any]):
        """Execute information commands"""
        info_type = command.get('info_type', 'status')

        if info_type == 'status':
            status = self.get_system_status()
            self.speak_response(status)
        elif info_type == 'time':
            current_time = time.strftime("%H:%M")
            self.speak_response(f"The current time is {current_time}.")
        elif info_type == 'weather':
            weather = self.get_weather_info()  # Simulated
            self.speak_response(f"The weather is {weather}.")

    def execute_navigation_plan(self, plan: List[Dict[str, Any]]) -> bool:
        """Execute a navigation plan"""
        # In a real system, this would send commands to the navigation stack
        # For simulation, we'll just return success
        for step in plan:
            # Check safety constraints
            if not self.check_safety_constraints(step):
                print("Safety constraint violated during navigation")
                return False

            # Simulate navigation step
            time.sleep(0.5)  # Simulate time for movement

        return True

    def execute_manipulation_plan(self, plan: List[Dict[str, Any]]) -> bool:
        """Execute a manipulation plan"""
        # In a real system, this would send commands to the manipulator controller
        # For simulation, we'll just return success
        for step in plan:
            # Check safety constraints
            if not self.check_safety_constraints(step):
                print("Safety constraint violated during manipulation")
                return False

            # Simulate manipulation step
            time.sleep(0.3)  # Simulate time for movement

        return True

    def check_safety_constraints(self, action: Dict[str, Any]) -> bool:
        """Check if an action violates safety constraints"""
        if not self.safety_enabled:
            return True

        # Check various safety constraints
        # This is a simplified safety check
        if action.get('type') == 'navigation':
            target = action.get('target', {})
            if 'x' in target and 'y' in target:
                # Check if target is in safe area
                if abs(target['x']) > 10 or abs(target['y']) > 10:
                    return False  # Outside safe area

        # Check for collision risk based on IMU data
        if hasattr(self, 'imu_data'):
            linear_acc = self.imu_data['linear_acceleration']
            if max(abs(a) for a in linear_acc) > 10.0:  # High acceleration detected
                return False  # Potential safety issue

        return True

    def speak_response(self, text: str):
        """Speak a response using text-to-speech"""
        print(f"Speaking: {text}")
        self.text_to_speech.say(text)
        self.text_to_speech.runAndWait()

    def get_system_status(self) -> str:
        """Get current system status"""
        status_parts = ["I am operational and ready to assist."]

        if self.current_pose:
            x, y, z = self.current_pose['position'][:3]
            status_parts.append(f"My current position is X: {x:.2f}, Y: {y:.2f}, Z: {z:.2f}.")

        if self.joint_states:
            status_parts.append(f"I have {len(self.joint_states['position'])} joints active.")

        return " ".join(status_parts)

    def answer_question(self, question: str) -> str:
        """Answer a question (simplified implementation)"""
        # In a real system, this would use a more sophisticated QA system
        responses = {
            'how are you': 'I am functioning well, thank you for asking!',
            'what can you do': 'I can navigate, manipulate objects, and interact with you through speech.',
            'what is your name': 'I am an autonomous humanoid robot designed to assist you.',
            'what time is it': f"It is currently {time.strftime('%H:%M')}."
        }

        question_lower = question.lower()
        for key, response in responses.items():
            if key in question_lower:
                return response

        return "I'm not sure how to answer that question."

    def tell_story(self, topic: str = 'random'):
        """Tell a story based on the topic"""
        stories = {
            'robot': "Once upon a time, there was a robot who learned to help people...",
            'friendship': "A tale of friendship between humans and robots...",
            'adventure': "An adventure in a world where humans and robots work together..."
        }

        story = stories.get(topic, stories['robot'])
        self.speak_response(story)

    def get_weather_info(self) -> str:
        """Get weather information (simulated)"""
        # In a real system, this would connect to a weather API
        import random
        conditions = ['sunny', 'cloudy', 'rainy', 'partly cloudy']
        return random.choice(conditions)

    def start_system(self):
        """Start the autonomous humanoid system"""
        print("Starting autonomous humanoid system...")

        # Start listening thread
        listen_thread = threading.Thread(target=self.listen_for_commands, daemon=True)
        listen_thread.start()

        # Start command processing thread
        command_thread = threading.Thread(target=self.process_commands, daemon=True)
        command_thread.start()

        print("Autonomous humanoid system running. Ready for commands.")

    def emergency_stop(self):
        """Emergency stop for safety"""
        self.safety_enabled = False
        self.emergency_stop = True
        print("Emergency stop activated!")

class VisionSystem:
    """Simplified vision system for the humanoid"""
    def __init__(self):
        self.object_detector = None  # In practice, this would be a CNN or similar
        self.pose_estimator = None   # For estimating object poses

    def locate_object(self, object_name: str, image) -> Optional[Dict[str, Any]]:
        """Locate an object in the image"""
        # In a real system, this would use computer vision algorithms
        # For simulation, return a random pose
        if object_name:
            return {
                'position': [1.0, 0.5, 0.8],  # x, y, z in robot's coordinate frame
                'confidence': 0.9
            }
        return None

    def recognize_scene(self, image) -> Dict[str, Any]:
        """Recognize the current scene"""
        # In a real system, this would classify the scene
        return {
            'scene_type': 'indoor',
            'objects': ['table', 'chair', 'person'],
            'layout': 'structured'
        }

class LanguageSystem:
    """Simplified language system for the humanoid"""
    def __init__(self):
        self.command_patterns = {
            'navigation': [
                'go to (.+)', 'navigate to (.+)', 'move to (.+)', 'walk to (.+)'
            ],
            'manipulation': [
                'pick up (.+)', 'grasp (.+)', 'take (.+)', 'lift (.+)',
                'place (.+) on (.+)', 'put (.+) on (.+)'
            ],
            'interaction': [
                'hello', 'hi', 'good morning', 'good afternoon',
                'how are you', 'what can you do', 'tell me a story'
            ]
        }

    def parse_command(self, command: str) -> Dict[str, Any]:
        """Parse a natural language command"""
        command_lower = command.lower()

        # Check for navigation commands
        for pattern in self.command_patterns['navigation']:
            import re
            match = re.search(pattern, command_lower)
            if match:
                return {
                    'type': 'navigation',
                    'target_location': match.group(1),
                    'raw_command': command
                }

        # Check for manipulation commands
        for pattern in self.command_patterns['manipulation']:
            import re
            match = re.search(pattern, command_lower)
            if match:
                if 'place' in command_lower or 'put' in command_lower:
                    return {
                        'type': 'manipulation',
                        'action': 'place',
                        'object': match.group(1),
                        'target': match.group(2),
                        'raw_command': command
                    }
                else:
                    return {
                        'type': 'manipulation',
                        'action': 'pick_up',
                        'object': match.group(1),
                        'raw_command': command
                    }

        # Check for interaction commands
        for pattern in self.command_patterns['interaction']:
            if pattern in command_lower:
                return {
                    'type': 'interaction',
                    'interaction_type': 'greeting' if pattern in ['hello', 'hi'] else 'question',
                    'content': command,
                    'raw_command': command
                }

        # Default to information request
        return {
            'type': 'information',
            'info_type': 'status',
            'raw_command': command
        }

class ActionPlanner:
    """Simplified action planner for the humanoid"""
    def __init__(self):
        pass

    def plan_navigation(self, target_location: str, current_pose: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Plan a navigation sequence to the target location"""
        # In a real system, this would use path planning algorithms
        # For simulation, return a simple plan
        if current_pose and target_location:
            # Simulate planning a path
            return [
                {'type': 'navigate', 'target': {'x': 1.0, 'y': 1.0}, 'action': 'move_forward'},
                {'type': 'navigate', 'target': {'x': 2.0, 'y': 1.0}, 'action': 'turn_right'},
                {'type': 'navigate', 'target': {'x': 2.0, 'y': 2.0}, 'action': 'move_forward'}
            ]
        return []

    def plan_manipulation(self, action: str, object_pose: Dict[str, Any], joint_states: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Plan a manipulation sequence"""
        # In a real system, this would use motion planning algorithms
        # For simulation, return a simple plan
        if object_pose and action:
            return [
                {'type': 'manipulation', 'action': 'approach', 'target': object_pose['position']},
                {'type': 'manipulation', 'action': action, 'object': object_pose['position']},
                {'type': 'manipulation', 'action': 'return_to_home'}
            ]
        return []

def main():
    """Main function to run the autonomous humanoid"""
    print("Initializing Autonomous Humanoid System...")

    # Create the humanoid system
    humanoid = AutonomousHumanoid()

    # Start the system
    humanoid.start_system()

    print("Autonomous Humanoid is ready for commands!")
    print("Speak naturally to interact with the robot.")

    try:
        # Keep the main thread alive
        while not rospy.is_shutdown():
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down autonomous humanoid...")
        humanoid.emergency_stop()

if __name__ == "__main__":
    main()
```

### Complete System Integration Example

```
# Example: Complete autonomous humanoid integration with safety and learning
import numpy as np
import torch
import torch.nn as nn
import rospy
from std_msgs.msg import Float32MultiArray
from sensor_msgs.msg import JointState
from geometry_msgs.msg import Twist
import threading
import time
from collections import deque

class HumanoidSafetySystem:
    """Safety system for the autonomous humanoid"""
    def __init__(self):
        self.safety_thresholds = {
            'joint_torque': 100.0,  # N*m
            'joint_velocity': 2.0,  # rad/s
            'acceleration': 5.0,    # m/s^2
            'temperature': 80.0,    # degrees C
            'power_draw': 500.0     # watts
        }

        self.monitoring_data = {
            'joint_torques': deque(maxlen=100),
            'joint_velocities': deque(maxlen=100),
            'accelerations': deque(maxlen=100),
            'temperatures': deque(maxlen=100),
            'power_draws': deque(maxlen=100)
        }

        self.emergency_stop_active = False
        self.safety_violations = []

    def monitor_system(self, joint_states, imu_data, power_data):
        """Monitor system for safety violations"""
        violations = []

        # Check joint torques
        if joint_states and 'effort' in joint_states:
            max_torque = max(abs(effort) for effort in joint_states['effort'].values())
            if max_torque > self.safety_thresholds['joint_torque']:
                violations.append(f"Joint torque limit exceeded: {max_torque:.2f} > {self.safety_thresholds['joint_torque']}")

        # Check joint velocities
        if joint_states and 'velocity' in joint_states:
            max_velocity = max(abs(vel) for vel in joint_states['velocity'].values())
            if max_velocity > self.safety_thresholds['joint_velocity']:
                violations.append(f"Joint velocity limit exceeded: {max_velocity:.2f} > {self.safety_thresholds['joint_velocity']}")

        # Check accelerations
        if imu_data:
            linear_acc = np.array(imu_data['linear_acceleration'])
            acc_magnitude = np.linalg.norm(linear_acc)
            if acc_magnitude > self.safety_thresholds['acceleration']:
                violations.append(f"Acceleration limit exceeded: {acc_magnitude:.2f} > {self.safety_thresholds['acceleration']}")

        # Check temperatures and power
        if power_data:
            # Simulated checks
            if power_data.get('temperature', 25) > self.safety_thresholds['temperature']:
                violations.append(f"Temperature limit exceeded: {power_data['temperature']:.2f} > {self.safety_thresholds['temperature']}")

            if power_data.get('power_draw', 0) > self.safety_thresholds['power_draw']:
                violations.append(f"Power draw limit exceeded: {power_data['power_draw']:.2f} > {self.safety_thresholds['power_draw']}")

        # Update monitoring data
        if joint_states and 'effort' in joint_states:
            self.monitoring_data['joint_torques'].append(
                max(abs(effort) for effort in joint_states['effort'].values())
            )

        if joint_states and 'velocity' in joint_states:
            self.monitoring_data['joint_velocities'].append(
                max(abs(vel) for vel in joint_states['velocity'].values())
            )

        if imu_data:
            self.monitoring_data['accelerations'].append(
                np.linalg.norm(np.array(imu_data['linear_acceleration']))
            )

        # Process violations
        if violations:
            self.safety_violations.extend(violations)
            if len(violations) > 3:  # Multiple violations indicate serious issue
                self.emergency_stop_active = True
                print(f"EMERGENCY STOP ACTIVATED: {violations}")

        return violations

    def get_safety_status(self):
        """Get current safety status"""
        return {
            'emergency_stop': self.emergency_stop_active,
            'violations_count': len(self.safety_violations),
            'recent_violations': self.safety_violations[-5:] if self.safety_violations else [],
            'monitoring_summary': {
                'max_torque': max(self.monitoring_data['joint_torques']) if self.monitoring_data['joint_torques'] else 0,
                'max_velocity': max(self.monitoring_data['joint_velocities']) if self.monitoring_data['joint_velocities'] else 0,
                'max_acceleration': max(self.monitoring_data['accelerations']) if self.monitoring_data['accelerations'] else 0
            }
        }

class HumanoidLearningSystem:
    """Learning system for the autonomous humanoid"""
    def __init__(self, state_dim=50, action_dim=12):
        self.state_dim = state_dim
        self.action_dim = action_dim

        # Neural network for learning
        self.learning_network = nn.Sequential(
            nn.Linear(state_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 256),
            nn.ReLU(),
            nn.Linear(256, action_dim)
        )

        self.optimizer = torch.optim.Adam(self.learning_network.parameters(), lr=1e-3)
        self.replay_buffer = deque(maxlen=10000)

        # Learning parameters
        self.gamma = 0.95  # Discount factor
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.01

        self.step_count = 0
        self.update_freq = 10

    def get_action(self, state, training=True):
        """Get action from the learning system"""
        state_tensor = torch.FloatTensor(state).unsqueeze(0)

        if training and np.random.random() < self.epsilon:
            # Random action for exploration
            return np.random.randint(0, self.action_dim)

        # Greedy action based on network
        with torch.no_grad():
            q_values = self.learning_network(state_tensor)
            return q_values.argmax().item()

    def store_experience(self, state, action, reward, next_state, done):
        """Store experience for learning"""
        self.replay_buffer.append((state, action, reward, next_state, done))

    def train(self, batch_size=32):
        """Train the learning network"""
        if len(self.replay_buffer) < batch_size:
            return

        # Sample batch
        batch_indices = np.random.choice(len(self.replay_buffer), batch_size, replace=False)
        batch = [self.replay_buffer[i] for i in batch_indices]

        states, actions, rewards, next_states, dones = zip(*batch)

        states = torch.FloatTensor(states)
        actions = torch.LongTensor(actions)
        rewards = torch.FloatTensor(rewards)
        next_states = torch.FloatTensor(next_states)
        dones = torch.BoolTensor(dones)

        # Compute Q values
        current_q_values = self.learning_network(states).gather(1, actions.unsqueeze(1))

        with torch.no_grad():
            next_q_values = self.learning_network(next_states).max(1)[0]
            target_q_values = rewards + (self.gamma * next_q_values * ~dones)

        # Compute loss and update
        loss = nn.MSELoss()(current_q_values.squeeze(), target_q_values)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        # Update epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def get_state_representation(self, sensor_data, task_context):
        """Convert sensor data to state vector for learning"""
        state = np.zeros(self.state_dim)

        # Joint positions (first 12 values)
        if sensor_data.get('joint_states'):
            joint_pos = list(sensor_data['joint_states']['position'].values())[:12]
            state[:12] = joint_pos

        # IMU data (next 6 values)
        if sensor_data.get('imu_data'):
            imu = sensor_data['imu_data']
            state[12:15] = imu['orientation'][:3]
            state[15:18] = imu['angular_velocity']
            state[18:21] = imu['linear_acceleration']

        # Pose data (next 6 values)
        if sensor_data.get('pose'):
            pose = sensor_data['pose']
            state[21:24] = pose['position']
            state[24:28] = pose['orientation']

        # Task context (next 10 values)
        if task_context:
            # Encode task information
            task_features = self.encode_task_context(task_context)
            state[28:38] = task_features[:10]

        # Environmental context (next 12 values)
        if sensor_data.get('environment'):
            env_features = self.encode_environment_context(sensor_data['environment'])
            state[38:50] = env_features[:12]

        return state

    def encode_task_context(self, task_context):
        """Encode task context into feature vector"""
        # This would encode information about current task, goals, etc.
        features = np.zeros(20)

        # Example encoding (in practice, this would be more sophisticated)
        if task_context.get('task_type') == 'navigation':
            features[0] = 1.0
        elif task_context.get('task_type') == 'manipulation':
            features[1] = 1.0
        elif task_context.get('task_type') == 'interaction':
            features[2] = 1.0

        # Add other task-specific features
        features[3] = task_context.get('priority', 0.5)
        features[4] = task_context.get('complexity', 0.5)

        return features

    def encode_environment_context(self, environment_data):
        """Encode environment context into feature vector"""
        features = np.zeros(20)

        # Example encoding
        features[0] = environment_data.get('obstacle_count', 0) / 10.0  # Normalize
        features[1] = environment_data.get('human_proximity', 0.0)
        features[2] = environment_data.get('lighting_level', 0.5)
        features[3] = environment_data.get('noise_level', 0.1)

        return features

class IntegratedHumanoidSystem:
    """Integrated system combining all humanoid components"""
    def __init__(self):
        # Initialize subsystems
        self.safety_system = HumanoidSafetySystem()
        self.learning_system = HumanoidLearningSystem()
        self.humanoid_core = AutonomousHumanoid()

        # System state
        self.system_state = {
            'current_task': None,
            'task_progress': 0.0,
            'performance_metrics': {},
            'learning_enabled': True
        }

        # Data buffers
        self.sensor_buffer = deque(maxlen=10)
        self.action_buffer = deque(maxlen=10)
        self.reward_buffer = deque(maxlen=100)

    def update_system(self, sensor_data, task_context):
        """Update the integrated system"""
        # Monitor safety
        safety_violations = self.safety_system.monitor_system(
            sensor_data.get('joint_states'),
            sensor_data.get('imu_data'),
            sensor_data.get('power_data')
        )

        if self.safety_system.emergency_stop_active:
            print("Safety system activated emergency stop")
            return {'action': 'stop', 'reason': 'safety_violation'}

        # Get state representation for learning
        state = self.learning_system.get_state_representation(sensor_data, task_context)

        # Get action from learning system
        action_idx = self.learning_system.get_action(state, training=self.system_state['learning_enabled'])

        # Convert action index to meaningful action
        action = self.decode_action(action_idx, sensor_data, task_context)

        # Store experience for learning
        if self.system_state['learning_enabled']:
            # Calculate reward (simplified)
            reward = self.calculate_reward(action, sensor_data, task_context)
            self.reward_buffer.append(reward)

            # Store experience (would need previous state in real implementation)
            # self.learning_system.store_experience(prev_state, action_idx, reward, state, done)

        # Train learning system periodically
        if len(self.reward_buffer) % self.learning_system.update_freq == 0:
            self.learning_system.train()

        return {
            'action': action,
            'safety_status': self.safety_system.get_safety_status(),
            'learning_progress': {
                'epsilon': self.learning_system.epsilon,
                'buffer_size': len(self.learning_system.replay_buffer),
                'avg_reward': np.mean(self.reward_buffer) if self.reward_buffer else 0
            }
        }

    def decode_action(self, action_idx, sensor_data, task_context):
        """Decode action index into meaningful action"""
        # In a real system, this would map indices to specific motor commands
        # For demonstration, we'll create a simple mapping
        action_types = [
            'move_forward', 'move_backward', 'turn_left', 'turn_right',
            'raise_left_arm', 'raise_right_arm', 'lower_left_arm', 'lower_right_arm',
            'step_left', 'step_right', 'step_forward', 'step_backward'
        ]

        if 0 <= action_idx < len(action_types):
            return action_types[action_idx]
        else:
            return 'idle'

    def calculate_reward(self, action, sensor_data, task_context):
        """Calculate reward for learning"""
        reward = 0.0

        # Task progress reward
        if task_context.get('target_location') and sensor_data.get('pose'):
            target = task_context['target_location']
            current_pos = sensor_data['pose']['position']
            distance = np.linalg.norm(
                np.array(target) - np.array(current_pos)
            )
            reward += (10.0 - min(distance, 10.0)) * 0.1  # Closer is better

        # Safety reward (penalize unsafe actions)
        if self.safety_system.safety_violations:
            reward -= 5.0

        # Efficiency reward (penalize unnecessary actions)
        reward -= 0.1  # Small penalty for each step to encourage efficiency

        # Success reward (if task completed)
        if self.is_task_completed(task_context, sensor_data):
            reward += 10.0

        return reward

    def is_task_completed(self, task_context, sensor_data):
        """Check if current task is completed"""
        # Simplified task completion check
        if task_context.get('task_type') == 'navigation':
            target = task_context.get('target_location')
            if target and sensor_data.get('pose'):
                current_pos = sensor_data['pose']['position']
                distance = np.linalg.norm(
                    np.array(target) - np.array(current_pos)
                )
                return distance < 0.5  # Within 0.5m of target

        return False

    def get_system_performance(self):
        """Get overall system performance metrics"""
        return {
            'safety_metrics': self.safety_system.get_safety_status(),
            'learning_metrics': {
                'epsilon': self.learning_system.epsilon,
                'replay_buffer_size': len(self.learning_system.replay_buffer),
                'average_reward': np.mean(self.reward_buffer) if self.reward_buffer else 0,
                'total_episodes': len(self.reward_buffer)
            },
            'system_state': self.system_state
        }

def system_integration_demo():
    """Demonstrate the integrated humanoid system"""
    print("Starting Integrated Autonomous Humanoid System Demo...")

    # Initialize the integrated system
    integrated_system = IntegratedHumanoidSystem()

    # Simulate sensor data (in practice, this would come from actual sensors)
    for step in range(100):
        # Simulate sensor data
        sensor_data = {
            'joint_states': {
                'position': {f'joint_{i}': np.random.uniform(-1, 1) for i in range(12)},
                'velocity': {f'joint_{i}': np.random.uniform(-0.5, 0.5) for i in range(12)},
                'effort': {f'joint_{i}': np.random.uniform(-50, 50) for i in range(12)}
            },
            'imu_data': {
                'orientation': [0, 0, 0, 1],
                'angular_velocity': [0, 0, 0],
                'linear_acceleration': [0, 0, 9.8]  # Gravity
            },
            'pose': {
                'position': [np.random.uniform(-5, 5), np.random.uniform(-5, 5), 0],
                'orientation': [0, 0, 0, 1]
            },
            'power_data': {
                'temperature': 30 + np.random.uniform(-5, 5),
                'power_draw': 100 + np.random.uniform(0, 100)
            },
            'environment': {
                'obstacle_count': np.random.randint(0, 5),
                'human_proximity': np.random.uniform(0, 3),
                'lighting_level': np.random.uniform(0, 1),
                'noise_level': np.random.uniform(0, 0.5)
            }
        }

        # Simulate task context
        task_context = {
            'task_type': 'navigation' if step % 2 == 0 else 'idle',
            'target_location': [2.0, 3.0, 0.0],
            'priority': 0.8,
            'complexity': 0.5
        }

        # Update the integrated system
        result = integrated_system.update_system(sensor_data, task_context)

        print(f"Step {step + 1}: Action = {result['action']}")
        print(f"  Safety: {result['safety_status']['emergency_stop']}")
        print(f"  Learning: ε={result['learning_progress']['epsilon']:.3f}, "
              f"Reward={result['learning_progress']['avg_reward']:.2f}")

        # Periodically print system performance
        if step % 20 == 0:
            perf = integrated_system.get_system_performance()
            print(f"System Performance at step {step}:")
            print(f"  Safety violations: {perf['safety_metrics']['violations_count']}")
            print(f"  Avg reward: {perf['learning_metrics']['average_reward']:.2f}")
            print(f"  Epsilon: {perf['learning_metrics']['epsilon']:.3f}")

        # Simulate time delay
        time.sleep(0.1)

    print("\nDemo completed!")
    print("Final system performance:")
    final_perf = integrated_system.get_system_performance()
    print(f"  Total safety violations: {final_perf['safety_metrics']['violations_count']}")
    print(f"  Final average reward: {final_perf['learning_metrics']['average_reward']:.2f}")
    print(f"  Final exploration rate: {final_perf['learning_metrics']['epsilon']:.3f}")

if __name__ == "__main__":
    system_integration_demo()
```

## System Integration Perspective

### Best Practices

- **Safety-First Architecture**: Design safety systems as the highest priority
- **Modular Design**: Keep subsystems decoupled for maintainability
- **Continuous Monitoring**: Monitor all system aspects in real-time
- **Gradual Deployment**: Deploy capabilities incrementally with validation
- **Human-Centered Design**: Prioritize human safety and comfort

### Integration Strategies

- **Simulation-Reality Transfer**: Extensive simulation before real-world deployment
- **Multi-Sensor Fusion**: Combine multiple sensor modalities for robustness
- **Learning from Experience**: Continuously improve through interaction
- **Collaborative Control**: Human oversight with autonomous capabilities
- **Scalable Architecture**: Design for future enhancements and capabilities

## Diagram Placeholders

![Diagram: Autonomous humanoid system architecture with all integrated components](./img/ch20-humanoid-architecture.png)

![Diagram: Integration flow from perception to action with safety monitoring](./img/ch20-integration-flow.png)

## Summary

- The autonomous humanoid integrates all textbook concepts into a unified system
- Multimodal perception and action enable complex real-world tasks
- Safety systems are paramount for human-robot coexistence
- Continuous learning improves system capabilities over time
- Gradual autonomy ensures safe and reliable operation

## Exercises

1. **Implementation**: Design and implement a simplified version of the autonomous humanoid focusing on one specific capability (navigation, manipulation, or interaction).

2. **Design**: Create a safety system architecture for the autonomous humanoid that can handle multiple simultaneous safety concerns.

3. **Analysis**: Analyze the computational requirements for real-time operation of all humanoid subsystems. How would you optimize for efficiency?

4. **Application**: Design a learning curriculum for training the autonomous humanoid to perform household tasks. What would be the progression of skills?

5. **Problem-solving**: Design a fallback system for when the autonomous humanoid encounters an unexpected situation it cannot handle. How would it request help or switch to safe mode?