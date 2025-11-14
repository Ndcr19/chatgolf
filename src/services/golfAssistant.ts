// Service to interact with the Golf Assistant API
import axios from 'axios';

const API_BASE_URL = 'http://localhost:5000/api';

export interface AssistantResponse {
  message: string;
  unit: 'yardas' | 'metros' | 'pies' | null;
  emo?: boolean;
}

export interface LlmChatResponse {
  answer: string;
  guardrail?: 'in-domain' | 'out-of-domain';
  provider?: string;
}

export const golfAssistantService = {
  // Get a greeting from the assistant
  async getGreeting(): Promise<AssistantResponse> {
    try {
      const response = await axios.get(`${API_BASE_URL}/greet`);
      return {
        message: response.data.message,
        unit: response.data.unit ?? null,
        emo: !!response.data.emo,
      };
    } catch (error) {
      console.error('Error fetching greeting:', error);
      return {
        message: '¡Hola! Soy tu asistente de golf. ¿En qué puedo ayudarte hoy?',
        unit: null,
        emo: false,
      };
    }
  },

  // Get a club recommendation
  async getRecommendation(message: string): Promise<AssistantResponse> {
    try {
      const response = await axios.post(`${API_BASE_URL}/recommend`, { message });
      return {
        message: response.data.message,
        unit: response.data.unit ?? null,
        emo: !!response.data.emo,
      };
    } catch (error) {
      console.error('Error getting recommendation:', error);
      return {
        message: 'Lo siento, hubo un error al procesar tu solicitud. Por favor, inténtalo de nuevo más tarde.',
        unit: null,
        emo: false,
      };
    }
  },

  // LLM knowledge chat
  async llmChat(message: string): Promise<LlmChatResponse> {
    try {
      const response = await axios.post(`${API_BASE_URL}/llm/chat`, {
        messages: [{ role: 'user', content: message }]
      });
      return {
        answer: response.data.answer ?? '',
        guardrail: response.data.guardrail,
        provider: response.data.provider,
      };
    } catch (error: any) {
      const fallback = (error?.response?.data?.error as string) || 'No fue posible obtener respuesta del LLM.';
      return { answer: fallback, guardrail: undefined, provider: undefined };
    }
  },

  // Check if the API is available
  async checkHealth(): Promise<boolean> {
    try {
      await axios.get(`${API_BASE_URL}/health`);
      return true;
    } catch (error) {
      console.error('API health check failed:', error);
      return false;
    }
  },

  // Set unit preference in backend
  async setUnit(unit: 'yardas' | 'metros' | 'pies'): Promise<'yardas' | 'metros' | 'pies'> {
    const response = await axios.post(`${API_BASE_URL}/unit`, { unit });
    return response.data.unit as 'yardas' | 'metros' | 'pies';
  },

  // Toggle emotional layer
  async setEmo(enabled: boolean): Promise<boolean> {
    const response = await axios.post(`${API_BASE_URL}/emo`, { emo: enabled ? 'on' : 'off' });
    return !!response.data.emo;
  }
};
