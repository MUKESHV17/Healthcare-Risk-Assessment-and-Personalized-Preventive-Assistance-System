import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const TOKEN_STORAGE_KEY = "medrisk_token";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string | null): void {
  if (typeof window === "undefined") return;
  if (token) {
    localStorage.setItem(TOKEN_STORAGE_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
  }
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

apiClient.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      setStoredToken(null);
      window.dispatchEvent(new CustomEvent("medrisk:unauthorized"));
    }
    return Promise.reject(error);
  }
);

export interface UserProfile {
  id: number;
  name: string;
  email: string;
  role: "patient" | "admin";
  age?: number | null;
  gender?: "Male" | "Female" | "Other" | null;
  height_cm?: number | null;
  weight_kg?: number | null;
  language: "en" | "ta";
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in_minutes: number;
  user: UserProfile;
}

export interface HealthStatusResponse {
  status: string;
  app: string;
  environment: string;
  version: string;
  disclaimer: string;
}

export async function fetchHealthStatus(): Promise<HealthStatusResponse> {
  const { data } = await apiClient.get<HealthStatusResponse>("/health");
  return data;
}

export async function loginApi(payload: {
  email: string;
  password: string;
}): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/v1/auth/login",
    payload
  );
  return data;
}

export async function registerApi(payload: {
  name: string;
  email: string;
  password: string;
  age?: number;
  gender?: "Male" | "Female" | "Other";
  language?: "en" | "ta";
}): Promise<TokenResponse> {
  const { data } = await apiClient.post<TokenResponse>(
    "/api/v1/auth/register",
    payload
  );
  return data;
}

export async function fetchMeApi(): Promise<UserProfile> {
  const { data } = await apiClient.get<UserProfile>("/api/v1/auth/me");
  return data;
}

export async function fetchLabReferenceApi(): Promise<{
  version: string;
  labs: Record<
    string,
    {
      display_name: string;
      display_name_ta: string;
      standard_unit: string;
      normal_range_text: string;
      description_en: string;
      description_ta: string;
    }
  >;
}> {
  const { data } = await apiClient.get("/api/v1/reference/labs");
  return data;
}

export function extractApiError(err: unknown, fallback = "Something went wrong."): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data as
      | { error?: { message?: string }; detail?: string }
      | undefined;
    return data?.error?.message || (typeof data?.detail === "string" ? data.detail : null) || err.message || fallback;
  }
  return err instanceof Error ? err.message : fallback;
}
