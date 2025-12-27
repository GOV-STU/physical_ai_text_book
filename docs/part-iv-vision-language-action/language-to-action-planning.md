# 18. Language to Action Planning

## Introduction

The conversion of natural language commands into executable robotic actions represents a critical challenge in Vision-Language-Action systems. Language-to-action planning involves understanding high-level linguistic instructions and decomposing them into low-level motor commands that achieve the intended goal. This process requires sophisticated natural language understanding, task decomposition, and action planning capabilities that bridge the gap between human communication and robotic execution.

## Learning Objectives

- Understand the architecture of language-to-action planning systems
- Implement natural language understanding for robotic commands
- Design task decomposition and planning algorithms
- Integrate language understanding with robotic action execution
- Evaluate the effectiveness of language-to-action systems

## Conceptual Foundations

### Language Understanding in Robotics

Language-to-action planning requires:

- **Semantic Parsing**: Converting natural language to structured representations
- **Command Recognition**: Identifying actionable commands from text
- **Entity Extraction**: Identifying objects, locations, and parameters
- **Intent Classification**: Understanding the purpose and goal of commands
- **Context Awareness**: Considering environmental and situational context

### Action Planning Hierarchy

The planning process involves multiple levels:

- **High-level Planning**: Task decomposition and goal identification
- **Mid-level Planning**: Motion planning and manipulation planning
- **Low-level Control**: Direct motor command execution
- **Feedback Integration**: Incorporating sensor feedback for plan adjustment

### Symbolic vs. Neural Approaches

Two main approaches exist:

- **Symbolic Systems**: Rule-based parsing and planning with explicit representations
- **Neural Systems**: End-to-end learning of language-to-action mappings
- **Hybrid Systems**: Combining symbolic reasoning with neural learning

## Technical Explanation

### Natural Language Processing

Key NLP components for robotics:
- **Tokenization**: Breaking text into meaningful units
- **Part-of-Speech Tagging**: Identifying grammatical roles
- **Named Entity Recognition**: Identifying objects and locations
- **Dependency Parsing**: Understanding grammatical relationships
- **Semantic Role Labeling**: Identifying action-argument structures

### Planning Algorithms

Common planning approaches:
- **Hierarchical Task Networks (HTN)**: Decomposing tasks into subtasks
- **PDDL (Planning Domain Definition Language)**: Formal planning language
- **Behavior Trees**: Hierarchical execution of behaviors
- **Reinforcement Learning**: Learning optimal action sequences

### Integration Architecture

The integration involves:
- **Language Encoder**: Converting text to semantic representations
- **Task Planner**: Decomposing high-level goals into executable actions
- **Motion Planner**: Generating specific movement trajectories
- **Execution Monitor**: Tracking plan execution and handling failures

## Practical Examples

```
# Example: Language to Action Planning System
import spacy
import numpy as np
from typing import List, Dict, Any, Optional
import re

class LanguageToActionPlanner:
    def __init__(self):
        # Load spaCy model for NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Please install en_core_web_sm: python -m spacy download en_core_web_sm")
            self.nlp = None

        # Define action vocabulary and mappings
        self.action_keywords = {
            'navigation': ['go to', 'move to', 'navigate to', 'walk to', 'travel to'],
            'manipulation': ['pick up', 'grasp', 'take', 'lift', 'get', 'place', 'put', 'drop'],
            'orientation': ['turn', 'rotate', 'face', 'look at'],
            'interaction': ['touch', 'push', 'pull', 'press', 'activate'],
            'observation': ['see', 'find', 'locate', 'identify', 'look for']
        }

        # Object and location vocabulary
        self.objects = ['box', 'cup', 'book', 'ball', 'bottle', 'chair', 'table', 'door']
        self.locations = ['kitchen', 'living room', 'bedroom', 'office', 'dining room', 'bathroom']

        # Action templates for execution
        self.action_templates = {
            'move_to': {'type': 'navigation', 'params': ['target_location']},
            'pick_up': {'type': 'manipulation', 'params': ['object_name']},
            'place_at': {'type': 'manipulation', 'params': ['object_name', 'target_location']},
            'turn_to': {'type': 'orientation', 'params': ['target_direction']},
            'find_object': {'type': 'observation', 'params': ['object_name']}
        }

    def parse_command(self, command: str) -> Dict[str, Any]:
        """
        Parse a natural language command into structured representation
        """
        if not self.nlp:
            return {'error': 'NLP model not loaded'}

        doc = self.nlp(command.lower())

        # Extract action, objects, and locations
        action = self.extract_action(doc)
        objects = self.extract_objects(doc)
        locations = self.extract_locations(doc)
        quantities = self.extract_quantities(doc)

        return {
            'command': command,
            'action': action,
            'objects': objects,
            'locations': locations,
            'quantities': quantities,
            'entities': [(ent.text, ent.label_) for ent in doc.ents]
        }

    def extract_action(self, doc) -> Optional[str]:
        """
        Extract the main action from the command
        """
        # Look for action keywords in the command
        command_text = doc.text

        for action_type, keywords in self.action_keywords.items():
            for keyword in keywords:
                if keyword in command_text:
                    return keyword

        # Use dependency parsing for more complex cases
        for token in doc:
            if token.pos_ == 'VERB':
                return token.lemma_

        return None

    def extract_objects(self, doc) -> List[str]:
        """
        Extract objects mentioned in the command
        """
        objects = []

        # Check for known objects
        for token in doc:
            if token.text in self.objects:
                objects.append(token.text)

        # Look for objects identified by NER
        for ent in doc.ents:
            if ent.label_ in ['OBJECT', 'PRODUCT', 'FACILITY']:  # Custom labels
                objects.append(ent.text)

        # Use dependency parsing to find direct objects
        for token in doc:
            if token.dep_ == 'dobj':  # Direct object
                objects.append(token.text)

        return list(set(objects))  # Remove duplicates

    def extract_locations(self, doc) -> List[str]:
        """
        Extract locations mentioned in the command
        """
        locations = []

        # Check for known locations
        for token in doc:
            if token.text in self.locations:
                locations.append(token.text)

        # Look for locations identified by NER
        for ent in doc.ents:
            if ent.label_ in ['GPE', 'LOC', 'FAC']:  # Geographic, Location, Facility
                locations.append(ent.text)

        # Look for prepositional phrases indicating location
        for token in doc:
            if token.dep_ == 'prep' and token.text in ['to', 'at', 'in', 'on']:
                for child in token.children:
                    if child.pos_ in ['NOUN', 'PROPN']:
                        locations.append(child.text)

        return list(set(locations))

    def extract_quantities(self, doc) -> List[str]:
        """
        Extract quantities and numbers from the command
        """
        quantities = []

        for token in doc:
            if token.pos_ == 'NUM' or token.like_num:
                quantities.append(token.text)

        for ent in doc.ents:
            if ent.label_ == 'CARDINAL' or ent.label_ == 'MONEY':
                quantities.append(ent.text)

        return quantities

    def plan_actions(self, parsed_command: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate a sequence of actions based on the parsed command
        """
        actions = []

        action = parsed_command['action']
        objects = parsed_command['objects']
        locations = parsed_command['locations']

        if action in ['go to', 'move to', 'navigate to', 'walk to', 'travel to']:
            if locations:
                for location in locations:
                    actions.append({
                        'action_type': 'move_to',
                        'target_location': location,
                        'description': f'Move to {location}'
                    })

        elif action in ['pick up', 'grasp', 'take', 'lift', 'get']:
            if objects:
                for obj in objects:
                    # First move to where the object is (if location specified)
                    if locations:
                        actions.append({
                            'action_type': 'move_to',
                            'target_location': locations[0],
                            'description': f'Move to {locations[0]} to find {obj}'
                        })

                    # Then pick up the object
                    actions.append({
                        'action_type': 'pick_up',
                        'object_name': obj,
                        'description': f'Pick up {obj}'
                    })

        elif action in ['place', 'put', 'drop']:
            if objects and locations:
                for obj in objects:
                    for location in locations:
                        # First move to the location
                        actions.append({
                            'action_type': 'move_to',
                            'target_location': location,
                            'description': f'Move to {location}'
                        })

                        # Then place the object
                        actions.append({
                            'action_type': 'place_at',
                            'object_name': obj,
                            'target_location': location,
                            'description': f'Place {obj} at {location}'
                        })

        elif action in ['turn', 'rotate', 'face']:
            # Handle orientation commands
            if locations or any(obj in ['left', 'right', 'front', 'back'] for obj in objects):
                direction = locations[0] if locations else objects[0] if objects else 'front'
                actions.append({
                    'action_type': 'turn_to',
                    'target_direction': direction,
                    'description': f'Turn to face {direction}'
                })

        elif action in ['see', 'find', 'locate', 'look for']:
            if objects:
                for obj in objects:
                    actions.append({
                        'action_type': 'find_object',
                        'object_name': obj,
                        'description': f'Find {obj}'
                    })

        return actions

    def execute_plan(self, actions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Simulate execution of the action plan
        """
        results = []
        success = True

        for i, action in enumerate(actions):
            try:
                # Simulate action execution
                result = self.simulate_action_execution(action)
                results.append({
                    'step': i + 1,
                    'action': action,
                    'result': result,
                    'status': 'success'
                })
            except Exception as e:
                results.append({
                    'step': i + 1,
                    'action': action,
                    'result': str(e),
                    'status': 'error'
                })
                success = False
                break  # Stop on error

        return {
            'success': success,
            'results': results,
            'total_steps': len(actions)
        }

    def simulate_action_execution(self, action: Dict[str, Any]) -> str:
        """
        Simulate execution of a single action (in practice, this would control the robot)
        """
        action_type = action['action_type']

        if action_type == 'move_to':
            location = action.get('target_location', 'unknown')
            return f'Moved to {location}'
        elif action_type == 'pick_up':
            obj = action.get('object_name', 'unknown')
            return f'Picked up {obj}'
        elif action_type == 'place_at':
            obj = action.get('object_name', 'unknown')
            location = action.get('target_location', 'unknown')
            return f'Placed {obj} at {location}'
        elif action_type == 'turn_to':
            direction = action.get('target_direction', 'unknown')
            return f'Turned to face {direction}'
        elif action_type == 'find_object':
            obj = action.get('object_name', 'unknown')
            return f'Located {obj}'
        else:
            return f'Executed unknown action: {action_type}'

def example_usage():
    """
    Example usage of the LanguageToActionPlanner
    """
    planner = LanguageToActionPlanner()

    # Test commands
    commands = [
        "Go to the kitchen",
        "Pick up the red cup",
        "Place the book on the table",
        "Turn to face the door",
        "Find the blue ball in the living room"
    ]

    for command in commands:
        print(f"\nProcessing command: '{command}'")

        # Parse the command
        parsed = planner.parse_command(command)
        print(f"Parsed result: {parsed}")

        # Plan actions
        actions = planner.plan_actions(parsed)
        print(f"Planned actions: {actions}")

        # Execute plan
        results = planner.execute_plan(actions)
        print(f"Execution results: {results}")

if __name__ == "__main__":
    example_usage()
```

### Advanced Language-to-Action with Neural Models

```
# Example: Neural language-to-action planning using transformers
import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModel
import numpy as np

class NeuralLanguageToAction(nn.Module):
    def __init__(self, vocab_size=50000, action_dim=10, hidden_dim=256):
        super(NeuralLanguageToAction, self).__init__()

        # Language encoder (using a pre-trained model)
        self.tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased')
        self.lang_encoder = AutoModel.from_pretrained('bert-base-uncased')

        # Action decoder
        self.action_decoder = nn.Sequential(
            nn.Linear(self.lang_encoder.config.hidden_size, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, action_dim)
        )

        # Task classifier (to determine action type)
        self.task_classifier = nn.Linear(self.lang_encoder.config.hidden_size, 5)  # 5 different task types

        # Robot state encoder (for context-aware planning)
        self.robot_state_encoder = nn.Sequential(
            nn.Linear(20, hidden_dim),  # 20-dim robot state
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim)
        )

        # Fusion layer to combine language and state
        self.fusion_layer = nn.MultiheadAttention(
            embed_dim=hidden_dim,
            num_heads=8
        )

        # Action sequence generator
        self.action_sequence_generator = nn.GRU(
            input_size=action_dim,
            hidden_size=hidden_dim,
            num_layers=2,
            batch_first=True
        )

        self.action_output = nn.Linear(hidden_dim, action_dim)

    def forward(self, input_ids, attention_mask, robot_state=None):
        # Encode the language input
        lang_output = self.lang_encoder(input_ids=input_ids, attention_mask=attention_mask)
        lang_features = lang_output.last_hidden_state[:, 0, :]  # Use [CLS] token

        # Encode robot state if provided
        if robot_state is not None:
            state_features = self.robot_state_encoder(robot_state)

            # Fuse language and state features
            fused_features = lang_features + state_features
        else:
            fused_features = lang_features

        # Classify task type
        task_logits = self.task_classifier(fused_features)

        # Generate action
        action_features = self.action_decoder(fused_features)
        action_output = torch.tanh(action_features)  # Keep actions in [-1, 1]

        return {
            'action': action_output,
            'task_type': torch.softmax(task_logits, dim=-1)
        }

    def plan_action_sequence(self, command, max_steps=10):
        """
        Plan a sequence of actions for a given command
        """
        # Tokenize command
        inputs = self.tokenizer(command, return_tensors="pt", padding=True, truncation=True)

        # Generate initial action
        output = self.forward(inputs['input_ids'], inputs['attention_mask'])

        # For simplicity, we'll return a single action
        # In practice, this would involve more sophisticated sequence generation
        return output

class NeuralLanguagePlanner:
    def __init__(self):
        self.model = NeuralLanguageToAction()
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)

        # Command-action mappings
        self.command_mappings = {
            'navigation': ['go to', 'move to', 'navigate'],
            'manipulation': ['pick up', 'place', 'grasp'],
            'interaction': ['press', 'push', 'pull']
        }

    def process_command(self, command: str, robot_state: Optional[np.array] = None):
        """
        Process a command using the neural model
        """
        # Tokenize command
        inputs = self.model.tokenizer(
            command,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=128
        )

        # Convert robot state to tensor if provided
        state_tensor = None
        if robot_state is not None:
            state_tensor = torch.FloatTensor(robot_state).unsqueeze(0).to(self.device)

        # Move inputs to device
        input_ids = inputs['input_ids'].to(self.device)
        attention_mask = inputs['attention_mask'].to(self.device)

        # Forward pass
        with torch.no_grad():
            output = self.model(input_ids, attention_mask, state_tensor)

        # Convert to numpy for further processing
        action = output['action'].cpu().numpy()[0]
        task_probs = output['task_type'].cpu().numpy()[0]

        return {
            'command': command,
            'predicted_action': action,
            'task_probabilities': task_probs,
            'predicted_task': np.argmax(task_probs)
        }

# Example usage
def neural_planner_example():
    """
    Example usage of neural language-to-action planner
    """
    planner = NeuralLanguagePlanner()

    commands = [
        "Move to the kitchen",
        "Pick up the cup",
        "Go to the table and place the book"
    ]

    for command in commands:
        result = planner.process_command(command)
        print(f"Command: {command}")
        print(f"Predicted action: {result['predicted_action'][:5]}...")  # First 5 dims
        print(f"Task probabilities: {result['task_probabilities']}")
        print(f"Predicted task type: {result['predicted_task']}")
        print("-" * 50)

if __name__ == "__main__":
    neural_planner_example()
```

## System Integration Perspective

### Best Practices

- **Modular Design**: Keep language understanding, planning, and execution separate
- **Error Handling**: Implement robust error handling and recovery
- **Context Awareness**: Consider environmental and situational context
- **Incremental Execution**: Execute plans incrementally with feedback
- **Verification**: Verify action completion before proceeding

### Integration Strategies

- **ROS Integration**: Use ROS messages for command and action communication
- **Behavior Trees**: Implement complex behaviors using behavior trees
- **Fallback Mechanisms**: Provide alternative execution paths when plans fail
- **Learning from Execution**: Update models based on execution success/failure
- **Human Supervision**: Allow human intervention and correction

## Diagram Placeholders

![Diagram: Language to action planning architecture](./img/ch18-language-to-action-architecture.png)

![Diagram: Task decomposition and planning pipeline](./img/ch18-task-decomposition-pipeline.png)

## Summary

- Language-to-action planning bridges natural language and robotic execution
- Requires NLP, planning algorithms, and execution monitoring
- Both symbolic and neural approaches have advantages
- Context awareness and error handling are critical for success

## Exercises

1. **Implementation**: Implement a simple language-to-action planner that can handle basic navigation and manipulation commands.

2. **Design**: Design a system that can handle complex multi-step commands like "Go to the kitchen, pick up the red cup, and bring it to the living room."

3. **Analysis**: Compare symbolic vs. neural approaches for language-to-action planning. What are the trade-offs in terms of accuracy, interpretability, and adaptability?

4. **Application**: Create a language-to-action system that can adapt to new commands and objects through learning from demonstration.

5. **Problem-solving**: Design a system that can handle ambiguous language commands (e.g., "pick up the cup" when there are multiple cups). How would the robot ask for clarification?