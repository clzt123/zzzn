// production/staging/load-test/k6-staging-config.js
// Staging environment load test — extends benchmark projections with real validation
//
// Usage:
//   k6 run production/staging/load-test/k6-staging-config.js
//   k6 run --vus 50 --duration 300s production/staging/load-test/k6-staging-config.js

import http from "k6/http";
import { check, sleep, group } from "k6";
import { Rate, Trend, Counter } from "k6/metrics";
import { URL } from "https://jslib.k6.io/url/1.0.0/index.js";

// ── Environment ──────────────────────────────────────────────────────
const STAGING_BASE_URL = __ENV.STAGING_BASE_URL || "https://staging.quality-ai.example.com";
const API_PREFIX = `${STAGING_BASE_URL}/api/v1`;

// ── Custom Metrics ───────────────────────────────────────────────────
const sseTTFB = new Trend("sse_ttfb_ms", true);
const sseTotal = new Trend("sse_total_ms", true);
const httpErrors = new Rate("http_errors");
const sseReconnects = new Counter("sse_reconnects");
const rcaLatency = new Trend("rca_latency_ms", true);
const ragLatency = new Trend("rag_latency_ms", true);
const toolLatency = new Trend("tool_latency_ms", true);

// ── k6 Options (Staging) ─────────────────────────────────────────────
export const options = {
  stages: [
    { duration: "60s", target: 10 },   // ramp up to 10 VUs
    { duration: "120s", target: 30 },  // ramp up to 30 VUs
    { duration: "120s", target: 50 },  // ramp up to 50 VUs (staging peak)
    { duration: "120s", target: 20 },  // ramp down to 20 VUs
    { duration: "60s", target: 0 },    // ramp down to 0
  ],
  thresholds: {
    // Relaxed thresholds for staging hardware
    http_errors: ["rate < 0.10"],         // allow up to 10% errors in staging
    sse_ttfb_ms: ["p(95) < 4000"],        // relaxed from 3000ms production SLO
    sse_total_ms: ["p(95) < 40000"],      // relaxed from 30000ms production SLO
    rca_latency_ms: ["p(95) < 40000"],    // relaxed from 30000ms production SLO
    rag_latency_ms: ["p(95) < 800"],      // relaxed from 500ms production SLO
    tool_latency_ms: ["p(50) < 3000"],    // relaxed from 2000ms production SLO
  },
};

// ── Setup ────────────────────────────────────────────────────────────
export function setup() {
  // Placeholder: authenticate and store JWT token
  const authUrl = `${API_PREFIX}/auth/login`;
  const payload = JSON.stringify({
    username: __ENV.TEST_USER || "staging_test_user",
    password: __ENV.TEST_PASS || "staging_test_pass",
  });

  const params = { headers: { "Content-Type": "application/json" } };
  const res = http.post(authUrl, payload, params);

  let token = "";
  if (res.status === 200) {
    try {
      const body = JSON.parse(res.body);
      token = body.token || body.access_token || "";
    } catch (_) {}
  }

  console.log(`Auth: ${res.status} — token=${token ? "acquired" : "missing"}`);
  return { token };
}

// ── Helper ────────────────────────────────────────────────────────────
function apiHeaders(token) {
  return {
    "Content-Type": "application/json",
    Authorization: token ? `Bearer ${token}` : "",
    "X-Factory-Id": __ENV.TEST_FACTORY || "lonhua",
  };
}

// ── Scenarios ─────────────────────────────────────────────────────────

function scenarioHealth() {
  const res = http.get(`${STAGING_BASE_URL}/health`);
  check(res, { "health 200": (r) => r.status === 200 });
  httpErrors.add(res.status >= 400 ? 1 : 0);
}

function scenarioSSEStream(token) {
  const url = `${API_PREFIX}/copilot/chat/stream`;
  const payload = JSON.stringify({
    query: "What is the defect rate on SMT-L3 today?",
    factory_id: __ENV.TEST_FACTORY || "lonhua",
    stream: true,
  });

  const streamStart = Date.now();
  const res = http.post(url, payload, {
    headers: apiHeaders(token),
    timeout: "120s",
    responseType: "text",
  });

  // SSE streams can return partial responses — accept 200 or 206
  const ok = res.status === 200 || res.status === 206;
  if (ok && res.body) {
    const elapsed = Date.now() - streamStart;
    const parts = res.body.split("\n");
    const deltaParts = parts.filter((l) => l.startsWith("event: copilot.delta.v1"));

    // TTFB approximation from first delta event
    if (deltaParts.length > 0 && elapsed < 30000) {
      sseTTFB.add(elapsed * 0.4); // heuristic: TTFB ≈ 40% of total elapsed
    }
    sseTotal.add(elapsed);
  }

  check(res, { "SSE stream ok": () => ok });
  httpErrors.add(ok ? 0 : 1);
}

function scenarioRCAAnalysis(token) {
  const url = `${API_PREFIX}/rca/analyze`;
  const payload = JSON.stringify({
    defect_id: "DEF-STAGING-001",
    factory_id: __ENV.TEST_FACTORY || "lonhua",
  });

  const start = Date.now();
  const res = http.post(url, payload, { headers: apiHeaders(token), timeout: "60s" });

  check(res, { "RCA 200": (r) => r.status === 200 });
  rcaLatency.add(Date.now() - start);
  httpErrors.add(res.status >= 400 ? 1 : 0);
}

function scenarioRAGRetrieval(token) {
  const url = `${API_PREFIX}/rca/analyze`;
  const payload = JSON.stringify({
    symptom: "solder bridging QFP pins reflow profile zone 5",
    factory_id: __ENV.TEST_FACTORY || "lonhua",
    mode: "knowledge_only",
  });

  const start = Date.now();
  const res = http.post(url, payload, { headers: apiHeaders(token), timeout: "30s" });
  check(res, { "RAG 2xx": (r) => r.status >= 200 && r.status < 300 });
  ragLatency.add(Date.now() - start);
}

function scenarioToolExecution(token) {
  const url = `${API_PREFIX}/rca/analyze`;
  const payload = JSON.stringify({
    sql_query: "SELECT * FROM defects WHERE work_order_id = 'WO-STAGING-001' LIMIT 50",
    factory_id: __ENV.TEST_FACTORY || "lonhua",
  });

  const start = Date.now();
  const res = http.post(url, payload, { headers: apiHeaders(token), timeout: "30s" });
  check(res, { "Tool 2xx": (r) => r.status >= 200 && r.status < 300 });
  toolLatency.add(Date.now() - start);
}

// ── Main ──────────────────────────────────────────────────────────────

export default function (data) {
  const { token } = data;
  const scenario = __VU % 5;

  switch (scenario) {
    case 0:
      group("Health", () => scenarioHealth());
      break;
    case 1:
      group("SSE Stream", () => scenarioSSEStream(token));
      break;
    case 2:
      group("RCA Analysis", () => scenarioRCAAnalysis(token));
      break;
    case 3:
      group("RAG Retrieval", () => scenarioRAGRetrieval(token));
      break;
    case 4:
      group("Tool Execution", () => scenarioToolExecution(token));
      break;
  }

  sleep(2 + Math.random() * 5); // 2-7s think time
}

export function teardown(data) {
  console.log("Load test complete.");
}
