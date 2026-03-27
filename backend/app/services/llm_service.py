"""
LLMサービス: 日本語キャラクター説明 → 高品質Stable Diffusionプロンプトへ変換
"""
from openai import AsyncOpenAI
from app.core.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

STYLE_MODIFIERS = {
    "anime": "anime style, manga art style, cel shading, vibrant colors, clean lineart",
    "realistic": "photorealistic, hyperrealistic, 8k uhd, detailed skin texture, cinematic lighting",
    "fantasy": "fantasy art, magical atmosphere, ethereal glow, painterly style, epic fantasy",
    "cyberpunk": "cyberpunk, neon lights, futuristic, dystopian cityscape, holographic",
    "chibi": "chibi style, super deformed, cute, pastel colors, big eyes",
}

QUALITY_TAGS = "masterpiece, best quality, ultra-detailed, highres"

NEGATIVE_PROMPT_BASE = (
    "lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, "
    "fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, "
    "signature, watermark, username, blurry, out of focus, ugly, duplicate, morbid, "
    "mutilated, extra limbs, mutated hands, poorly drawn hands, poorly drawn face, mutation"
)

SYSTEM_PROMPT = """あなたはStable Diffusionの画像生成プロンプトエキスパートです。
ユーザーが日本語でキャラクターを説明すると、それを高品質な英語のStable Diffusionプロンプトに変換します。

ルール:
1. 必ず英語のカンマ区切りタグ形式で出力する
2. 外見（髪色、目の色、服装）、表情、ポーズ、背景を含める
3. アニメ・イラスト向けの専門タグを使用する (e.g., 1girl, solo, looking at viewer)
4. 出力はプロンプトのみ（説明文は不要）
5. 50〜100語程度に収める"""


class LLMService:
    def __init__(self):
        self._client: AsyncOpenAI | None = None

    @property
    def client(self) -> AsyncOpenAI:
        if self._client is None:
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    async def enhance_prompt(self, user_prompt: str, style: str) -> tuple[str, str]:
        """
        ユーザーの日本語プロンプトを強化されたSD用英語プロンプトに変換する。

        Returns:
            (enhanced_prompt, negative_prompt) のタプル
        """
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI APIキーが未設定のため、テンプレートベースの変換を使用します")
            return self._template_enhance(user_prompt, style)

        try:
            style_hint = STYLE_MODIFIERS.get(style, STYLE_MODIFIERS["anime"])
            user_message = f"""
キャラクター説明: {user_prompt}
スタイル: {style} ({style_hint})

上記のキャラクターのStable Diffusionプロンプトを生成してください。
"""
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=300,
                temperature=0.7,
            )

            enhanced = response.choices[0].message.content.strip()
            full_prompt = f"{QUALITY_TAGS}, {enhanced}, {style_hint}"
            logger.info(f"LLMによるプロンプト強化完了: {full_prompt[:80]}...")
            return full_prompt, NEGATIVE_PROMPT_BASE

        except Exception as e:
            logger.error(f"LLM API呼び出しエラー: {e}。テンプレートにフォールバックします。")
            return self._template_enhance(user_prompt, style)

    def _template_enhance(self, user_prompt: str, style: str) -> tuple[str, str]:
        """OpenAI APIなしのフォールバック: 基本的なプロンプトテンプレート"""
        style_tags = STYLE_MODIFIERS.get(style, STYLE_MODIFIERS["anime"])
        enhanced = (
            f"{QUALITY_TAGS}, 1girl, solo, {user_prompt}, {style_tags}, "
            f"looking at viewer, simple background, white background"
        )
        return enhanced, NEGATIVE_PROMPT_BASE


llm_service = LLMService()
