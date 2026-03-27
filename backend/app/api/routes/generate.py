from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.image import GenerateRequest, GenerateResponse
from app.services.llm_service import llm_service
from app.services.diffusion_service import diffusion_service
from app.services.storage_service import storage_service
from app.db.session import get_db
from app.db.crud import create_generation
from app.api.deps import get_optional_user
from app.models.user import User
from app.utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)


@router.post("/generate", response_model=GenerateResponse, status_code=status.HTTP_201_CREATED)
async def generate_image(
    request: GenerateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    """
    テキストからキャラクター画像を生成するメインエンドポイント。

    1. LLMで日本語プロンプトを高品質な英語SDプロンプトに変換
    2. Stable Diffusionで画像を生成
    3. 画像を保存してURLを返す
    """
    try:
        logger.info(f"画像生成リクエスト: '{request.prompt}' (style={request.style})")

        # Step 1: LLMによるプロンプト強化
        enhanced_prompt, negative_prompt = await llm_service.enhance_prompt(
            request.prompt, request.style
        )
        logger.info(f"強化後プロンプト: {enhanced_prompt[:80]}...")

        # Step 2: Stable Diffusionで画像生成
        image, used_seed = await diffusion_service.generate(
            prompt=enhanced_prompt,
            negative_prompt=negative_prompt,
            width=request.width,
            height=request.height,
            steps=request.steps,
            guidance_scale=request.guidance_scale,
            seed=request.seed,
        )

        # Step 3: 画像を保存
        image_url = await storage_service.save_image(image)

        # Step 4: DBに記録
        user_id = current_user.id if current_user else None
        generation = await create_generation(
            db=db,
            user_id=user_id,
            original_prompt=request.prompt,
            enhanced_prompt=enhanced_prompt,
            negative_prompt=negative_prompt,
            style=request.style,
            image_url=image_url,
            width=request.width,
            height=request.height,
            steps=request.steps,
            guidance_scale=request.guidance_scale,
            seed=used_seed,
        )

        logger.info(f"画像生成完了: id={generation.id}, url={image_url}")
        return generation

    except Exception as e:
        logger.error(f"画像生成エラー: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"画像生成中にエラーが発生しました: {str(e)}",
        )
