// Centralised, typed HTTP client.
//
// One axios instance owns the base URL and an interceptor that attaches the bearer
// token to every request, so components never deal with auth headers directly.

import axios, { AxiosError } from "axios";
import type { Booking, Flight, Token, User } from "./types";

const TOKEN_KEY = "aeroops.token";

export const tokenStore = {
  get: (): string | null => localStorage.getItem(TOKEN_KEY),
  set: (token: string): void => localStorage.setItem(TOKEN_KEY, token),
  clear: (): void => localStorage.removeItem(TOKEN_KEY),
};

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? "/api/v1",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export function isUnauthorized(error: unknown): boolean {
  return error instanceof AxiosError && error.response?.status === 401;
}

// --- Auth -----------------------------------------------------------------
export async function login(email: string, password: string): Promise<Token> {
  // The token endpoint expects OAuth2 form encoding (username/password).
  const form = new URLSearchParams({ username: email, password });
  const { data } = await api.post<Token>("/auth/login", form, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return data;
}

export async function getMe(): Promise<User> {
  const { data } = await api.get<User>("/auth/me");
  return data;
}

// --- Resources ------------------------------------------------------------
export async function listFlights(): Promise<Flight[]> {
  const { data } = await api.get<Flight[]>("/flights");
  return data;
}

export async function listBookings(): Promise<Booking[]> {
  const { data } = await api.get<Booking[]>("/bookings");
  return data;
}
