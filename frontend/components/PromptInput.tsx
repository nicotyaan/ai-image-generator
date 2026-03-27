"use client";

import { useState } from "react";
import { Sparkles, Shuffle, ChevronDown, ChevronUp } from "lucide-react";
import { GenerateRequest } from "@/utils/api";

const STYLES = [
  { id: "anime", label: "アニメ", emoji: "🎨" },
  { id: "realistic", label: "リアル", emoji: "📸" },
  { id: "fantasy", label: "ファンタジー", emoji: "✨" },
  { id: "cyberpunk", label: "サイバーパンク", emoji: "🤖" },
  { id: "chibi", label: "ちびキャラ", emoji: "🌟" },
] as const;

const PROMPT_EXAMPLES = [
  "銀色の長い髪と赤い瞳を持つ神秘的な魔法少女",
  "黒い鎧を纏った青い炎を操る騎士",
  "猫耳のついたピンク髪のカフェ店員",
  "緑の目を持つエルフの弓使い、森の中",
  "金髪ツインテールの活発な女子高生",
];

interface Props {
  onGenerate: (req: GenerateRequest) => void;
  isLoading: boolean;
}

export default function PromptInput({ onGenerate, isLoading }: Props) {
  const [prompt, setPrompt] = useState("");
  const [style, setStyle] = useState<GenerateRequest["style"]>("anime");
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [width, setWidth] = useState(512);
  const [height, setHeight] = useState(512);
  const [steps, setSteps] = useState(20);
  const [guidance, setGuidance] = useState(7.5);
  const [seed, setSeed] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim() || isLoading) return;
    onGenerate({
      prompt: prompt.trim(),
      style,
      width,
      height,
      steps,
      guidance_scale: guidance,
      seed: seed ? parseInt(seed) : null,
    });
  };

  const randomExample = () => {
    const example = PROMPT_EXAMPLES[Math.floor(Math.random() * PROMPT_EXAMPLES.length)];
    setPrompt(example);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* プロンプト入力 */}
      <div className="space-y-2">
        <label className="block text-sm font-semibold text-gray-300">
          キャラクターの説明
        </label>
        <div className="relative">
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="例: 銀色の長い髪と赤い瞳を持つ神秘的な魔法少女、夜の星空の下..."
            className="w-full h-28 px-4 py-3 bg-gray-800/60 border border-gray-700 rounded-xl text-white placeholder-gray-500 resize-none focus:outline-none focus:border-purple-500 focus:ring-1 focus:ring-purple-500 transition-colors text-sm"
            disabled={isLoading}
          />
          <button
            type="button"
            onClick={randomExample}
            className="absolute bottom-3 right-3 p-1.5 text-gray-400 hover:text-purple-400 transition-colors"
            title="ランダムな例文を挿入"
          >
            <Shuffle size={16} />
          </button>
        </div>
        <p className="text-xs text-gray-500">
          日本語・英語どちらでも入力できます。LLMが高品質なプロンプトに変換します。
        </p>
      </div>

      {/* スタイル選択 */}
      <div className="space-y-2">
        <label className="block text-sm font-semibold text-gray-300">スタイル</label>
        <div className="grid grid-cols-5 gap-2">
          {STYLES.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => setStyle(s.id)}
              className={`py-2 px-1 rounded-lg text-xs font-medium transition-all border ${
                style === s.id
                  ? "bg-purple-600 border-purple-500 text-white shadow-lg shadow-purple-500/20"
                  : "bg-gray-800/60 border-gray-700 text-gray-400 hover:border-gray-500"
              }`}
            >
              <div className="text-lg mb-0.5">{s.emoji}</div>
              {s.label}
            </button>
          ))}
        </div>
      </div>

      {/* 詳細設定 */}
      <div>
        <button
          type="button"
          onClick={() => setShowAdvanced(!showAdvanced)}
          className="flex items-center gap-1.5 text-sm text-gray-400 hover:text-gray-200 transition-colors"
        >
          {showAdvanced ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          詳細設定
        </button>

        {showAdvanced && (
          <div className="mt-3 space-y-3 p-4 bg-gray-800/40 rounded-xl border border-gray-700">
            <div className="grid grid-cols-2 gap-3">
              <SliderField
                label={`幅: ${width}px`}
                value={width}
                min={256} max={1024} step={64}
                onChange={setWidth}
              />
              <SliderField
                label={`高さ: ${height}px`}
                value={height}
                min={256} max={1024} step={64}
                onChange={setHeight}
              />
            </div>
            <SliderField
              label={`ステップ数: ${steps}`}
              value={steps}
              min={10} max={50} step={5}
              onChange={setSteps}
            />
            <SliderField
              label={`ガイダンス: ${guidance.toFixed(1)}`}
              value={guidance}
              min={1} max={20} step={0.5}
              onChange={setGuidance}
            />
            <div>
              <label className="block text-xs text-gray-400 mb-1">シード値（空欄でランダム）</label>
              <input
                type="number"
                value={seed}
                onChange={(e) => setSeed(e.target.value)}
                placeholder="例: 42"
                className="w-full px-3 py-1.5 bg-gray-900/60 border border-gray-600 rounded-lg text-sm text-white placeholder-gray-600 focus:outline-none focus:border-purple-500"
              />
            </div>
          </div>
        )}
      </div>

      {/* 生成ボタン */}
      <button
        type="submit"
        disabled={!prompt.trim() || isLoading}
        className="w-full py-3.5 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 disabled:from-gray-700 disabled:to-gray-700 disabled:cursor-not-allowed text-white font-semibold rounded-xl transition-all duration-200 flex items-center justify-center gap-2 shadow-lg shadow-purple-500/20"
      >
        <Sparkles size={18} />
        {isLoading ? "生成中..." : "画像を生成"}
      </button>
    </form>
  );
}

function SliderField({
  label,
  value,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
}) {
  return (
    <div>
      <label className="block text-xs text-gray-400 mb-1">{label}</label>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full accent-purple-500"
      />
    </div>
  );
}
