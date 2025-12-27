# 19. Autonomous Decision Making

## Introduction

Autonomous decision making represents the pinnacle of artificial intelligence in robotics, where systems must evaluate complex situations, consider multiple alternatives, and select optimal actions without human intervention. In the context of Vision-Language-Action systems, autonomous decision making integrates perception, language understanding, and action execution to enable robots to operate independently in dynamic, unstructured environments. This chapter explores the theoretical foundations, practical implementations, and challenges of autonomous decision-making systems.

## Learning Objectives

- Understand the theoretical foundations of autonomous decision making
- Implement decision-making algorithms for robotics applications
- Integrate perception and language understanding into decision processes
- Evaluate the performance and safety of autonomous systems
- Address challenges in real-world autonomous deployment

## Conceptual Foundations

### Decision Making Frameworks

Autonomous decision making employs several theoretical frameworks:

- **Reinforcement Learning**: Learning optimal policies through environmental interaction
- **Markov Decision Processes (MDP)**: Modeling sequential decision problems
- **Partially Observable MDPs (POMDP)**: Handling uncertainty in state observations
- **Game Theory**: Multi-agent decision making and strategic interactions
- **Utility Theory**: Decision making based on value functions and preferences

### Levels of Autonomy

Decision making autonomy exists on a spectrum:

- **Level 0**: No automation - human performs all functions
- **Level 1**: Assisted automation - system provides information
- **Level 2**: Partial automation - system performs some functions
- **Level 3**: Conditional automation - system performs most functions but requires human oversight
- **Level 4**: High automation - system performs all functions in specific conditions
- **Level 5**: Full automation - system performs all functions in all conditions

### Cognitive Architecture

Autonomous systems typically include:

- **Perception Module**: Processing sensory inputs to understand the environment
- **World Model**: Maintaining internal representation of the environment
- **Goal Manager**: Managing objectives and priorities
- **Planner**: Generating action sequences to achieve goals
- **Executor**: Carrying out selected actions
- **Monitor**: Tracking execution and detecting failures

## Technical Explanation

### Decision Making Algorithms

Common algorithms include:
- **Value Iteration**: Computing optimal value functions
- **Policy Iteration**: Improving policies iteratively
- **Monte Carlo Methods**: Learning from sample episodes
- **Temporal Difference Learning**: Combining dynamic programming and Monte Carlo
- **Deep Reinforcement Learning**: Combining neural networks with RL
- **Monte Carlo Tree Search**: Planning with tree search algorithms

### Uncertainty Handling

Dealing with uncertainty involves:
- **Bayesian Inference**: Updating beliefs based on evidence
- **Particle Filtering**: Representing probability distributions
- **Robust Control**: Handling model uncertainties
- **Risk Assessment**: Evaluating potential negative outcomes
- **Exploration vs. Exploitation**: Balancing learning and performance

### Multi-Objective Decision Making

When multiple objectives exist:
- **Pareto Optimality**: Identifying non-dominated solutions
- **Weighted Sum**: Combining objectives with weights
- **Lexicographic Ordering**: Prioritizing objectives hierarchically
- **Constraint Satisfaction**: Meeting multiple constraints simultaneously

## Practical Examples

```
# Example: Autonomous Decision Making System
import numpy as np
import random
from typing import List, Dict, Any, Optional
import json

class AutonomousDecisionMaker:
    def __init__(self):
        # Internal state
        self.world_model = {}
        self.goals = []
        self.beliefs = {}
        self.preferences = {}
        self.safety_constraints = []

        # Decision making components
        self.perception_buffer = []
        self.action_history = []
        self.utility_functions = {}

        # Initialize with default values
        self.initialize_system()

    def initialize_system(self):
        """Initialize the autonomous system with default parameters"""
        self.world_model = {
            'robot_pose': {'x': 0.0, 'y': 0.0, 'theta': 0.0},
            'objects': [],
            'obstacles': [],
            'map': None,
            'time': 0.0
        }

        self.beliefs = {
            'navigation_safe': True,
            'manipulation_safe': True,
            'environment_stable': True
        }

        self.preferences = {
            'efficiency': 0.7,
            'safety': 0.9,
            'energy': 0.5
        }

        self.safety_constraints = [
            'avoid_collisions',
            'stay_in_bounds',
            'respect_human_space'
        ]

        print("Autonomous Decision Maker initialized")

    def update_perception(self, sensor_data: Dict[str, Any]):
        """Update internal world model based on sensor data"""
        # Process sensor data and update world model
        if 'pose' in sensor_data:
            self.world_model['robot_pose'] = sensor_data['pose']

        if 'objects' in sensor_data:
            self.world_model['objects'] = sensor_data['objects']

        if 'obstacles' in sensor_data:
            self.world_model['obstacles'] = sensor_data['obstacles']

        if 'map' in sensor_data:
            self.world_model['map'] = sensor_data['map']

        # Update time
        self.world_model['time'] += 0.1  # Increment by 100ms

        # Update beliefs based on new information
        self.update_beliefs(sensor_data)

    def update_beliefs(self, sensor_data: Dict[str, Any]):
        """Update belief state based on sensor data"""
        # Update navigation safety belief
        if 'obstacles' in sensor_data:
            min_distance = min([obs['distance'] for obs in sensor_data['obstacles']], default=float('inf'))
            self.beliefs['navigation_safe'] = min_distance > 0.5  # Safe if > 0.5m from obstacles

        # Update environment stability belief
        if 'objects' in sensor_data:
            moving_objects = [obj for obj in sensor_data['objects'] if obj.get('moving', False)]
            self.beliefs['environment_stable'] = len(moving_objects) == 0

    def set_goals(self, goals: List[Dict[str, Any]]):
        """Set goals for the autonomous system"""
        self.goals = goals

    def evaluate_actions(self, available_actions: List[Dict[str, Any]]) -> List[Dict[str, float]]:
        """Evaluate available actions using utility functions"""
        evaluations = []

        for action in available_actions:
            # Calculate utility for each action
            utility = self.calculate_action_utility(action)

            evaluation = {
                'action': action,
                'utility': utility,
                'safety_score': self.check_safety_constraints(action),
                'efficiency_score': self.calculate_efficiency(action)
            }

            evaluations.append(evaluation)

        return evaluations

    def calculate_action_utility(self, action: Dict[str, Any]) -> float:
        """Calculate utility of an action considering multiple factors"""
        # Base utility from action type
        base_utility = self.get_base_utility(action)

        # Safety factor
        safety_factor = self.check_safety_constraints(action)

        # Efficiency factor
        efficiency_factor = self.calculate_efficiency(action)

        # Goal alignment factor
        goal_alignment = self.calculate_goal_alignment(action)

        # Combine factors with preferences
        total_utility = (
            base_utility * 0.3 +
            safety_factor * self.preferences['safety'] * 0.4 +
            efficiency_factor * self.preferences['efficiency'] * 0.2 +
            goal_alignment * 0.1
        )

        return total_utility

    def get_base_utility(self, action: Dict[str, Any]) -> float:
        """Get base utility based on action type"""
        action_type = action.get('type', 'unknown')

        utilities = {
            'navigate': 0.5,
            'manipulate': 0.7,
            'observe': 0.3,
            'communicate': 0.4,
            'wait': 0.1,
            'return': 0.6
        }

        return utilities.get(action_type, 0.2)

    def check_safety_constraints(self, action: Dict[str, Any]) -> float:
        """Check if action violates safety constraints"""
        # This is a simplified safety check
        # In practice, this would involve complex collision checking and risk assessment
        safety_score = 1.0  # Default to safe

        action_type = action.get('type', '')

        # Check for navigation safety
        if action_type == 'navigate':
            target = action.get('target', {})
            if 'x' in target and 'y' in target:
                # Check if target is in safe area (simplified)
                if abs(target['x']) > 10 or abs(target['y']) > 10:
                    safety_score *= 0.1  # Very unsafe
                elif abs(target['x']) > 5 or abs(target['y']) > 5:
                    safety_score *= 0.5  # Somewhat unsafe

        # Check for manipulation safety
        elif action_type == 'manipulate':
            # Check if manipulation is safe based on object properties
            obj = action.get('object', {})
            if obj.get('fragile', False):
                safety_score *= 0.7  # Less safe for fragile objects

        return safety_score

    def calculate_efficiency(self, action: Dict[str, Any]) -> float:
        """Calculate efficiency of an action"""
        # Efficiency based on energy consumption, time, and success probability
        action_type = action.get('type', '')

        # Simplified efficiency calculation
        if action_type == 'navigate':
            distance = action.get('distance', 1.0)
            return max(0.0, 1.0 - (distance / 10.0))  # Less efficient for longer distances
        elif action_type == 'manipulate':
            complexity = action.get('complexity', 1.0)
            return 1.0 / complexity  # Less efficient for more complex manipulations
        else:
            return 0.8  # Default efficiency

    def calculate_goal_alignment(self, action: Dict[str, Any]) -> float:
        """Calculate how well action aligns with current goals"""
        if not self.goals:
            return 0.5  # Neutral if no goals set

        alignment_score = 0.0

        for goal in self.goals:
            if self.action_aligns_with_goal(action, goal):
                alignment_score += 1.0 / len(self.goals)

        return min(1.0, alignment_score)

    def action_aligns_with_goal(self, action: Dict[str, Any], goal: Dict[str, Any]) -> bool:
        """Check if action aligns with a specific goal"""
        goal_type = goal.get('type', '')
        action_type = action.get('type', '')

        # Simple alignment rules
        if goal_type == 'navigation' and action_type == 'navigate':
            return True
        elif goal_type == 'manipulation' and action_type == 'manipulate':
            return True
        elif goal_type == 'observation' and action_type == 'observe':
            return True
        elif goal_type == 'communication' and action_type == 'communicate':
            return True

        return False

    def make_decision(self, available_actions: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Make a decision from available actions"""
        if not available_actions:
            return None

        # Evaluate all available actions
        evaluations = self.evaluate_actions(available_actions)

        # Filter out unsafe actions
        safe_evaluations = [eval for eval in evaluations if eval['safety_score'] > 0.5]

        if not safe_evaluations:
            # If no safe actions, return a safe default
            return self.get_safe_default_action()

        # Select action with highest utility
        best_evaluation = max(safe_evaluations, key=lambda x: x['utility'])

        # Log decision
        self.action_history.append({
            'action': best_evaluation['action'],
            'utility': best_evaluation['utility'],
            'timestamp': self.world_model['time']
        })

        return best_evaluation['action']

    def get_safe_default_action(self) -> Optional[Dict[str, Any]]:
        """Return a safe default action when no other options are safe"""
        return {
            'type': 'wait',
            'duration': 1.0,
            'reason': 'no_safe_actions_available'
        }

    def update_preferences(self, new_preferences: Dict[str, float]):
        """Update system preferences"""
        self.preferences.update(new_preferences)

    def add_safety_constraint(self, constraint: str):
        """Add a new safety constraint"""
        if constraint not in self.safety_constraints:
            self.safety_constraints.append(constraint)

    def get_system_state(self) -> Dict[str, Any]:
        """Get current system state for monitoring"""
        return {
            'world_model': self.world_model,
            'goals': self.goals,
            'beliefs': self.beliefs,
            'preferences': self.preferences,
            'safety_constraints': self.safety_constraints,
            'action_history': self.action_history[-10:]  # Last 10 actions
        }

def example_autonomous_decision():
    """Example usage of the autonomous decision maker"""
    # Initialize the system
    decision_maker = AutonomousDecisionMaker()

    # Set some goals
    goals = [
        {
            'type': 'navigation',
            'target': {'x': 5.0, 'y': 3.0},
            'priority': 1
        },
        {
            'type': 'manipulation',
            'target': 'red_block',
            'priority': 2
        }
    ]
    decision_maker.set_goals(goals)

    # Simulate sensor data
    sensor_data = {
        'pose': {'x': 0.0, 'y': 0.0, 'theta': 0.0},
        'objects': [
            {'name': 'red_block', 'x': 4.8, 'y': 3.2, 'color': 'red', 'fragile': False},
            {'name': 'blue_box', 'x': 2.0, 'y': 1.0, 'color': 'blue', 'fragile': True}
        ],
        'obstacles': [
            {'x': 1.0, 'y': 1.0, 'distance': 1.4, 'type': 'wall'},
            {'x': 3.0, 'y': 2.0, 'distance': 3.6, 'type': 'furniture'}
        ]
    }

    # Update perception
    decision_maker.update_perception(sensor_data)

    # Available actions
    available_actions = [
        {
            'type': 'navigate',
            'target': {'x': 5.0, 'y': 3.0},
            'distance': 5.8,
            'complexity': 1.0
        },
        {
            'type': 'navigate',
            'target': {'x': 2.0, 'y': 1.0},
            'distance': 2.2,
            'complexity': 1.0
        },
        {
            'type': 'manipulate',
            'target_object': 'red_block',
            'action': 'pick_up',
            'complexity': 2.0
        },
        {
            'type': 'observe',
            'target': 'red_block',
            'complexity': 0.5
        },
        {
            'type': 'wait',
            'duration': 1.0,
            'complexity': 0.1
        }
    ]

    # Make a decision
    decision = decision_maker.make_decision(available_actions)

    print("Decision made:")
    print(json.dumps(decision, indent=2))

    # Get system state
    state = decision_maker.get_system_state()
    print("\nSystem state:")
    print(json.dumps(state, indent=2))

if __name__ == "__main__":
    example_autonomous_decision()
```

### Advanced Decision Making with Learning

```
# Example: Learning-based autonomous decision making
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from collections import deque
import random

class DecisionMakingNetwork(nn.Module):
    def __init__(self, state_dim, action_dim, hidden_dim=128):
        super(DecisionMakingNetwork, self).__init__()

        self.network = nn.Sequential(
            nn.Linear(state_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim)
        )

    def forward(self, state):
        return self.network(state)

class LearningDecisionMaker:
    def __init__(self, state_dim, action_dim, learning_rate=1e-3):
        self.state_dim = state_dim
        self.action_dim = action_dim

        # Neural networks
        self.q_network = DecisionMakingNetwork(state_dim, action_dim)
        self.target_network = DecisionMakingNetwork(state_dim, action_dim)

        # Optimizer
        self.optimizer = optim.Adam(self.q_network.parameters(), lr=learning_rate)

        # Replay buffer
        self.replay_buffer = deque(maxlen=10000)

        # Training parameters
        self.epsilon = 1.0  # Exploration rate
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.01
        self.gamma = 0.95  # Discount factor
        self.update_target_freq = 100
        self.step_count = 0

        # Copy weights to target network
        self.update_target_network()

    def update_target_network(self):
        """Update target network with current network weights"""
        self.target_network.load_state_dict(self.q_network.state_dict())

    def select_action(self, state, training=True):
        """Select action using epsilon-greedy policy"""
        if training and random.random() < self.epsilon:
            # Random action for exploration
            return random.randint(0, self.action_dim - 1)

        # Greedy action based on Q-network
        state_tensor = torch.FloatTensor(state).unsqueeze(0)
        q_values = self.q_network(state_tensor)
        return q_values.argmax().item()

    def store_experience(self, state, action, reward, next_state, done):
        """Store experience in replay buffer"""
        self.replay_buffer.append((state, action, reward, next_state, done))

    def train(self, batch_size=32):
        """Train the Q-network using experiences from replay buffer"""
        if len(self.replay_buffer) < batch_size:
            return

        # Sample random batch
        batch = random.sample(self.replay_buffer, batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        # Convert to tensors
        states = torch.FloatTensor(states)
        actions = torch.LongTensor(actions)
        rewards = torch.FloatTensor(rewards)
        next_states = torch.FloatTensor(next_states)
        dones = torch.BoolTensor(dones)

        # Compute current Q values
        current_q_values = self.q_network(states).gather(1, actions.unsqueeze(1))

        # Compute next Q values using target network
        next_q_values = self.target_network(next_states).max(1)[0].detach()
        target_q_values = rewards + (self.gamma * next_q_values * ~dones)

        # Compute loss
        loss = nn.MSELoss()(current_q_values.squeeze(), target_q_values)

        # Optimize
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        # Update epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

        # Update target network periodically
        self.step_count += 1
        if self.step_count % self.update_target_freq == 0:
            self.update_target_network()

    def get_action_probabilities(self, state):
        """Get action probabilities (for evaluation)"""
        state_tensor = torch.FloatTensor(state).unsqueeze(0)
        q_values = self.q_network(state_tensor)
        return torch.softmax(q_values, dim=1).squeeze().detach().numpy()

class AutonomousLearningSystem:
    def __init__(self):
        # State dimension: [robot_x, robot_y, robot_theta, goal_x, goal_y, obstacle_distances...]
        self.state_dim = 10
        # Action dimension: [move_forward, turn_left, turn_right, stop, pick_up, place_down]
        self.action_dim = 6

        self.learning_agent = LearningDecisionMaker(
            state_dim=self.state_dim,
            action_dim=self.action_dim
        )

        # Action names for reference
        self.action_names = [
            'move_forward', 'turn_left', 'turn_right',
            'stop', 'pick_up', 'place_down'
        ]

        # Environment state
        self.current_state = np.zeros(self.state_dim)
        self.total_reward = 0
        self.episode_count = 0

    def get_state_representation(self, sensor_data, goal):
        """Convert sensor data and goal to state vector"""
        state = np.zeros(self.state_dim)

        # Robot position and orientation (first 3 elements)
        if 'pose' in sensor_data:
            state[0] = sensor_data['pose'].get('x', 0.0)
            state[1] = sensor_data['pose'].get('y', 0.0)
            state[2] = sensor_data['pose'].get('theta', 0.0)

        # Goal position (next 2 elements)
        state[3] = goal.get('x', 0.0)
        state[4] = goal.get('y', 0.0)

        # Obstacle distances (next 5 elements)
        if 'obstacles' in sensor_data:
            obstacles = sensor_data['obstacles'][:5]  # Take first 5 obstacles
            for i, obstacle in enumerate(obstacles):
                state[5 + i] = min(obstacle.get('distance', 10.0), 10.0)

        return state

    def get_reward(self, action, sensor_data, goal, success):
        """Calculate reward based on action and outcome"""
        reward = 0.0

        # Distance to goal reward
        robot_pos = np.array([sensor_data['pose']['x'], sensor_data['pose']['y']])
        goal_pos = np.array([goal['x'], goal['y']])
        distance_to_goal = np.linalg.norm(robot_pos - goal_pos)

        # Higher reward for being closer to goal
        reward += (10.0 - min(distance_to_goal, 10.0)) * 0.1

        # Penalty for unsafe actions
        if action in [0, 1, 2]:  # Movement actions
            min_obstacle_dist = min([obs.get('distance', 10.0) for obs in sensor_data.get('obstacles', [])], default=10.0)
            if min_obstacle_dist < 0.5:  # Too close to obstacle
                reward -= 5.0

        # Bonus for successful navigation
        if success:
            reward += 10.0

        # Small penalty for each step to encourage efficiency
        reward -= 0.1

        return reward

    def execute_action(self, action_idx):
        """Execute action and return result (simulated)"""
        action_name = self.action_names[action_idx]

        # Simulate action execution (in practice, this would control the robot)
        success = random.random() > 0.1  # 90% success rate
        outcome = {
            'action': action_name,
            'success': success,
            'new_sensor_data': self.simulate_sensor_data()  # Simulated sensor data
        }

        return outcome

    def simulate_sensor_data(self):
        """Simulate sensor data for demonstration"""
        return {
            'pose': {
                'x': random.uniform(-5, 5),
                'y': random.uniform(-5, 5),
                'theta': random.uniform(-np.pi, np.pi)
            },
            'obstacles': [
                {'distance': random.uniform(0.5, 5.0)} for _ in range(3)
            ]
        }

    def run_episode(self, goal, max_steps=100):
        """Run a single episode of learning"""
        print(f"\nStarting episode {self.episode_count + 1}")

        # Reset episode
        self.current_state = np.zeros(self.state_dim)
        total_reward = 0

        for step in range(max_steps):
            # Select action using learning agent
            action_idx = self.learning_agent.select_action(self.current_state, training=True)
            action_name = self.action_names[action_idx]

            print(f"Step {step + 1}: Action = {action_name}")

            # Execute action
            outcome = self.execute_action(action_idx)

            # Calculate reward
            reward = self.get_reward(action_idx, outcome['new_sensor_data'], goal, outcome['success'])
            total_reward += reward

            # Get next state
            next_state = self.get_state_representation(outcome['new_sensor_data'], goal)

            # Store experience
            done = step == max_steps - 1  # Episode ends at max steps
            self.learning_agent.store_experience(
                self.current_state, action_idx, reward, next_state, done
            )

            # Train the agent
            self.learning_agent.train()

            # Update state
            self.current_state = next_state

            # Check for success condition (simplified)
            if self.is_goal_reached(outcome['new_sensor_data'], goal):
                print(f"Goal reached at step {step + 1}!")
                break

        self.total_reward += total_reward
        self.episode_count += 1

        print(f"Episode {self.episode_count} completed. Total reward: {total_reward:.2f}")
        print(f"Average reward: {self.total_reward / self.episode_count:.2f}")
        print(f"Epsilon: {self.learning_agent.epsilon:.3f}")

    def is_goal_reached(self, sensor_data, goal):
        """Check if goal is reached"""
        robot_pos = np.array([sensor_data['pose']['x'], sensor_data['pose']['y']])
        goal_pos = np.array([goal['x'], goal['y']])
        distance = np.linalg.norm(robot_pos - goal_pos)
        return distance < 0.5  # Goal reached if within 0.5m

def learning_example():
    """Example of learning-based autonomous decision making"""
    system = AutonomousLearningSystem()

    # Run multiple episodes to learn
    for episode in range(5):  # 5 episodes for demonstration
        goal = {'x': random.uniform(-3, 3), 'y': random.uniform(-3, 3)}
        system.run_episode(goal)

    # After training, show action probabilities for a state
    print("\nAction probabilities for a sample state:")
    sample_state = np.random.random(system.state_dim)
    probs = system.learning_agent.get_action_probabilities(sample_state)

    for i, prob in enumerate(probs):
        print(f"{system.action_names[i]}: {prob:.3f}")

if __name__ == "__main__":
    learning_example()
```

## System Integration Perspective

### Best Practices

- **Safety-First Design**: Ensure safety constraints are always satisfied
- **Modular Architecture**: Separate perception, decision-making, and execution
- **Monitoring and Logging**: Track decision-making process for debugging
- **Human Oversight**: Maintain ability for human intervention
- **Gradual Autonomy**: Increase autonomy level gradually with validation

### Integration Strategies

- **ROS Integration**: Use ROS for communication between modules
- **Simulation Testing**: Extensive testing in simulation before deployment
- **Fallback Systems**: Implement safe fallback behaviors
- **Continuous Learning**: Update models based on real-world experience
- **Multi-Agent Coordination**: Handle interactions with other agents

## Diagram Placeholders

![Diagram: Autonomous decision making architecture with perception, planning, and execution](./img/ch19-autonomous-decision-architecture.png)

![Diagram: Decision making process with state evaluation and action selection](./img/ch19-decision-process-flow.png)

## Summary

- Autonomous decision making integrates perception, reasoning, and action
- Multiple theoretical frameworks exist for different scenarios
- Learning-based approaches can adapt to new situations
- Safety and human oversight remain critical considerations

## Exercises

1. **Implementation**: Implement a simple autonomous decision maker that can navigate to goals while avoiding obstacles.

2. **Design**: Design a decision-making system that can handle multiple simultaneous goals with different priorities.

3. **Analysis**: Compare different decision-making frameworks (MDP, POMDP, Reinforcement Learning) for a specific robotic task. What are the trade-offs?

4. **Application**: Create a learning-based autonomous system that improves its decision-making through interaction with the environment.

5. **Problem-solving**: Design a safety system that can override autonomous decisions when safety is at risk. How would you balance autonomy with safety?