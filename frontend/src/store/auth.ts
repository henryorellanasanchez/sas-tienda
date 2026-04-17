import { create } from "zustand";
import api from "@/lib/api";

interface User {
  id: string;
  nombre: string;
  email: string;
  rol: "administrador" | "cajero" | "supervisor";
  tenant_id: string;
}

interface AuthState {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  loadMe: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isLoading: false,

  login: async (email, password) => {
    set({ isLoading: true });
    const res = await api.post(`/auth/login`, { email, password });
    localStorage.setItem("access_token", res.data.access_token);
    localStorage.setItem("refresh_token", res.data.refresh_token);
    // Cargar datos del usuario
    const me = await api.get("/auth/me");
    localStorage.setItem("tenant_id", me.data.tenant_id);
    set({ user: me.data, isLoading: false });
  },

  logout: () => {
    localStorage.clear();
    set({ user: null });
    window.location.href = "/login";
  },

  loadMe: async () => {
    try {
      const res = await api.get("/auth/me");
      set({ user: res.data });
    } catch {
      set({ user: null });
    }
  },
}));
