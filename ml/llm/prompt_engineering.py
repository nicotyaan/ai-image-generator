"""
LLMプロンプトエンジニアリングモジュール
日本語キャラクター説明 → 高品質Stable Diffusionプロンプトへの変換ロジック
"""
from dataclasses import dataclass


# ===== スタイル別プロンプト構成要素 =====

STYLE_PRESETS = {
    "anime": {
        "positive": "anime style, manga art, cel shading, vibrant colors, clean lineart, 2D illustration",
        "negative": "3d render, photorealistic, western art style",
    },
    "realistic": {
        "positive": "photorealistic, hyperrealistic, 8k uhd, dslr, high resolution, film grain",
        "negative": "anime, cartoon, illustration, drawing, painting",
    },
    "fantasy": {
        "positive": "fantasy art, magical atmosphere, ethereal glow, painterly, concept art, artstation",
        "negative": "modern setting, sci-fi, photorealistic",
    },
    "cyberpunk": {
        "positive": "cyberpunk, neon lights, futuristic cityscape, holographic displays, rain-soaked streets",
        "negative": "medieval, fantasy, rural setting",
    },
    "chibi": {
        "positive": "chibi style, super deformed, Q版, cute, pastel colors, rounded shapes, big sparkly eyes",
        "negative": "realistic proportions, serious expression",
    },
}

# キャラクター要素のタグマッピング（日本語ヒントから英語タグへ）
CHARACTER_TAGS = {
    # 髪色
    "金髪": "blonde hair", "銀髪": "silver hair", "黒髪": "black hair",
    "茶髪": "brown hair", "赤髪": "red hair", "青髪": "blue hair",
    "ピンク髪": "pink hair", "紫髪": "purple hair", "白髪": "white hair",
    # 髪型
    "ツインテール": "twintails", "ポニーテール": "ponytail", "ショートヘア": "short hair",
    "ロングヘア": "long hair", "ボブ": "bob cut", "お団子": "hair bun",
    # 目
    "青い目": "blue eyes", "赤い目": "red eyes", "緑の目": "green eyes",
    "金色の目": "golden eyes", "紫の目": "purple eyes",
    # 服装
    "制服": "school uniform", "和服": "kimono", "メイド服": "maid uniform",
    "魔法少女": "magical girl outfit", "騎士": "knight armor", "魔法使い": "mage robe",
    # 表情
    "笑顔": "smile, happy expression", "真剣": "serious expression",
    "照れ顔": "blush, embarrassed", "怒り": "angry expression",
}

QUALITY_TAGS_POSITIVE = "masterpiece, best quality, ultra-detailed, highres, sharp focus"
QUALITY_TAGS_NEGATIVE = (
    "lowres, bad anatomy, bad hands, text, error, missing fingers, extra digit, "
    "fewer digits, cropped, worst quality, low quality, normal quality, jpeg artifacts, "
    "signature, watermark, username, blurry, out of focus, ugly, duplicate, "
    "morbid, mutilated, extra limbs, mutated hands, poorly drawn hands, "
    "poorly drawn face, mutation, deformed, disfigured"
)


@dataclass
class PromptResult:
    positive: str
    negative: str
    tags_used: list[str]


def apply_character_tags(description: str) -> tuple[str, list[str]]:
    """日本語説明文から英語タグを抽出して変換する"""
    extracted_tags = []
    for jp_tag, en_tag in CHARACTER_TAGS.items():
        if jp_tag in description:
            extracted_tags.append(en_tag)
    return ", ".join(extracted_tags), extracted_tags


def build_prompt(
    description: str,
    style: str = "anime",
    subject: str = "1girl",
    extra_tags: list[str] | None = None,
) -> PromptResult:
    """
    キャラクター説明からStable Diffusionプロンプトを構築する。

    Args:
        description: キャラクターの説明（日本語または英語）
        style: スタイルプリセット名
        subject: 主語タグ (1girl, 1boy, etc.)
        extra_tags: 追加する任意のタグ

    Returns:
        PromptResult (positive/negative prompt とタグリスト)
    """
    style_preset = STYLE_PRESETS.get(style, STYLE_PRESETS["anime"])
    character_tags, used_tags = apply_character_tags(description)

    parts_positive = [
        QUALITY_TAGS_POSITIVE,
        subject,
        "solo",
        character_tags,
        description if description.isascii() else "",  # 英語部分のみ直接使用
        style_preset["positive"],
        "looking at viewer",
    ]
    if extra_tags:
        parts_positive.extend(extra_tags)

    positive = ", ".join(p for p in parts_positive if p.strip())
    negative = f"{QUALITY_TAGS_NEGATIVE}, {style_preset['negative']}"

    return PromptResult(positive=positive, negative=negative, tags_used=used_tags)


def build_llm_system_prompt() -> str:
    """OpenAI APIに渡すシステムプロンプトを生成する"""
    tag_examples = "\n".join(
        f"  - 「{jp}」→ {en}" for jp, en in list(CHARACTER_TAGS.items())[:10]
    )
    return f"""あなたはStable Diffusionの画像生成プロンプトエキスパートです。
ユーザーが日本語でアニメ・イラスト風のキャラクターを説明すると、
それを高品質な英語のStable Diffusionプロンプト（カンマ区切りのタグ形式）に変換します。

変換ルール:
1. 出力は英語のカンマ区切りタグのみ（日本語・説明文は含めない）
2. 必ず含めるべき要素: 人物タグ(1girl/1boy), 髪色, 目の色, 服装, 表情, ポーズ, 背景
3. アニメ・イラスト向けの専門タグを積極的に使用する
4. 50〜100語以内に収める

日本語タグ変換例:
{tag_examples}

出力例:
1girl, solo, long blonde hair, blue eyes, school uniform, smile, cherry blossoms background, spring"""
