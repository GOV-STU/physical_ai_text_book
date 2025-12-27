# Quickstart: AI-Native Textbook Platform - Phase 1

## Prerequisites

- Node.js (version 18 or higher)
- Git
- GitHub account for deployment

## Setup Instructions

1. **Clone or create the repository**:
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
   ```

2. **Install Docusaurus dependencies**:
   ```bash
   npm install
   ```

3. **Initialize Docusaurus project** (if starting from scratch):
   ```bash
   npx create-docusaurus@latest my-website classic
   cd my-website
   ```

4. **Create the textbook content structure**:
   ```bash
   mkdir -p docs/part-i-foundations
   mkdir -p docs/part-ii-ros
   mkdir -p docs/part-iii-digital-twins
   mkdir -p docs/part-iv-vision-language-action
   mkdir -p docs/exercises
   mkdir -p docs/code-examples/python
   mkdir -p docs/code-examples/ros
   ```

5. **Start the development server**:
   ```bash
   npm start
   ```

## Content Creation Workflow

1. **Create a new chapter**:
   ```bash
   # Example for creating a new chapter in Part I
   touch docs/part-i-foundations/new-chapter.md
   ```

2. **Add content to the chapter file** using Markdown format:
   ```markdown
   ---
   title: Chapter Title
   sidebar_label: Chapter Number
   ---

   # Chapter Title

   Content goes here...

   ## Code Examples

   import CodeBlock from '@theme/CodeBlock';
   import { codeSnippets } from '../code-examples/python/example.py';

   <CodeBlock language="python">{codeSnippets.example}</CodeBlock>

   ## Exercises

   1. Exercise description here
   2. More exercises...
   ```

3. **Add code examples** to the appropriate language directory

4. **Update the sidebar configuration** in `sidebars.js` to include new chapters

## Deployment to GitHub Pages

1. **Configure GitHub Pages** in your repository settings

2. **Update `docusaurus.config.js`** with your deployment settings:
   ```javascript
   {
     url: 'https://<your-username>.github.io',
     baseUrl: '/<your-repo-name>/',
     organizationName: '<your-username>',
     projectName: '<your-repo-name>',
     deploymentBranch: 'gh-pages',
   }
   ```

3. **Build and deploy**:
   ```bash
   GIT_USER=<Your GitHub username> USE_SSH=true npm run deploy
   ```

## Review Process

1. **AI generates initial draft** of chapter content
2. **Human expert reviews** for technical accuracy
3. **Update content** based on feedback
4. **Repeat** until content meets quality standards