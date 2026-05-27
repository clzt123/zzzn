"use client";

import { Bot, User, Wrench, FileCode } from "lucide-react";
import type { ChatMessage } from "@/stores/copilot-store";
import { cn } from "@/lib/utils";

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div
      className={cn(
        "flex gap-3 py-4",
        isUser ? "flex-row-reverse" : "flex-row"
      )}
    >
      {/* Avatar */}
      <div
        className={cn(
          "flex h-8 w-8 shrink-0 items-center justify-center rounded-full",
          isUser ? "bg-primary/20 text-primary" : "bg-accent/20 text-accent"
        )}
      >
        {isUser ? (
          <User className="h-4 w-4" />
        ) : (
          <Bot className="h-4 w-4" />
        )}
      </div>

      {/* Content */}
      <div
        className={cn(
          "max-w-[80%] rounded-xl px-4 py-3 text-sm leading-relaxed",
          isUser
            ? "bg-primary text-primary-foreground"
            : "bg-muted text-foreground"
        )}
      >
        <div className="whitespace-pre-wrap break-words">
          {message.content}
          {message.content === "" && (
            <span className="streaming-cursor" />
          )}
        </div>

        {/* Intent badge */}
        {message.intent && (
          <div className="mt-2 inline-block rounded bg-primary/10 px-2 py-0.5 text-xs text-primary">
            {message.intent}
          </div>
        )}

        {/* SQL rendered */}
        {message.sqlRendered && (
          <details className="mt-2">
            <summary className="flex cursor-pointer items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground">
              <FileCode className="h-3 w-3" />
              SQL
            </summary>
            <pre className="mt-1 overflow-x-auto rounded bg-background p-2 text-xs text-muted-foreground">
              {message.sqlRendered}
            </pre>
          </details>
        )}

        {/* Cypher rendered */}
        {message.cypherRendered && (
          <details className="mt-2">
            <summary className="flex cursor-pointer items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground">
              <FileCode className="h-3 w-3" />
              Cypher
            </summary>
            <pre className="mt-1 overflow-x-auto rounded bg-background p-2 text-xs text-muted-foreground">
              {message.cypherRendered}
            </pre>
          </details>
        )}

        {/* Tool calls */}
        {message.toolCalls && message.toolCalls.length > 0 && (
          <div className="mt-2 space-y-1">
            {message.toolCalls.map((tc, i) => (
              <div
                key={i}
                className="flex items-center gap-1.5 text-xs text-muted-foreground"
              >
                <Wrench className="h-3 w-3" />
                <span>{tc.name}</span>
                {tc.result && (
                  <span className="text-accent">completed</span>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Citations */}
        {message.citations && message.citations.length > 0 && (
          <div className="mt-3 border-t border-border pt-2">
            <p className="text-xs font-medium text-muted-foreground">
              参考来源
            </p>
            <ol className="mt-1 list-inside list-decimal text-xs text-muted-foreground">
              {message.citations.map((c, i) => (
                <li key={i}>
                  {(c.title as string) ?? (c.source as string) ?? `来源 ${i + 1}`}
                </li>
              ))}
            </ol>
          </div>
        )}
      </div>
    </div>
  );
}
