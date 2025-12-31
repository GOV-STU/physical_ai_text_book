import React from 'react';
import {useLocation} from '@docusaurus/router';
import {ChatBotProvider} from '@site/src/components/SidebarChatbot';

export default function LayoutWrapper(props) {
  const {children} = props;
  const location = useLocation();

  // Don't show on the chatbot page itself to avoid duplication
  const shouldShowChatbot = location.pathname !== '/chatbot';

  return (
    <>
      {children}
      {shouldShowChatbot && <ChatBotProvider />}
    </>
  );
}