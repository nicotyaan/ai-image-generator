"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Download, Copy, RefreshCw, Eye, ChevronDown, ChevronUp } from "lucide-react";
import { GenerateResponse, getImageUrl } from "@/utils/api";
import toast from "react-hot-toast";

interface Props {
  result: GenerateResponse | null;
  isLoading: boolean;
  progress: number;
  onRegenerate?: () => void;
}

export default function ImageDisplay({ result, isLoading, progress, onRegenerate }: Props) {
  const [showPrompt, setShowPrompt] = useState(false);

  const handleDownload = async () => {
    if (!result) return;
    const url = getImageUrl(result.image_url);
    const a = document.createElement("a");
    a.href = url;
    a.download = `character_${result.id}.png`;
    a.click();
    toast.success("ダウンロードしました");
  };

  const handleCopyPrompt = () => {
    if (!result) return;
    navigator.clipboard.writeText(result.enhanced_prompt);
    toast.success("プロンプトをコピーしました");
  };

  return (
    <div className="flex flex-col h-full">
      <div className="relative flex-1 min-h-[400px] bg-gray-800/40 rounded-2xl border border-gray-700 overflow-hidden">
        <AnimatePresence mode="wait">
          {isLoading ? (
            <motion.div
              key="loading"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 flex flex-col items-center justify-center"
            >
              {/* AI生成アニメーション */}
              <div className="relative w-32 h-32 mb-6">
                <div className="absolute inset-0 rounded-full border-2 border-purple-500/30 animate-ping" />
                <div className="absolute inset-3 rounded-full border-2 border-pink-500/40 animate-ping [animation-delay:300ms]" />
                <div className="absolute inset-6 rounded-full border-2 border-purple-400/50 animate-ping [animation-delay:600ms]" />
                <div className="absolute inset-0 flex items-center justify-center">
                  <span className="text-4xl animate-pulse">✨</span>
                </div>
              </div>

              <p className="text-gray-300 font-medium mb-3">AIがキャラクターを描いています...</p>
              <div className="w-64">
                <div className="flex justify-between text-xs text-gray-500 mb-1">
                  <span>生成中</span>
                  <span>{Math.round(progress)}%</span>
                </div>
                <div className="h-1.5 bg-gray-700 rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-purple-500 to-pink-500 rounded-full"
                    initial={{ width: 0 }}
                    animate={{ width: `${progress}%` }}
                    transition={{ ease: "easeOut" }}
                  />
                </div>
              </div>

              <div className="mt-4 space-y-1 text-center">
                {progress < 30 && <p className="text-xs text-gray-500">LLMでプロンプトを強化中...</p>}
                {progress >= 30 && progress < 60 && <p className="text-xs text-gray-500">Stable Diffusionで描画中...</p>}
                {progress >= 60 && <p className="text-xs text-gray-500">仕上げ処理中...</p>}
              </div>
            </motion.div>
          ) : result ? (
            <motion.div
              key="result"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.4 }}
              className="absolute inset-0"
            >
              <img
                src={getImageUrl(result.image_url)}
                alt={result.original_prompt}
                className="w-full h-full object-contain"
              />
            </motion.div>
          ) : (
            <motion.div
              key="empty"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="absolute inset-0 flex flex-col items-center justify-center text-gray-500"
            >
              <div className="text-6xl mb-4 opacity-30">🎨</div>
              <p className="text-sm">キャラクターの説明を入力して</p>
              <p className="text-sm">「画像を生成」を押してください</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* アクションバー */}
      {result && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mt-3 space-y-2"
        >
          <div className="flex gap-2">
            <button
              onClick={handleDownload}
              className="flex-1 flex items-center justify-center gap-2 py-2 bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-xl text-sm text-gray-300 transition-colors"
            >
              <Download size={16} /> ダウンロード
            </button>
            <button
              onClick={handleCopyPrompt}
              className="flex-1 flex items-center justify-center gap-2 py-2 bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-xl text-sm text-gray-300 transition-colors"
            >
              <Copy size={16} /> プロンプトコピー
            </button>
            {onRegenerate && (
              <button
                onClick={onRegenerate}
                className="py-2 px-3 bg-gray-800 hover:bg-gray-700 border border-gray-700 rounded-xl text-sm text-gray-300 transition-colors"
              >
                <RefreshCw size={16} />
              </button>
            )}
          </div>

          {/* 使用プロンプト表示 */}
          <button
            onClick={() => setShowPrompt(!showPrompt)}
            className="w-full flex items-center justify-between px-3 py-2 bg-gray-800/40 rounded-lg text-xs text-gray-500 hover:text-gray-300 transition-colors"
          >
            <span className="flex items-center gap-1.5">
              <Eye size={13} /> 使用プロンプト
            </span>
            {showPrompt ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
          </button>

          {showPrompt && (
            <div className="p-3 bg-gray-800/40 rounded-xl border border-gray-700 space-y-2">
              <div>
                <p className="text-xs text-gray-500 mb-1">元のプロンプト</p>
                <p className="text-xs text-gray-300">{result.original_prompt}</p>
              </div>
              <div>
                <p className="text-xs text-gray-500 mb-1">強化後プロンプト</p>
                <p className="text-xs text-gray-400 leading-relaxed">{result.enhanced_prompt}</p>
              </div>
              {result.seed && (
                <p className="text-xs text-gray-500">Seed: {result.seed}</p>
              )}
            </div>
          )}
        </motion.div>
      )}
    </div>
  );
}
