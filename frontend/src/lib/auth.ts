"use client";
import { create } from "zustand";

import { api, apiError, tokenStore } from "./api";
import type { TokenPair, User } from "./types";

interface AuthState {
  user: User | null;
  loading: boolean;
  initialized: boolean;
  login: (email: string, password: string, totp?: string) => Promise<User>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  setUser: (user: User | null) => void;
  hasRole: (...roles: string[]) => boolean;
}

export interface RegisterPayload {
  email: string;
  password: string;
  first_name: string;
  last_name: string;
  phone?: string;
  marketing_opt_in?: boolean;
}

export const useAuth = create<AuthState>((set, get) => ({
  user: null,
  loading: false,
  initialized: false,

  async login(email, password, totp) {
    set({ loading: true });
    try {
      const { data } = await api.post<TokenPair>("/auth/login", {
        email,
        password,
        totp_code: totp,
      });
      tokenStore.set(data.access_token, data.refresh_token);
      set({ user: data.user, initialized: true });
      return data.user;
    } catch (e) {
      throw new Error(apiError(e));
    } finally {
      set({ loading: false });
    }
  },

  async register(payload) {
    set({ loading: true });
    try {
      await api.post("/auth/register", { ...payload, accept_terms: true });
      return get().login(payload.email, payload.password);
    } catch (e) {
      throw new Error(apiError(e));
    } finally {
      set({ loading: false });
    }
  },

  async logout() {
    const refresh = tokenStore.refresh;
    try {
      if (refresh) await api.post("/auth/logout", { refresh_token: refresh });
    } catch {
      /* ignore */
    }
    tokenStore.clear();
    set({ user: null });
  },

  async refreshUser() {
    if (!tokenStore.access) {
      set({ initialized: true });
      return;
    }
    try {
      const { data } = await api.get<User>("/me");
      set({ user: data, initialized: true });
    } catch {
      set({ user: null, initialized: true });
    }
  },

  setUser: (user) => set({ user }),

  hasRole: (...roles) => {
    const u = get().user;
    if (!u) return false;
    return u.roles.some((r) => roles.includes(r.name));
  },
}));

export function primaryDashboard(user: User | null): string {
  if (!user) return "/login";
  const names = user.roles.map((r) => r.name);
  if (names.includes("super_administrator") || names.includes("administrator")) return "/admin";
  if (names.some((n) => ["therapist", "psychiatrist", "psychologist"].includes(n)))
    return "/therapist";
  if (names.includes("receptionist")) return "/admin/appointments";
  return "/dashboard";
}
