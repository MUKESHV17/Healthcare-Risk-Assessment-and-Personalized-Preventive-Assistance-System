import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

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
