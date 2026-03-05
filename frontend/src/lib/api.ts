/**
 * API client for the GameSensei backend.
 */

import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Handle 401 — redirect to login
api.interceptors.response.use(
  (res) => res,
  (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      if (window.location.pathname !== "/login") {
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

// ── Auth ──────────────────────────────────────────────────────

export async function register(
  email: string,
  username: string,
  password: string,
  primaryGame: string = "valorant"
) {
  const res = await api.post("/auth/register", {
    email,
    username,
    password,
    primary_game: primaryGame,
  });
  _storeTokens(res.data);
  return res.data;
}

export async function login(email: string, password: string) {
  const res = await api.post("/auth/login", { email, password });
  _storeTokens(res.data);
  return res.data;
}

export async function getMe() {
  const res = await api.get("/auth/me");
  return res.data;
}

export async function updateProfile(data: {
  username?: string;
  primary_game?: string;
  rank?: string;
}) {
  const res = await api.patch("/auth/me", data);
  return res.data;
}

export function logout() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
  window.location.href = "/";
}

// ── Clips ─────────────────────────────────────────────────────

export async function uploadClip(
  file: File,
  title: string,
  description: string = "",
  game: string = "valorant"
) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("title", title);
  formData.append("description", description);
  formData.append("game", game);

  const res = await api.post("/clips/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return res.data;
}

export async function listClips() {
  const res = await api.get("/clips");
  return res.data;
}

export async function getClip(id: string) {
  const res = await api.get(`/clips/${id}`);
  return res.data;
}

export async function analyzeClip(id: string) {
  const res = await api.post(`/clips/${id}/analyze`);
  return res.data;
}

export async function deleteClip(id: string) {
  await api.delete(`/clips/${id}`);
}

export async function getClipSummary() {
  const res = await api.get("/clips/summary");
  return res.data;
}

// ── Subscriptions ─────────────────────────────────────────────

export async function getSubscriptionStatus() {
  const res = await api.get("/subscriptions/status");
  return res.data;
}

export async function createCheckout(plan: "monthly" | "yearly") {
  const res = await api.post("/subscriptions/checkout", { plan });
  return res.data;
}

// ── Internal ──────────────────────────────────────────────────

function _storeTokens(data: { access_token: string; refresh_token: string }) {
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("refresh_token", data.refresh_token);
}

export default api;
