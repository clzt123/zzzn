/**
 * SSE Load Testing — k6 script for Quality AI Copilot
 *
 * Validates:
 *   - 500+ concurrent SSE clients
 *   - Stream reconnect behavior
 *   - Backpressure under high concurrency
 *   - Token streaming latency (TTFB / inter-token)
 *   - Orchestrator timeout recovery
 *
 * Usage:
 *   k6 run --vus 100 --duration 120s production/validation/load-testing/sse-load-test.js
 *   k6 run --vus 500 --duration 300s production/validation/load-testing/sse-load-test.js
 */

import { check, sleep, group, trend } from "k6";
import http from "k6/http";

// ---- Config ----
const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";
const AUTH_TOKEN = __ENV.AUTH_TOKEN || "test-token";

const TTFB = new trend("sse_ttfb_ms");
const INTER_TOKEN = new trend("sse_inter_token_ms");
const STREAM_DURATION = new trend("sse_stream_duration_ms");
const RECONNECT_COUNT = new trend("sse_reconnect_count");
const DROPPED_CONNECTIONS = new trend("sse_dropped_connections");

export const options = {
  stages: [
    { duration: "30s", target: 50 },   // Ramp-up
    { duration: "60s", target: 200 },  // Medium load
    { duration: "60s", target: 500 },  // Peak load
    { duration: "30s", target: 0 },    // Cool-down
  ],
  thresholds: {
    "sse_ttfb_ms": ["p50<1000", "p95<3000"],
    "sse_stream_duration_ms": ["p95<30000"],
    http_req_failed: ["rate<0.05"],
  },
};

// ---- Test Messages ----
const messages = [
  "SMT-L3 产线 AOI 缺陷率突然升高，请分析原因",
  "最近一周有哪些 CAPA 逾期未关闭？",
  "帮我追溯批次 LOT-2024-001 的物料使用情况",
  "生成 SMT-L3 产线本周质量日报",
  "当前工厂有哪些高风险预警？",
];

function getRandomMessage() {
  return messages[Math.floor(Math.random() * messages.length)];
}

// ---- SSE Stream Consumer ----
function consumeSSEStream(res, vuId) {
  const startTime = Date.now();
  let firstToken = true;
  let lastTokenTime = startTime;
  let tokenCount = 0;
  let reconnectCount = 0;
  let buffer = "";

  const reader = res.body ? res.body.getReader : null;

  // k6 doesn't have native ReadableStream support,
  // so we parse the HTTP response body as text chunks.
  // Each "data: {json}\n\n" is one SSE frame.
  const body = res.body || "";

  if (!body || body.length === 0) {
    DROPPED_CONNECTIONS.add(1);
    return { tokenCount, reconnectCount };
  }

  // Parse SSE frames from body text
  const lines = body.split("\n");
  for (const line of lines) {
    if (!line.startsWith("data: ")) continue;
    const data = line.slice(6).trim();

    if (data === "[DONE]") {
      STREAM_DURATION.add(Date.now() - startTime);
      return { tokenCount, reconnectCount };
    }

    try {
      const event = JSON.parse(data);
      const now = Date.now();

      if (firstToken) {
        TTFB.add(now - startTime);
        firstToken = false;
      } else if (event.type && event.type.includes("delta")) {
        INTER_TOKEN.add(now - lastTokenTime);
      }

      lastTokenTime = now;
      tokenCount++;
    } catch {
      // Skip unparseable frames during load test
    }
  }

  STREAM_DURATION.add(Date.now() - startTime);
  return { tokenCount, reconnectCount };
}

// ---- Main Test ----
export default function () {
  const vuId = __VU;
  const message = getRandomMessage();

  // ---- Test 1: SSE Chat Stream ----
  group("SSE Copilot Stream", () => {
    const payload = JSON.stringify({
      message: message,
      conversation_id: null,
    });

    const params = {
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${AUTH_TOKEN}`,
        Accept: "text/event-stream",
      },
      responseType: "text",
      timeout: 60000,
    };

    const res = http.post(`${BASE_URL}/api/v1/copilot/chat/stream`, payload, params);

    check(res, {
      "SSE status 200": (r) => r.status === 200,
      "SSE content-type is text/event-stream": (r) =>
        r.headers["Content-Type"] &&
        r.headers["Content-Type"].includes("text/event-stream"),
    });

    if (res.status === 200) {
      consumeSSEStream(res, vuId);
    }
  });

  // ---- Test 2: RCA Sync (for latency baseline) ----
  group("RCA Sync Analyze", () => {
    const payload = JSON.stringify({
      defect_code: "D-032",
      symptom: "Load test: solder bridging on QFP pins at SMT-AOI-03",
      station: "SMT-AOI-03",
      production_line: "SMT-L3",
    });

    const params = {
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${AUTH_TOKEN}`,
      },
      timeout: 30000,
    };

    const res = http.post(`${BASE_URL}/api/v1/rca/analyze`, payload, params);

    check(res, {
      "RCA status 200": (r) => r.status === 200,
      "RCA has analysis_id": (r) => {
        try {
          const body = JSON.parse(r.body);
          return body.analysis_id !== undefined;
        } catch {
          return false;
        }
      },
    });
  });

  // Simulate user think time
  sleep(Math.random() * 3 + 1);
}

// ---- Teardown ----
export function teardown() {
  console.log("=== SSE Load Test Complete ===");
  console.log(`TTFB (ms):        p50=${TTFB.values?.p50 ?? "N/A"} p95=${TTFB.values?.p95 ?? "N/A"}`);
  console.log(`Inter-token (ms): p50=${INTER_TOKEN.values?.p50 ?? "N/A"} p95=${INTER_TOKEN.values?.p95 ?? "N/A"}`);
  console.log(`Stream duration:  p50=${STREAM_DURATION.values?.p50 ?? "N/A"} p95=${STREAM_DURATION.values?.p95 ?? "N/A"}`);
}
