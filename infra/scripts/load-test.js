// k6 Load Test — BetVision AI
// Usage: k6 run infra/scripts/load-test.js

import http from "k6/http";
import { check, sleep, group } from "k6";

export const options = {
  stages: [
    { duration: "30s", target: 20 },   // Ramp up to 20 users
    { duration: "1m", target: 50 },     // Ramp up to 50 users
    { duration: "2m", target: 100 },    // Ramp up to 100 users
    { duration: "1m", target: 50 },     // Ramp down
    { duration: "30s", target: 0 },     // Cool down
  ],
  thresholds: {
    http_req_duration: ["p(95)<2000"], // 95% requests < 2s
    http_req_failed: ["rate<0.01"],     // < 1% error rate
  },
};

const BASE_URL = "http://localhost:8000";

export default function () {
  let token = "";

  group("Health Check", () => {
    const res = http.get(`${BASE_URL}/health`);
    check(res, { "status 200": (r) => r.status === 200 });
  });

  group("Catalog", () => {
    http.get(`${BASE_URL}/api/v1/catalog/countries`);
    http.get(`${BASE_URL}/api/v1/catalog/competitions`);
    http.get(`${BASE_URL}/api/v1/catalog/matches?page_size=10`);
    http.get(`${BASE_URL}/api/v1/catalog/search?q=fla`);
  });

  group("Login", () => {
    const loginRes = http.post(`${BASE_URL}/api/v1/auth/login`, JSON.stringify({
      email: "admin@betvision.ai",
      password: "Admin@123",
    }), { headers: { "Content-Type": "application/json" } });

    if (loginRes.status === 200) {
      token = JSON.parse(loginRes.body).access_token;
    }
  });

  if (token) {
    group("Authenticated", () => {
      const auth = { headers: { Authorization: `Bearer ${token}` } };
      http.get(`${BASE_URL}/api/v1/auth/me`, auth);
      http.get(`${BASE_URL}/api/v1/opportunities?limit=5`, auth);
      http.get(`${BASE_URL}/api/v1/strategies`, auth);
      http.get(`${BASE_URL}/api/v1/alerts`, auth);
    });
  }

  group("Metrics", () => {
    http.get(`${BASE_URL}/metrics`);
  });

  sleep(1);
}

export function handleSummary(data) {
  return {
    "load-test-summary.json": JSON.stringify(data),
    stdout: textSummary(data, { indent: "  ", enableColors: true }),
  };
}
