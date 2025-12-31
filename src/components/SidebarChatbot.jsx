import React, { useState, useRef, useEffect } from 'react';

const SidebarChatbot = ({ isExpanded, onToggle }) => {
  const [messages, setMessages] = useState([
    { id: 1, text: 'Hello! I\'m your AI assistant for Physical AI & Humanoid Robotics. Ask me about the textbook content!', sender: 'bot' }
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
      const response = await fetch('http://127.0.0.1:8003/api/query', {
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

  if (!isExpanded) {
    return (
      <div
        style={{
          position: 'fixed',
          top: '20px',
          right: '20px',
          zIndex: 1000,
        }}
      >
        <button
          onClick={onToggle}
          style={{
            width: '60px',
            height: '60px',
            borderRadius: '50%',
            backgroundColor: '#2563eb',
            color: 'white',
            border: 'none',
            fontSize: '24px',
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          }}
        >
          💬
        </button>
      </div>
    );
  }

  return (
    <div style={{
      position: 'fixed',
      top: '20px',
      right: '20px',
      zIndex: 1000,
      width: '350px',
      height: '500px',
      border: '1px solid #ddd',
      borderRadius: '8px',
      backgroundColor: 'white',
      display: 'flex',
      flexDirection: 'column',
      boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
    }}>
      <div style={{
        backgroundColor: '#2563eb',
        color: 'white',
        padding: '12px',
        borderRadius: '8px 8px 0 0',
        fontWeight: 'bold',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <span>AI Assistant</span>
        <button
          onClick={onToggle}
          style={{
            background: 'none',
            border: 'none',
            color: 'white',
            fontSize: '18px',
            cursor: 'pointer',
            padding: '0',
            width: '24px',
            height: '24px',
          }}
        >
          ×
        </button>
      </div>

      <div style={{
        flex: 1,
        padding: '12px',
        overflowY: 'auto',
        backgroundColor: '#f9fafb'
      }}>
        {messages.map((message) => (
          <div
            key={message.id}
            className={`message ${message.sender}`}
            style={{
              marginBottom: '10px',
              textAlign: message.sender === 'user' ? 'right' : 'left'
            }}
          >
            <div
              style={{
                display: 'inline-block',
                padding: '6px 10px',
                borderRadius: '16px',
                maxWidth: '85%',
                backgroundColor: message.sender === 'user' ? '#3b82f6' : '#e5e7eb',
                color: message.sender === 'user' ? 'white' : '#374151',
                fontSize: '14px'
              }}
            >
              {message.text}
              {message.sources && message.sources.length > 0 && (
                <div style={{ marginTop: '4px', fontSize: '0.75em', color: '#6b7280' }}>
                  <strong>Sources:</strong>
                  <ul style={{ margin: '2px 0', padding: '0 0 0 12px' }}>
                    {message.sources.map((source, index) => (
                      <li key={index} style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{source.title}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message bot" style={{ textAlign: 'left', marginBottom: '10px' }}>
            <div
              style={{
                display: 'inline-block',
                padding: '6px 10px',
                borderRadius: '16px',
                backgroundColor: '#e5e7eb',
                color: '#374151',
                fontSize: '14px'
              }}
            >
              Thinking...
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendMessage} style={{
        padding: '12px',
        borderTop: '1px solid #ddd',
        backgroundColor: 'white'
      }}>
        <div style={{ display: 'flex', gap: '6px' }}>
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask about the content..."
            style={{
              flex: 1,
              padding: '6px 10px',
              border: '1px solid #ddd',
              borderRadius: '16px',
              fontSize: '14px'
            }}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            style={{
              padding: '6px 12px',
              backgroundColor: '#2563eb',
              color: 'white',
              border: 'none',
              borderRadius: '16px',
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

const ChatbotProvider = () => {
  const [isChatbotExpanded, setIsChatbotExpanded] = useState(false);

  const toggleChatbot = () => {
    setIsChatbotExpanded(!isChatbotExpanded);
  };

  return (
    <SidebarChatbot
      isExpanded={isChatbotExpanded}
      onToggle={toggleChatbot}
    />
  );
};

export { ChatbotProvider };