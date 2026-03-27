"""
Stable Diffusionパイプライン管理
モデルの初期化・管理・最適化を担当
"""
import torch
from diffusers import (
    StableDiffusionPipeline,
    DPMSolverMultistepScheduler,
    DDIMScheduler,
    EulerAncestralDiscreteScheduler,
)
from PIL import Image
from ml.diffusion.config import AVAILABLE_MODELS, DEFAULT_MODEL, GenerationConfig
import logging

logger = logging.getLogger(__name__)

SCHEDULERS = {
    "DPMSolverMultistep": DPMSolverMultistepScheduler,
    "DDIM": DDIMScheduler,
    "EulerAncestral": EulerAncestralDiscreteScheduler,
}


class CharacterPipeline:
    """キャラクター画像生成に最適化されたパイプラインラッパー"""

    def __init__(self, model_key: str = DEFAULT_MODEL, device: str = "cuda", cache_dir: str = "./models"):
        self.model_key = model_key
        self.device = device
        self.cache_dir = cache_dir
        self.pipe: StableDiffusionPipeline | None = None

        if model_key not in AVAILABLE_MODELS:
            raise ValueError(f"不明なモデルキー: {model_key}. 利用可能: {list(AVAILABLE_MODELS.keys())}")

        self.model_config = AVAILABLE_MODELS[model_key]

    def load(self, scheduler_name: str = "DPMSolverMultistep") -> "CharacterPipeline":
        """モデルをロードしてパイプラインを初期化する"""
        logger.info(f"モデルロード開始: {self.model_config.model_id}")

        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.pipe = StableDiffusionPipeline.from_pretrained(
            self.model_config.model_id,
            torch_dtype=dtype,
            cache_dir=self.cache_dir,
            safety_checker=None,
            requires_safety_checker=False,
        )

        scheduler_cls = SCHEDULERS.get(scheduler_name, DPMSolverMultistepScheduler)
        self.pipe.scheduler = scheduler_cls.from_config(self.pipe.scheduler.config)
        self.pipe = self.pipe.to(self.device)

        self._apply_optimizations()
        logger.info(f"モデルロード完了: {self.model_config.model_id} on {self.device}")
        return self

    def _apply_optimizations(self):
        """メモリ・速度最適化を適用"""
        if self.device == "cuda":
            self.pipe.enable_attention_slicing()
            try:
                self.pipe.enable_xformers_memory_efficient_attention()
                logger.info("xformers最適化を有効化")
            except Exception:
                logger.warning("xformers未インストール。標準のattention slicingを使用します")

    def generate(
        self,
        prompt: str,
        negative_prompt: str = "",
        config: GenerationConfig | None = None,
        seed: int | None = None,
    ) -> tuple[list[Image.Image], int]:
        """
        キャラクター画像を生成する。

        Returns:
            (生成画像リスト, 使用したseed) のタプル
        """
        if self.pipe is None:
            raise RuntimeError("パイプラインが未ロードです。load()を先に呼び出してください")

        cfg = config or GenerationConfig()
        actual_seed = seed if seed is not None else torch.randint(0, 2**32, (1,)).item()

        generator = torch.Generator(device=self.device).manual_seed(actual_seed)
        logger.info(f"生成開始 | seed={actual_seed} | steps={cfg.num_inference_steps}")

        result = self.pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=cfg.width,
            height=cfg.height,
            num_inference_steps=cfg.num_inference_steps,
            guidance_scale=cfg.guidance_scale,
            num_images_per_prompt=cfg.num_images,
            generator=generator,
        )

        logger.info("生成完了")
        return result.images, actual_seed

    def unload(self):
        """メモリ解放"""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("パイプラインをアンロードしました")
