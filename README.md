# Physical AI & Humanoid Robotics – AI Systems in the Physical World

This repository contains the complete AI-native textbook on Physical AI and Humanoid Robotics. The textbook is structured as a comprehensive resource for students, engineers, and practitioners working in the field of Physical AI and robotics.

## Book Structure

The textbook is organized into four comprehensive parts:

### Part I – Foundations of Physical AI
1. What Is Physical AI?
2. Basics of Robotics Systems
3. AI Meets the Physical World
4. Software Stack for Humanoid Robots
5. Simulation Before Reality

### Part II – The Robotic Nervous System (ROS 2)
6. Introduction to ROS 2
7. Nodes, Topics, and Messages
8. Services, Actions, and Parameters
9. Writing ROS 2 Nodes with Python (rclpy)
10. URDF & Robot Description

### Part III – Digital Twins & Robot Brains
11. Gazebo: Physics & Simulation
12. Sensors in Simulation
13. Unity for Human-Robot Interaction
14. NVIDIA Isaac Sim
15. Isaac ROS & Navigation (Nav2)

### Part IV – Vision-Language-Action & Autonomy
16. What Is Vision-Language-Action (VLA)?
17. Voice to Text with Whisper
18. Language to Action Planning
19. Autonomous Decision Making
20. Capstone: The Autonomous Humanoid

## Getting Started

This textbook is designed to be used with Docusaurus for web-based access. To run the textbook locally:

1. Make sure you have Node.js installed
2. Navigate to the project directory
3. Install dependencies: `npm install`
4. Start the development server: `npm start`

## Target Audience

- O/A Level students
- Engineering students
- Medical & Science students
- Beginner to intermediate AI practitioners

## Learning Philosophy

This textbook follows a progressive learning approach from concepts → systems → autonomy, with a simulation-first, hardware-agnostic, safety-aware methodology.

## Technical Requirements

- Node.js (for Docusaurus)
- Python (for examples)
- ROS 2 (for ROS examples)
- Gazebo (for simulation examples)
- NVIDIA Isaac Sim (for advanced examples)

## Repository Structure

```
book2/
├── docs/                     # Textbook content
│   ├── part-i-foundations/   # Part I chapters
│   ├── part-ii-ros/          # Part II chapters
│   ├── part-iii-digital-twins/ # Part III chapters
│   ├── part-iv-vision-language-action/ # Part IV chapters
│   ├── exercises/            # Chapter exercises
│   └── code-examples/        # Code examples
│       ├── python/           # Python examples
│       └── ros/              # ROS examples
├── specs/                    # Specification files
├── history/                  # Prompt history records
├── docusaurus.config.js      # Docusaurus configuration
└── sidebars.js               # Navigation configuration
```

## Exercises

Each part includes exercises at different difficulty levels:
- Beginner: Fundamental concepts and basic implementations
- Intermediate: More complex applications and integrations
- Advanced: System-level design and optimization challenges

## Code Examples

The textbook includes practical code examples in Python and ROS to demonstrate key concepts. Examples are organized by topic and include:

- Robot control algorithms
- Navigation systems
- Sensor processing
- AI integration
- Simulation environments

## Contributing

This textbook is generated using AI-driven content creation with human oversight for technical accuracy. Contributions and feedback are welcome through the repository's issue tracker.

## License

This textbook is provided as an educational resource for learning about Physical AI and Humanoid Robotics.

<!-- npm run start  --># book-project
