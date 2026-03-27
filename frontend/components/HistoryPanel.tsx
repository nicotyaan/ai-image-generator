"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Clock, RefreshCw } from "lucide-react";
import { getRecentHistory, HistoryItem, getImageUrl } from "@/utils/api";

interface Props {
  refreshTrigger?: number;
  onSelect?: (item: HistoryItem) => void;
}

export default function HistoryPanel({ refreshTrigger, onSelect }: Props) {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(false);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await getRecentHistory(20);
      setItems(data);
    } catch {
      // 履歴取得失敗は静かに無視
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [refreshTrigger]);

  const STYLE_LABELS: Record<string, string> = {
    anime: "アニメ",
    realistic: "リアル",
    fantasy: "ファンタジー",
    cyberpunk: "サイバーパンク",
    chibi: "ちびキャラ",
  };

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2 text-gray-300">
          <Clock size={16} />
          <span className="text-sm font-semibold">生成履歴</span>
        </div>
        <button
          onClick={loadHistory}
          disabled={loading}
          className="p-1.5 text-gray-500 hover:text-gray-300 transition-colors disabled:opacity-50"
        >
          <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
        </button>
      </div>

      {items.length === 0 ? (
        <div className="flex-1 flex items-center justify-center text-gray-600 text-sm">
          まだ生成履歴がありません
        </div>
      ) : (
        <div className="flex-1 overflow-y-auto space-y-2 pr-1 scrollbar-thin scrollbar-thumb-gray-700">
          {items.map((item, i) => (
            <motion.button
              key={item.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.03 }}
              onClick={() => onSelect?.(item)}
              className="w-full flex gap-3 p-2 bg-gray-800/40 hover:bg-gray-800/80 border border-gray-700/50 rounded-xl transition-colors text-left group"
            >
              <div className="w-14 h-14 flex-shrink-0 rounded-lg overflow-hidden bg-gray-700">
                <img
                  src={getImageUrl(item.image_url)}
                  alt={item.original_prompt}
                  className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-200"
                  onError={(e) => {
                    (e.target as HTMLImageElement).style.display = "none";
                  }}
                />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-xs text-white truncate font-medium">{item.original_prompt}</p>
                <p className="text-xs text-gray-500 mt-0.5">
                  {STYLE_LABELS[item.style] || item.style} · {item.width}×{item.height}
                </p>
                <p className="text-xs text-gray-600 mt-0.5">
                  {new Date(item.created_at).toLocaleDateString("ja-JP", {
                    month: "short",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })}
                </p>
              </div>
            </motion.button>
          ))}
        </div>
      )}
    </div>
  );
}
