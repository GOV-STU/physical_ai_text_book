# Quickstart: AI Agent with Retrieval-Augmented Capabilities

## Prerequisites
- Python 3.8 or higher
- OpenAI API key
- Qdrant API key and URL
- Cohere API key
- Access to a Qdrant collection with document embeddings

## Setup

### 1. Install Required Packages
```bash
pip install openai qdrant-client cohere python-dotenv
```

### 2. Set Up Environment Variables
Create a `.env` file in your project root with the following variables:

```env
OPENAI_API_KEY=your_openai_api_key
QDRANT_URL=your_qdrant_url
QDRANT_API_KEY=your_qdrant_api_key
COHERE_API_KEY=your_cohere_api_key
QDRANT_COLLECTION_NAME=document_embeddings
```

### 3. Verify Qdrant Collection
Ensure that your Qdrant collection contains document embeddings with proper metadata. The collection should have:
- Document content stored in the payload
- Source URLs and document titles
- Metadata fields for proper attribution

## Usage

### 1. Run the Agent
```bash
python agent.py
```

### 2. Interact with the Agent
The agent will be ready to accept queries about book content. You can ask questions like:
- "What is physical AI?"
- "Explain ROS2 concepts"
- "What are digital twins?"

### 3. Multi-turn Conversations
The agent maintains conversation context, so you can ask follow-up questions that reference previous interactions.

## Example Interaction

```
User: What is physical AI?
Agent: Physical AI refers to the integration of artificial intelligence with physical systems, particularly in robotics. According to the retrieved documents, physical AI combines perception, reasoning, and action in real-world environments. The concept emphasizes the importance of grounding AI in physical reality rather than purely digital contexts.

Sources:
- Document: "Physical AI Principles" (similarity: 0.89)
- Document: "Robotics and AI Integration" (similarity: 0.85)

User: How is it different from traditional robotics?
Agent: [Response based on retrieved content about differences between physical AI and traditional robotics]
```

## Configuration

### Retrieval Parameters
You can adjust retrieval behavior by modifying these parameters in the agent:
- `top_k`: Number of document chunks to retrieve (default: 5)
- `score_threshold`: Minimum similarity score for inclusion (default: 0.5)

### Agent Behavior
The agent is configured to:
- Only respond based on retrieved document content
- Provide source attribution for all claims
- Handle follow-up queries within the same conversation context
- Respond clearly when no relevant information is found

## Troubleshooting

### Common Issues

1. **"No results found" for all queries**
   - Verify that your Qdrant collection contains embeddings
   - Check that document content is properly indexed
   - Ensure similarity thresholds are not too high

2. **Slow response times**
   - Check your API connection speeds
   - Verify that your Qdrant instance is properly configured
   - Consider reducing the `top_k` parameter for faster retrieval

3. **API key errors**
   - Verify all environment variables are correctly set
   - Check that API keys have the required permissions
   - Ensure there are no extra spaces or characters in the `.env` file

### Validation
Run the existing retrieval validation to ensure your Qdrant setup is working:
```bash
python retrieve.py --batch-test
```

## Next Steps

1. Integrate the agent into your application
2. Customize the agent's behavior for your specific use case
3. Add additional tools or capabilities as needed
4. Implement caching for frequently asked questions