import { useState, useRef } from 'react';
import type { KeyboardEvent } from 'react';
import { FiSend } from 'react-icons/fi';
import './MessageInput.css';

interface MessageInputProps {
  onSendMessage: (message: string) => void;
  isLoading: boolean;
}

const MessageInput = ({ onSendMessage, isLoading }: MessageInputProps) => {
  const [message, setMessage] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);
  
  const handleSend = () => {
    if (message.trim() && !isLoading) {
      onSendMessage(message.trim());
      setMessage('');
      inputRef.current?.focus();
    }
  };
  
  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };
  
  return (
    <div className="message-input">
      <div className="input-container">
        <input
          ref={inputRef}
          type="text"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Escribe tu mensaje..."
          disabled={isLoading}
          className={isLoading ? 'disabled' : ''}
        />
        <button
          aria-label="Enviar mensaje"
          onClick={handleSend}
          disabled={!message.trim() || isLoading}
          className={isLoading ? 'loading' : ''}
        >
          <FiSend className="send-icon" />
        </button>
      </div>
    </div>
  );
};

export default MessageInput;
