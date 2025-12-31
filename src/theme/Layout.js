import React, { useState, useEffect } from 'react';
import DefaultLayout from '@theme-original/Layout';
import { ChatbotProvider } from '../components/SidebarChatbot';

export default function Layout(props) {
  const [showChatbot, setShowChatbot] = useState(false);

  // Only show chatbot on client side to avoid SSR issues
  useEffect(() => {
    setShowChatbot(true);
  }, []);

  return (
    <>
      <DefaultLayout {...props} />
      {showChatbot && <ChatbotProvider />}
    </>
  );
}