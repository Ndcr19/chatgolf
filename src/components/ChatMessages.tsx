import type { Message } from '../types';
import './ChatMessages.css';

interface ChatMessagesProps {
  messages: Message[];
  isLoading: boolean;
}

const ChatMessages = ({ messages, isLoading }: ChatMessagesProps) => {
  const formatTime = (date: Date) => {
    return new Date(date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="chat-messages">
      {messages.map((message) => (
        <div 
          key={message.id}
          className={`message-container ${message.sender}`}
        >
          <div className={`message ${message.sender}`}>
            <div className="message-header">
              {message.sender === 'user' ? 'Tú' : 'Asistente'} • {formatTime(message.timestamp)}
            </div>
            <div className="message-content">
              {message.text}
            </div>
          </div>
        </div>
      ))}
      
      {isLoading && (
        <div className="message-container assistant">
          <div className="message assistant">
            <div className="loading-indicator">
              <div className="spinner"></div>
              <span>Pensando...</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ChatMessages;
