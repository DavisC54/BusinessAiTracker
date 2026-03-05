/**
 * Authentication state management with Zustand.
 */

import { create } from "zustand";
import { getMe, login as apiLogin, register as apiRegister, logout as apiLogout } from "@/lib/api";

interface User {
  id: string;
  email: string;
  username: string;
  is_pro: boolean;
  primary_game: string;
  rank: string;
}

interface AuthState {
  user: User | null;
  loading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, username: string, password: string, game?: string) => Promise<void>;
  logout: () => void;
  loadUser: () => Promise<void>;
}

export const useAuth = create<AuthState>((set) => ({
  user: null,
  loading: true,
  error: null,

  login: async (email, password) => {
    set({ loading: true, error: null });
    try {
      const data = await apiLogin(email, password);
      set({ user: data.user, loading: false });
    } catch (e: any) {
      set({
        error: e.response?.data?.detail || "Login failed",
        loading: false,
      });
      throw e;
    }
  },

  register: async (email, username, password, game = "valorant") => {
    set({ loading: true, error: null });
    try {
      const data = await apiRegister(email, username, password, game);
      set({ user: data.user, loading: false });
    } catch (e: any) {
      set({
        error: e.response?.data?.detail || "Registration failed",
        loading: false,
      });
      throw e;
    }
  },

  logout: () => {
    set({ user: null });
    apiLogout();
  },

  loadUser: async () => {
    const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null;
    if (!token) {
      set({ loading: false });
      return;
    }
    try {
      const user = await getMe();
      set({ user, loading: false });
    } catch {
      set({ user: null, loading: false });
    }
  },
}));
