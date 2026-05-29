import type { SSEEvent } from "@/types";

type SSECallback = (event: SSEEvent) => void;
type ErrorCallback = (error: Error) => void;
type DoneCallback = () => void;

interface SSEStreamOptions {
  onEvent: SSECallback;
  onError?: ErrorCallback;
  onDone?: DoneCallback;
  signal?: AbortSignal;
}

/**
 * Opens an SSE connection and parses the event stream.
 *
 * Returns an abort function for cancellation.
 *
 * Event format (from backend copilot_router.py):
 *   data: {"type":"token","content":"Hello"}\n\n
 *   data: [DONE]\n\n
 */
export function connectSSE(
  url: string,
  body: unknown,
  options: SSEStreamOptions
): () => void {
  const { onEvent, onError, onDone } = options;
  const controller = new AbortController();

  (async () => {
    try {
      const { authClient } = await import("@/lib/auth/auth-client");
      const reader = await authClient
        .stream(url, body)
        .then((body) => body.getReader());

      controller.signal.addEventListener("abort", () => {
        reader.cancel();
      });

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        // Parse complete SSE frames from buffer
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const data = line.slice(6).trim();

          if (data === "[DONE]") {
            onDone?.();
            return;
          }

          try {
            const event = JSON.parse(data) as SSEEvent;
            onEvent(event);
          } catch {
            // Skip unparseable frames
          }
        }
      }

      // Process remaining buffer
      if (buffer.startsWith("data: ")) {
        const data = buffer.slice(6).trim();
        if (data !== "[DONE]") {
          try {
            onEvent(JSON.parse(data) as SSEEvent);
          } catch {
            // skip
          }
        }
      }
      onDone?.();
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return; // intentional cancel — not an error
      }
      onError?.(
        err instanceof Error ? err : new Error("SSE connection failed")
      );
    }
  })();

  return () => controller.abort();
}
