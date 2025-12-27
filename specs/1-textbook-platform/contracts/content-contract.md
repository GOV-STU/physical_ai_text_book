# Content Contract: Textbook Chapter Structure

## Chapter Content Format

### Required Fields
- `title`: string - The title of the chapter
- `part`: string - Which part the chapter belongs to (I, II, III, or IV)
- `number`: integer - Chapter number within the part
- `prerequisites`: array of strings - IDs of prerequisite chapters
- `content`: string - Main content in Markdown format
- `codeExamples`: array of objects - Code examples in the chapter
- `exercises`: array of objects - Exercises at the end of the chapter

### Code Example Structure
- `language`: string - Programming language (e.g., "python", "ros")
- `code`: string - The actual code content
- `description`: string - Explanation of what the code does

### Exercise Structure
- `title`: string - Exercise title
- `description`: string - Detailed exercise description
- `difficulty`: string - "beginner", "intermediate", or "advanced"

## Content Validation Rules
- Chapter content must be valid Markdown
- Code examples must have valid syntax for the specified language
- All prerequisite chapter IDs must exist
- Chapter numbers within each part must be sequential starting from 1

## Example Chapter Object
```json
{
  "title": "Introduction to ROS 2",
  "part": "II",
  "number": 1,
  "prerequisites": ["what-is-physical-ai", "basics-of-robotics-systems"],
  "content": "# Introduction to ROS 2\n\nROS 2 (Robot Operating System 2) is ...",
  "codeExamples": [
    {
      "language": "python",
      "code": "import rclpy\nfrom rclpy.node import Node",
      "description": "Basic ROS 2 node import statements"
    }
  ],
  "exercises": [
    {
      "title": "Create a Simple Node",
      "description": "Write a basic ROS 2 node that prints a message to the console.",
      "difficulty": "beginner"
    }
  ]
}
```