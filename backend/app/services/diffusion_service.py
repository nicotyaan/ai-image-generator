"""
Diffusionサービス: ローカルモデルまたはStability AI APIで画像生成
"""
import io
import base64
import random
import httpx
from PIL import Image
from app.core.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class DiffusionService:
    def __init__(self):
        self._pipeline = None

    def _load_local_pipeline(self):
        """ローカルのStable Diffusionパイプラインを遅延ロード"""
        if self._pipeline is not None:
            return self._pipeline

        try:
            import torch
            from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

            logger.info(f"モデルをロード中: {settings.LOCAL_MODEL_ID}")
            pipe = StableDiffusionPipeline.from_pretrained(
                settings.LOCAL_MODEL_ID,
                torch_dtype=torch.float16 if settings.DEVICE == "cuda" else torch.float32,
                cache_dir=settings.MODEL_CACHE_DIR,
                safety_checker=None,
                requires_safety_checker=False,
            )
            pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
            pipe = pipe.to(settings.DEVICE)

            if settings.DEVICE == "cuda":
                pipe.enable_attention_slicing()
                try:
                    pipe.enable_xformers_memory_efficient_attention()
                except Exception:
                    pass

            self._pipeline = pipe
            logger.info("ローカルモデルのロード完了")
            return self._pipeline

        except ImportError as e:
            raise RuntimeError(f"diffusersライブラリが必要です: {e}")

    async def generate(
        self,
        prompt: str,
        negative_prompt: str,
        width: int = 512,
        height: int = 512,
        steps: int = 20,
        guidance_scale: float = 7.5,
        seed: int | None = None,
    ) -> tuple[Image.Image, int]:
        """
        プロンプトから画像を生成する。

        Returns:
            (PIL Image, 使用されたseed) のタプル
        """
        actual_seed = seed if seed is not None else random.randint(0, 2**32 - 1)

        if settings.DIFFUSION_BACKEND == "stability_api":
            return await self._generate_stability_api(
                prompt, negative_prompt, width, height, steps, guidance_scale, actual_seed
            )
        else:
            return await self._generate_local(
                prompt, negative_prompt, width, height, steps, guidance_scale, actual_seed
            )

    async def _generate_local(
        self,
        prompt: str,
        negative_prompt: str,
        width: int,
        height: int,
        steps: int,
        guidance_scale: float,
        seed: int,
    ) -> tuple[Image.Image, int]:
        import asyncio
        import torch

        logger.info(f"ローカル生成開始 | seed={seed} | steps={steps}")
        pipeline = self._load_local_pipeline()

        generator = torch.Generator(device=settings.DEVICE).manual_seed(seed)

        # CPU負荷が高いので別スレッドで実行
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=steps,
                guidance_scale=guidance_scale,
                generator=generator,
            ),
        )

        image = result.images[0]
        logger.info("ローカル生成完了")
        return image, seed

    async def _generate_stability_api(
        self,
        prompt: str,
        negative_prompt: str,
        width: int,
        height: int,
        steps: int,
        guidance_scale: float,
        seed: int,
    ) -> tuple[Image.Image, int]:
        """Stability AI REST APIを使用して画像を生成"""
        logger.info(f"Stability AI API生成開始 | seed={seed}")

        url = f"{settings.STABILITY_API_HOST}/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {settings.STABILITY_API_KEY}",
        }
        payload = {
            "text_prompts": [
                {"text": prompt, "weight": 1.0},
                {"text": negative_prompt, "weight": -1.0},
            ],
            "cfg_scale": guidance_scale,
            "width": width,
            "height": height,
            "steps": steps,
            "seed": seed,
            "samples": 1,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()

        data = response.json()
        image_b64 = data["artifacts"][0]["base64"]
        actual_seed = data["artifacts"][0].get("seed", seed)

        image_bytes = base64.b64decode(image_b64)
        image = Image.open(io.BytesIO(image_bytes))
        logger.info("Stability AI生成完了")
        return image, actual_seed


diffusion_service = DiffusionService()
