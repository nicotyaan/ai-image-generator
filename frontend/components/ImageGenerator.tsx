"use client";

import { useState, useCallback } from "react";
import { motion } from "framer-motion";
import { Wand2, History } from "lucide-react";
import PromptInput from "./PromptInput";
import ImageDisplay from "./ImageDisplay";
import HistoryPanel from "./HistoryPanel";
import { useImageGeneration } from "@/hooks/useImageGeneration";
import { GenerateRequest, HistoryItem } from "@/utils/api";

export default function ImageGenerator() {
  const { isLoading, result, progress, generate, reset } = useImageGeneration();
  const [lastRequest, setLastRequest] = useState<GenerateRequest | null>(null);
  const [refreshHistory, setRefreshHistory] = useState(0);
  const [showHistory, setShowHistory] = useState(false);

  const handleGenerate = useCallback(
    async (req: GenerateRequest) => {
      setLastRequest(req);
      const res = await generate(req);
      if (res) setRefreshHistory((n) => n + 1);
    },
    [generate]
  );

  const handleRegenerate = useCallback(() => {
    if (lastRequest) {
      reset();
      handleGenerate({ ...lastRequest, seed: null });
    }
  }, [lastRequest, handleGenerate, reset]);

  const handleHistorySelect = (item: HistoryItem) => {
    setShowHistory(false);
  };

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      {/* ヘッダー */}
      <header className="border-b border-gray-800 bg-gray-950/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-gradient-to-br from-purple-600 to-pink-600 rounded-xl">
              <Wand2 size={20} />
            </div>
            <div>
              <h1 className="font-bold text-lg leading-none">AI Character Generator</h1>
              <p className="text-xs text-gray-500 mt-0.5">Powered by LLM + Stable Diffusion</p>
            </div>
          </div>
          <button
            onClick={() => setShowHistory(!showHistory)}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm transition-colors border ${
              showHistory
                ? "bg-purple-600/20 border-purple-500/50 text-purple-300"
                : "bg-gray-800/60 border-gray-700 text-gray-400 hover:text-gray-200"
            }`}
          >
            <History size={16} />
            <span className="hidden sm:inline">履歴</span>
          </button>
        </div>
      </header>

      {/* メインコンテンツ */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className={`grid gap-6 ${showHistory ? "lg:grid-cols-[1fr_1.2fr_320px]" : "lg:grid-cols-[1fr_1.2fr]"}`}>
          {/* 左: プロンプト入力 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="bg-gray-900/60 backdrop-blur border border-gray-800 rounded-2xl p-6"
          >
            <h2 className="text-base font-semibold text-gray-200 mb-5 flex items-center gap-2">
              <span className="text-purple-400">✍️</span> キャラクター設定
            </h2>
            <PromptInput onGenerate={handleGenerate} isLoading={isLoading} />
          </motion.div>

          {/* 中央: 画像表示 */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="bg-gray-900/60 backdrop-blur border border-gray-800 rounded-2xl p-6"
          >
            <h2 className="text-base font-semibold text-gray-200 mb-5 flex items-center gap-2">
              <span className="text-pink-400">🖼️</span> 生成結果
            </h2>
            <ImageDisplay
              result={result}
              isLoading={isLoading}
              progress={progress}
              onRegenerate={lastRequest ? handleRegenerate : undefined}
            />
          </motion.div>

          {/* 右: 履歴パネル */}
          {showHistory && (
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              className="bg-gray-900/60 backdrop-blur border border-gray-800 rounded-2xl p-5"
            >
              <HistoryPanel
                refreshTrigger={refreshHistory}
                onSelect={handleHistorySelect}
              />
            </motion.div>
          )}
        </div>

        {/* フロー説明 */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
          className="mt-8 flex items-center justify-center gap-3 text-xs text-gray-600"
        >
          {[
            { icon: "✍️", label: "日本語で説明" },
            { icon: "→", label: "" },
            { icon: "🤖", label: "LLMがプロンプト強化" },
            { icon: "→", label: "" },
            { icon: "🎨", label: "Stable Diffusionで生成" },
            { icon: "→", label: "" },
            { icon: "✨", label: "キャラクター画像完成" },
          ].map((step, i) =>
            step.label === "" ? (
              <span key={i} className="text-gray-700">{step.icon}</span>
            ) : (
              <span key={i} className="flex items-center gap-1">
                {step.icon} {step.label}
              </span>
            )
          )}
        </motion.div>
      </main>
    </div>
  );
}
