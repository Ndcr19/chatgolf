import { useState, useEffect, useRef } from 'react';
import type { Message } from './types';
import { golfAssistantService } from './services/golfAssistant';
import Header from './components/Header';
import ChatMessages from './components/ChatMessages';
import MessageInput from './components/MessageInput';
import UnitBubble from './components/UnitBubble';
import EmotionBubble from './components/EmotionBubble';
import './App.css';

type Mode = 'game' | 'knowledge';

function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [unit, setUnit] = useState<'yardas' | 'metros' | 'pies' | null>(null);
  const [emo, setEmo] = useState<boolean>(false);
  const [mode, setMode] = useState<Mode>('game');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  // Load initial greeting
  useEffect(() => {
    const loadGreeting = async () => {
      try {
        const isApiAvailable = await golfAssistantService.checkHealth();
        if (!isApiAvailable) {
          console.error('No se pudo conectar con el servidor');
        }
        
        const greeting = await golfAssistantService.getGreeting();
        setUnit(greeting.unit ?? null);
        setEmo(!!greeting.emo);
        setMessages([{
          id: Date.now().toString(),
          text: greeting.message,
          sender: 'assistant',
          timestamp: new Date(),
        }]);
      } catch (error) {
        console.error('Error loading greeting:', error);
      }
    };

    loadGreeting();
  }, []);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = async (message: string) => {
    if (!message.trim()) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      text: message,
      sender: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      if (mode === 'game') {
        // Get assistant's response (game mode)
        const response = await golfAssistantService.getRecommendation(message);
        if (response.unit !== undefined) {
          setUnit(response.unit ?? null);
        }
        if (response.emo !== undefined) {
          setEmo(!!response.emo);
        }
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          text: response.message,
          sender: 'assistant',
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, assistantMessage]);
      } else {
        // Knowledge mode via Gemini
        const response = await golfAssistantService.llmChat(message);
        const text = response.guardrail === 'out-of-domain'
          ? 'Puedo ayudarte solo con temas de golf (historia, reglas R&A/USGA, tours, jugadores, equipamiento). Reformula tu pregunta en ese contexto.'
          : response.answer;
        const assistantMessage: Message = {
          id: (Date.now() + 1).toString(),
          text,
          sender: 'assistant',
          timestamp: new Date(),
        };
        setMessages(prev => [...prev, assistantMessage]);
      }
    } catch (error) {
      console.error('Error procesando el mensaje:', error);
      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        text: 'Ocurrió un error al procesar tu mensaje. Inténtalo nuevamente.',
        sender: 'assistant',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, assistantMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div
      className={`app mode-${mode} ${emo && mode === 'game' ? 'emo-on' : ''}`}
      data-unit={unit ?? 'none'}
    >
      <Header unit={unit} mode={mode} onToggleMode={(next) => setMode(next)} />
      <div className="chat-container">
        <ChatMessages messages={messages} isLoading={isLoading} />
        <div ref={messagesEndRef} />
      </div>
      <MessageInput onSendMessage={handleSendMessage} isLoading={isLoading} />
      {mode === 'game' && (
        <UnitBubble
          unit={unit}
          disabled={isLoading}
          onChangeUnit={async (u) => {
            try {
              const newUnit = await golfAssistantService.setUnit(u);
              setUnit(newUnit);
            } catch (e) {
              console.error('No se pudo actualizar la unidad', e);
            }
          }}
        />
      )}
      {mode === 'game' && (
        <EmotionBubble
          enabled={emo}
          disabled={isLoading}
          onToggle={async (enabled) => {
            try {
              const result = await golfAssistantService.setEmo(enabled);
              setEmo(result);
            } catch (e) {
              console.error('No se pudo actualizar la capa emocional', e);
            }
          }}
        />
      )}
    </div>
  );
}

export default App;
