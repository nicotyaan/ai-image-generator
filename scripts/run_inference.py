"""
スタンドアローン推論スクリプト
APIサーバーなしで直接画像生成する場合に使用。
使用方法: python scripts/run_inference.py --prompt "青い目の魔法少女" --style anime
"""
import argparse
import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    parser = argparse.ArgumentParser(description="テキストからキャラクター画像を生成")
    parser.add_argument("--prompt", required=True, help="キャラクターの説明（日本語可）")
    parser.add_argument("--style", default="anime", choices=["anime", "realistic", "fantasy", "cyberpunk", "chibi"])
    parser.add_argument("--model", default="anything-v4", help="使用するモデルキー")
    parser.add_argument("--width", type=int, default=512)
    parser.add_argument("--height", type=int, default=512)
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--guidance", type=float, default=7.5)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--output", default="./output", help="出力ディレクトリ")
    parser.add_argument("--use-llm", action="store_true", help="LLMでプロンプトを強化する（OPENAI_API_KEY必要）")
    parser.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    args = parser.parse_args()

    os.makedirs(args.output, exist_ok=True)

    # プロンプト強化
    if args.use_llm:
        from ml.llm.prompt_engineering import build_llm_system_prompt
        print("LLMによるプロンプト強化を使用します（APIキーが必要です）")

    from ml.llm.prompt_engineering import build_prompt
    prompt_result = build_prompt(args.prompt, style=args.style)

    print(f"元のプロンプト: {args.prompt}")
    print(f"強化後プロンプト: {prompt_result.positive}")
    print(f"ネガティブプロンプト: {prompt_result.negative[:80]}...")

    # モデルロードと生成
    from ml.diffusion.pipeline import CharacterPipeline
    from ml.diffusion.inference import InferenceRunner
    from ml.diffusion.config import GenerationConfig

    pipeline = CharacterPipeline(model_key=args.model, device=args.device).load()
    runner = InferenceRunner(pipeline)

    config = GenerationConfig(
        width=args.width,
        height=args.height,
        num_inference_steps=args.steps,
        guidance_scale=args.guidance,
    )

    print("生成中...")
    image, used_seed = runner.run_single(
        prompt=prompt_result.positive,
        negative_prompt=prompt_result.negative,
        config=config,
        seed=args.seed,
    )

    output_path = Path(args.output) / f"output_seed{used_seed}.png"
    image.save(output_path)
    print(f"保存完了: {output_path}")
    print(f"使用seed: {used_seed}")

    pipeline.unload()


if __name__ == "__main__":
    main()
