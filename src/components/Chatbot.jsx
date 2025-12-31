import React, { useState, useRef, useEffect } from 'react';
import { useBaseUrl } from '@docusaurus/useBaseUrl';

const Chatbot = () => {
  const [messages, setMessages] = useState([
    { id: 1, text: 'Hello! I\'m your AI assistant for the Physical AI & Humanoid Robotics textbook. Ask me any questions about the content!', sender: 'bot' }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    const userMessage = { id: Date.now(), text: inputValue, sender: 'user' };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Send message to backend API
      const response = await fetch('http://127.0.0.1:8000/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: inputValue,
          top_k: 5,
          score_threshold: 0.5
        }),
      });

      if (response.ok) {
        const data = await response.json();
        const botMessage = {
          id: Date.now() + 1,
          text: data.response,
          sender: 'bot',
          sources: data.source_documents || []
        };
        setMessages(prev => [...prev, botMessage]);
      } else {
        const errorData = await response.json();
        const errorMessage = {
          id: Date.now() + 1,
          text: `Error: ${errorData.detail?.error || 'Failed to get response'}`,
          sender: 'bot'
        };
        setMessages(prev => [...prev, errorMessage]);
      }
    } catch (error) {
      const errorMessage = {
        id: Date.now() + 1,
        text: `Error: ${error.message || 'Failed to connect to the server'}`,
        sender: 'bot'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="chatbot-container" style={{
      maxWidth: '800px',
      margin: '0 auto',
      border: '1px solid #ddd',
      borderRadius: '8px',
      height: '600px',
      display: 'flex',
      flexDirection: 'column',
      fontFamily: 'system-ui, -apple-system, sans-serif'
    }}>
      <div className="chatbot-header" style={{
        backgroundColor: '#2563eb',
        color: 'white',
        padding: '16px',
        borderRadius: '8px 8px 0 0',
        fontWeight: 'bold'
      }}>
        Physical AI & Humanoid Robotics Assistant
      </div>

      <div className="chatbot-messages" style={{
        flex: 1,
        padding: '16px',
        overflowY: 'auto',
        backgroundColor: '#f9fafb'
      }}>
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.sender}`}
            style={{
              marginBottom: '12px',
              textAlign: message.sender === 'user' ? 'right' : 'left'
            }}
          >
            <div
              style={{
                display: 'inline-block',
                padding: '8px 12px',
                borderRadius: '18px',
                maxWidth: '80%',
                backgroundColor: message.sender === 'user' ? '#3b82f6' : '#e5e7eb',
                color: message.sender === 'user' ? 'white' : '#374151'
              }}
            >
              {message.text}
              {message.sources && message.sources.length > 0 && (
                <div style={{ marginTop: '8px', fontSize: '0.8em', color: '#6b7280' }}>
                  <strong>Sources:</strong>
                  <ul style={{ margin: '4px 0', padding: '0 0 0 16px' }}>
                    {message.sources.map((source, index) => (
                      <li key={index}>{source.title}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message bot" style={{ textAlign: 'left', marginBottom: '12px' }}>
            <div
              style={{
                display: 'inline-block',
                padding: '8px 12px',
                borderRadius: '18px',
                backgroundColor: '#e5e7eb',
                color: '#374151'
              }}
            >
              Thinking...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendMessage} className="chatbot-input" style={{
        padding: '16px',
        borderTop: '1px solid #ddd',
        backgroundColor: 'white'
      }}>
        <div style={{ display: 'flex', gap: '8px' }}>
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask a question about Physical AI & Humanoid Robotics..."
           style={{
  width: '380px',
  height: '300px',
  position: 'fixed',
  right: '20px',
  bottom: '20px',
  border: '1px solid #ddd',
  borderRadius: '12px',
  display: 'flex',
  flexDirection: 'column',
  fontFamily: 'system-ui, -apple-system, sans-serif',
  backgroundColor: 'white',
  zIndex: 9999,
  boxShadow: '0 10px 30px rgba(0,0,0,0.15)'
}}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            style={{
              padding: '8px 16px',
              backgroundColor: '#25eb9fbd',
              color: 'white',
              border: 'none',
              borderRadius: '18px',
              cursor: 'pointer',
              fontSize: '14px'
            }}
          >
            Send
          </button>
        </div>
      </form>
    </div>
  );
};

export default Chatbot;