"""
モデルダウンロードスクリプト
使用方法: python scripts/download_model.py --model anything-v4
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ml.diffusion.config import AVAILABLE_MODELS, DEFAULT_MODEL


def download_model(model_key: str, cache_dir: str = "./models"):
    from diffusers import StableDiffusionPipeline
    import torch

    if model_key not in AVAILABLE_MODELS:
        print(f"エラー: 不明なモデルキー '{model_key}'")
        print(f"利用可能なモデル: {list(AVAILABLE_MODELS.keys())}")
        sys.exit(1)

    config = AVAILABLE_MODELS[model_key]
    print(f"モデルをダウンロード中: {config.model_id}")
    print(f"説明: {config.description}")
    print(f"キャッシュディレクトリ: {cache_dir}")

    os.makedirs(cache_dir, exist_ok=True)

    pipe = StableDiffusionPipeline.from_pretrained(
        config.model_id,
        torch_dtype=torch.float16,
        cache_dir=cache_dir,
        safety_checker=None,
    )
    print(f"ダウンロード完了: {config.model_id}")
    del pipe


def main():
    parser = argparse.ArgumentParser(description="Stable Diffusionモデルをダウンロード")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"モデルキー (デフォルト: {DEFAULT_MODEL})")
    parser.add_argument("--cache-dir", default="./models", help="モデルキャッシュディレクトリ")
    parser.add_argument("--list", action="store_true", help="利用可能なモデルを一覧表示")
    args = parser.parse_args()

    if args.list:
        print("利用可能なモデル:")
        for key, config in AVAILABLE_MODELS.items():
            print(f"  {key}: {config.description}")
            print(f"    HuggingFace ID: {config.model_id}")
        return

    download_model(args.model, args.cache_dir)


if __name__ == "__main__":
    main()
