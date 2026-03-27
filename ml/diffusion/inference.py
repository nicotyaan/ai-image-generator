"""
推論モジュール: バッチ処理・画像後処理を担当
"""
import io
import base64
from PIL import Image, ImageEnhance, ImageFilter
from ml.diffusion.pipeline import CharacterPipeline
from ml.diffusion.config import GenerationConfig
import logging

logger = logging.getLogger(__name__)


def upscale_image(image: Image.Image, scale: float = 2.0) -> Image.Image:
    """画像をランチョスフィルタでアップスケール"""
    new_width = int(image.width * scale)
    new_height = int(image.height * scale)
    return image.resize((new_width, new_height), Image.LANCZOS)


def enhance_image(image: Image.Image, sharpness: float = 1.2, color: float = 1.1) -> Image.Image:
    """シャープネスと彩度を微調整して画質を向上"""
    image = ImageEnhance.Sharpness(image).enhance(sharpness)
    image = ImageEnhance.Color(image).enhance(color)
    return image


def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
    """PIL ImageをBase64文字列に変換"""
    buffer = io.BytesIO()
    image.save(buffer, format=format)
    return base64.b64encode(buffer.getvalue()).decode()


def base64_to_image(b64_string: str) -> Image.Image:
    """Base64文字列をPIL Imageに変換"""
    image_bytes = base64.b64decode(b64_string)
    return Image.open(io.BytesIO(image_bytes))


class InferenceRunner:
    """
    推論パイプラインの実行クラス。
    単一画像生成・バッチ生成・後処理を管理する。
    """

    def __init__(self, pipeline: CharacterPipeline):
        self.pipeline = pipeline

    def run_single(
        self,
        prompt: str,
        negative_prompt: str = "",
        config: GenerationConfig | None = None,
        seed: int | None = None,
        post_process: bool = True,
    ) -> tuple[Image.Image, int]:
        """単一画像を生成し、後処理を適用して返す"""
        images, used_seed = self.pipeline.generate(
            prompt=prompt,
            negative_prompt=negative_prompt,
            config=config,
            seed=seed,
        )
        image = images[0]

        if post_process:
            image = enhance_image(image)

        return image, used_seed

    def run_batch(
        self,
        prompts: list[str],
        negative_prompt: str = "",
        config: GenerationConfig | None = None,
        post_process: bool = True,
    ) -> list[tuple[Image.Image, int]]:
        """複数プロンプトをバッチ処理する"""
        results = []
        for i, prompt in enumerate(prompts):
            logger.info(f"バッチ処理 {i+1}/{len(prompts)}")
            image, seed = self.run_single(
                prompt=prompt,
                negative_prompt=negative_prompt,
                config=config,
                post_process=post_process,
            )
            results.append((image, seed))
        return results
