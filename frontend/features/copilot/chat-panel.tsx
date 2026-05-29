"use client";

import { useCallback, useEffect, useRef } from "react";
import { useCopilotStore, genId, type ChatMessage } from "@/stores/copilot-store";
import { useSSE } from "@/hooks/useSSE";
import { SSE_EVENTS } from "@/types";
import { MessageBubble } from "./message-bubble";
import { ChatInput } from "./chat-input";
import { Sparkles } from "lucide-react";

export function ChatPanel() {
  const {
    messages,
    isStreaming,
    conversationId,
    addMessage,
    appendContent,
    setStreaming,
    setConversationId,
    clear,
  } = useCopilotStore();

  const activeMsgRef = useRef<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const { start, stop } = useSSE({
    onEvent: (event) => {
      const activeId = activeMsgRef.current;
      if (!activeId) return;

      if (event.type === SSE_EVENTS.DELTA && event.content) {
        appendContent(activeId, event.content);
      }

      if (event.type === SSE_EVENTS.DONE && event.conversation_id) {
        setConversationId(event.conversation_id);
      }
    },
    onError: (err) => {
      if (activeMsgRef.current) {
        appendContent(activeMsgRef.current, `\n\n[错误: ${err.message}]`);
      }
      activeMsgRef.current = null;
      setStreaming(false);
    },
    onDone: () => {
      activeMsgRef.current = null;
      setStreaming(false);
    },
  });

  // Auto-scroll on new content
  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages]);

  const handleSend = useCallback(
    (text: string) => {
      const userMsg: ChatMessage = {
        id: genId(),
        role: "user",
        content: text,
        timestamp: Date.now(),
      };
      addMessage(userMsg);

      const assistantId = genId();
      activeMsgRef.current = assistantId;
      const assistantMsg: ChatMessage = {
        id: assistantId,
        role: "assistant",
        content: "",
        timestamp: Date.now(),
      };
      addMessage(assistantMsg);

      setStreaming(true);
      start("/copilot/chat/stream", {
        message: text,
        conversation_id: conversationId,
      });
    },
    [addMessage, setStreaming, start, conversationId]
  );

  const handleStop = useCallback(() => {
    stop();
    activeMsgRef.current = null;
    setStreaming(false);
  }, [stop, setStreaming]);

  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="flex items-center gap-3 border-b border-border px-6 py-4">
        <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
          <Sparkles className="h-5 w-5 text-primary" />
        </div>
        <div>
          <h2 className="text-sm font-semibold">质量 AI Copilot</h2>
          <p className="text-xs text-muted-foreground">
            基于 DeepSeek · 5 大分析引擎
          </p>
        </div>
        {messages.length > 0 && (
          <button
            onClick={clear}
            className="ml-auto text-xs text-muted-foreground hover:text-foreground"
          >
            清空对话
          </button>
        )}
      </div>

      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-6">
        {messages.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-2 text-muted-foreground">
            <Sparkles className="h-12 w-12 opacity-20" />
            <p className="text-sm">输入制程质量问题，启动 AI 分析</p>
            <p className="text-xs opacity-50">
              支持：根因分析 · 风险预警 · 质量追溯 · 报告生成
            </p>
          </div>
        ) : (
          messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))
        )}
      </div>

      {/* Input */}
      <ChatInput
        onSend={handleSend}
        onStop={handleStop}
        isStreaming={isStreaming}
      />
    </div>
  );
}
