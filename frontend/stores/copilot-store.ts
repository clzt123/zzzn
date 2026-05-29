import { create } from "zustand";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  intent?: string;
  citations?: Record<string, unknown>[];
  sqlRendered?: string;
  cypherRendered?: string;
  toolCalls?: { name: string; result?: string }[];
  timestamp: number;
}

interface CopilotState {
  conversationId: string | null;
  messages: ChatMessage[];
  isStreaming: boolean;

  addMessage: (msg: ChatMessage) => void;
  appendContent: (id: string, chunk: string) => void;
  setStreaming: (v: boolean) => void;
  setConversationId: (id: string) => void;
  clear: () => void;
}

function genId(): string {
  return `msg_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
}

export const useCopilotStore = create<CopilotState>()((set) => ({
  conversationId: null,
  messages: [],
  isStreaming: false,

  addMessage: (msg) =>
    set((s) => ({ messages: [...s.messages, msg] })),

  appendContent: (id, chunk) =>
    set((s) => ({
      messages: s.messages.map((m) =>
        m.id === id ? { ...m, content: m.content + chunk } : m
      ),
    })),

  setStreaming: (v) => set({ isStreaming: v }),
  setConversationId: (id) => set({ conversationId: id }),
  clear: () => set({ messages: [], conversationId: null }),
}));

export { genId };
