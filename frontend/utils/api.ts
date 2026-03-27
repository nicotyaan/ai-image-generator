import axios from "axios";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
});

// トークンをリクエストヘッダーに自動付与
apiClient.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export interface GenerateRequest {
  prompt: string;
  style: "anime" | "realistic" | "fantasy" | "cyberpunk" | "chibi";
  width: number;
  height: number;
  steps: number;
  guidance_scale: number;
  seed?: number | null;
}

export interface GenerateResponse {
  id: number;
  original_prompt: string;
  enhanced_prompt: string;
  negative_prompt: string;
  image_url: string;
  width: number;
  height: number;
  seed: number | null;
  created_at: string;
}

export interface HistoryItem {
  id: number;
  original_prompt: string;
  enhanced_prompt: string;
  style: string;
  image_url: string;
  width: number;
  height: number;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export const generateImage = async (req: GenerateRequest): Promise<GenerateResponse> => {
  const { data } = await apiClient.post<GenerateResponse>("/generate", req);
  return data;
};

export const getRecentHistory = async (limit = 20): Promise<HistoryItem[]> => {
  const { data } = await apiClient.get<HistoryItem[]>(`/history/recent?limit=${limit}`);
  return data;
};

export const getMyHistory = async (limit = 20): Promise<HistoryItem[]> => {
  const { data } = await apiClient.get<HistoryItem[]>(`/history/me?limit=${limit}`);
  return data;
};

export const login = async (req: LoginRequest): Promise<{ access_token: string }> => {
  const { data } = await apiClient.post("/auth/login", req);
  return data;
};

export const register = async (req: RegisterRequest) => {
  const { data } = await apiClient.post("/auth/register", req);
  return data;
};

export const getImageUrl = (path: string): string => {
  if (path.startsWith("http")) return path;
  return `${process.env.NEXT_PUBLIC_API_URL?.replace("/api/v1", "") || "http://localhost:8000"}${path}`;
};
