"use client";

import { useState, useCallback } from "react";
import { generateImage, GenerateRequest, GenerateResponse } from "@/utils/api";
import toast from "react-hot-toast";

interface GenerationState {
  isLoading: boolean;
  result: GenerateResponse | null;
  error: string | null;
  progress: number;
}

export function useImageGeneration() {
  const [state, setState] = useState<GenerationState>({
    isLoading: false,
    result: null,
    error: null,
    progress: 0,
  });

  const generate = useCallback(async (request: GenerateRequest) => {
    setState({ isLoading: true, result: null, error: null, progress: 0 });

    // プログレスのシミュレーション（実際の進捗はSSEで取得するのが理想）
    const progressInterval = setInterval(() => {
      setState((prev) => ({
        ...prev,
        progress: Math.min(prev.progress + Math.random() * 15, 85),
      }));
    }, 800);

    try {
      const toastId = toast.loading("画像を生成中...", { duration: Infinity });
      const result = await generateImage(request);

      clearInterval(progressInterval);
      setState({ isLoading: false, result, error: null, progress: 100 });
      toast.success("画像の生成が完了しました！", { id: toastId });
      return result;
    } catch (err: unknown) {
      clearInterval(progressInterval);
      const message =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "画像生成中にエラーが発生しました";
      setState({ isLoading: false, result: null, error: message, progress: 0 });
      toast.error(message);
      return null;
    }
  }, []);

  const reset = useCallback(() => {
    setState({ isLoading: false, result: null, error: null, progress: 0 });
  }, []);

  return { ...state, generate, reset };
}
