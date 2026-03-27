"""
Stable Diffusionモデル設定
キャラクター生成に特化したモデルとパラメータを定義
"""
from dataclasses import dataclass, field


@dataclass
class ModelConfig:
    model_id: str
    description: str
    recommended_steps: int = 20
    recommended_guidance: float = 7.5
    supports_nsfw: bool = False


# 利用可能なモデル一覧 (キャラクター・アニメ向け)
AVAILABLE_MODELS: dict[str, ModelConfig] = {
    "anything-v4": ModelConfig(
        model_id="andite/anything-v4.0",
        description="高品質アニメスタイル汎用モデル",
        recommended_steps=20,
        recommended_guidance=7.0,
    ),
    "counterfeit-v3": ModelConfig(
        model_id="gsdf/Counterfeit-V3.0",
        description="美麗なアニメキャラクター特化",
        recommended_steps=25,
        recommended_guidance=7.5,
    ),
    "dreamshaper": ModelConfig(
        model_id="Lykon/dreamshaper-8",
        description="リアル・アニメ両対応の汎用モデル",
        recommended_steps=30,
        recommended_guidance=8.0,
    ),
    "realistic-vision": ModelConfig(
        model_id="SG161222/Realistic_Vision_V5.1_noVAE",
        description="フォトリアリスティックモデル",
        recommended_steps=25,
        recommended_guidance=7.0,
    ),
}

DEFAULT_MODEL = "anything-v4"


@dataclass
class GenerationConfig:
    width: int = 512
    height: int = 512
    num_inference_steps: int = 20
    guidance_scale: float = 7.5
    num_images: int = 1
    scheduler: str = "DPMSolverMultistep"  # or "DDIM", "Euler", "EulerAncestral"
    clip_skip: int = 2  # アニメモデルでよく使われる


# スタイル別推奨解像度
STYLE_RESOLUTIONS: dict[str, tuple[int, int]] = {
    "portrait": (512, 768),
    "landscape": (768, 512),
    "square": (512, 512),
    "hd_portrait": (768, 1024),
    "hd_square": (768, 768),
}
