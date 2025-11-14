export interface Message {
  id: string;
  text: string;
  sender: 'user' | 'assistant';
  timestamp: Date;
}

export interface GolfClubRecommendation {
  club: string;
  message: string;
}

export interface GolfAssistantState {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
}
