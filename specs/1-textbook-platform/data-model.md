# Data Model: AI-Native Textbook Platform - Phase 1

## Entities

### Textbook Chapter
- **Fields**:
  - id: string (unique identifier for the chapter)
  - title: string (chapter title)
  - part: string (which part the chapter belongs to)
  - number: integer (chapter number within the part)
  - content: string (Markdown content of the chapter)
  - codeExamples: array of CodeExample objects
  - exercises: array of Exercise objects
  - diagrams: array of Diagram objects
  - prerequisites: array of strings (IDs of prerequisite chapters)
  - nextChapter: string (ID of next chapter in sequence)

### Textbook Part
- **Fields**:
  - id: string (unique identifier for the part)
  - title: string (part title)
  - description: string (brief description of the part)
  - chapters: array of Chapter objects (ordered list of chapters in this part)

### Code Example
- **Fields**:
  - id: string (unique identifier)
  - language: string (programming language, e.g., "Python", "ROS")
  - code: string (the actual code content)
  - description: string (explanation of what the code does)
  - chapterId: string (ID of the chapter this example belongs to)

### Exercise
- **Fields**:
  - id: string (unique identifier)
  - title: string (exercise title)
  - description: string (detailed exercise description)
  - difficulty: string (e.g., "beginner", "intermediate", "advanced")
  - chapterId: string (ID of the chapter this exercise belongs to)
  - solution: string (optional solution or hints)

### Diagram
- **Fields**:
  - id: string (unique identifier)
  - title: string (diagram title)
  - description: string (description of what the diagram illustrates)
  - imageUrl: string (path to the diagram image file)
  - chapterId: string (ID of the chapter this diagram belongs to)

## Relationships

- Textbook Part 1-to-many Textbook Chapter
- Textbook Chapter 1-to-many Code Example
- Textbook Chapter 1-to-many Exercise
- Textbook Chapter 1-to-many Diagram

## Validation Rules

- Chapter number must be unique within each part
- Chapter content must be in valid Markdown format
- Code examples must have valid syntax for the specified language
- Part chapters must be ordered sequentially
- Chapter prerequisites must reference existing chapters