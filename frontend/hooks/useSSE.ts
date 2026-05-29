"use client";

import { useCallback, useRef, useState } from "react";
import { connectSSE } from "@/lib/sse/client";
import { SSE_EVENTS, type SSEEvent } from "@/types";

interface UseSSEOptions {
  onEvent?: (event: SSEEvent) => void;
  onError?: (error: Error) => void;
  onDone?: () => void;
}

interface UseSSEReturn {
  /** Accumulated full message text (token events concatenated) */
  text: string;
  /** Tool calls received during this stream */
  toolCalls: { name: string; result?: string }[];
  /** Whether the stream is active */
  isStreaming: boolean;
  /** Start a new SSE stream */
  start: (url: string, body?: unknown) => void;
  /** Abort the current stream */
  stop: () => void;
  /** Reset accumulated state */
  reset: () => void;
}

export function useSSE(options: UseSSEOptions = {}): UseSSEReturn {
  const { onEvent, onError, onDone } = options;

  const [text, setText] = useState("");
  const [toolCalls, setToolCalls] = useState<
    { name: string; result?: string }[]
  >([]);
  const [isStreaming, setIsStreaming] = useState(false);

  const abortRef = useRef<(() => void) | null>(null);
  const textRef = useRef("");

  const reset = useCallback(() => {
    abortRef.current?.();
    setText("");
    setToolCalls([]);
    setIsStreaming(false);
    textRef.current = "";
  }, []);

  const start = useCallback(
    (url: string, body?: unknown) => {
      abortRef.current?.();

      setText("");
      setToolCalls([]);
      setIsStreaming(true);
      textRef.current = "";

      const abort = connectSSE(url, body ?? {}, {
        onEvent: (event) => {
          onEvent?.(event);

          const { type, content, tool_name } = event;

          if (type === SSE_EVENTS.DELTA) {
            if (content) {
              textRef.current += content;
              setText(textRef.current);
            }
          } else if (type === SSE_EVENTS.TOOL_CALL) {
            if (tool_name) {
              setToolCalls((prev) => [
                ...prev,
                { name: tool_name },
              ]);
            }
          } else if (type === SSE_EVENTS.TOOL_RESULT) {
            setToolCalls((prev) => {
              const next = [...prev];
              const last = next[next.length - 1];
              if (last && !last.result && content) {
                last.result = content;
              }
              return next;
            });
          } else if (type === SSE_EVENTS.ERROR) {
            onError?.(new Error(content ?? "Stream error"));
          }
          // SSE_EVENTS.DONE is handled by onDone callback
        },
        onError: (err) => {
          setIsStreaming(false);
          onError?.(err);
        },
        onDone: () => {
          setIsStreaming(false);
          onDone?.();
        },
      });

      abortRef.current = abort;
    },
    [onEvent, onError, onDone]
  );

  const stop = useCallback(() => {
    abortRef.current?.();
    setIsStreaming(false);
  }, []);

  return { text, toolCalls, isStreaming, start, stop, reset };
}
