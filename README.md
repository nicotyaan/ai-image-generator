# AI Character Generator

LLM + Stable Diffusion を連携させたテキスト→キャラクター画像生成Webアプリです。

## アーキテクチャ

```
日本語テキスト
    ↓
[LLM (GPT-4o-mini)]  ←  プロンプトエンジニアリング
    ↓ 英語SDプロンプト
[Stable Diffusion]   ←  anything-v4.0 (アニメ特化)
    ↓
キャラクター画像
```

## 機能

- 日本語・英語でキャラクターを説明 → 高品質な画像を生成
- 5種類のスタイル: アニメ / リアル / ファンタジー / サイバーパンク / ちびキャラ
- LLMによる自動プロンプト強化
- 生成履歴の保存・閲覧
- 詳細設定: 解像度・ステップ数・ガイダンス・シード値

## セットアップ

### 前提条件
- Python 3.11+
- Node.js 20+
- NVIDIA GPU (ローカル生成時) または Stability AI APIキー

### 1. 環境設定

```bash
cp .env .env.local
```

`.env` を編集して APIキーを設定:
- `OPENAI_API_KEY`: プロンプト強化に使用 (未設定でも動作)
- `DIFFUSION_BACKEND`: `local`(GPU必要) または `stability_api`

### 2. バックエンドの起動

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. モデルのダウンロード（ローカル生成の場合）

```bash
python scripts/download_model.py --model anything-v4
```

### 4. フロントエンドの起動

```bash
cd frontend
npm install
npm run dev
```

ブラウザで http://localhost:3000 を開く。

### Docker Composeで起動

```bash
docker-compose up -d
```

## コマンドラインからの直接生成

```bash
python scripts/run_inference.py --prompt "銀髪の魔法少女" --style anime --output ./output
```

## プロジェクト構造

```
ai-image-generator/
├── backend/          # FastAPI サーバー
│   └── app/
│       ├── services/ # LLM・Diffusion・Storage サービス
│       ├── api/      # APIルーティング
│       └── models/   # DBモデル
├── frontend/         # Next.js フロントエンド
├── ml/               # MLパイプライン (スタンドアロン利用可)
│   ├── diffusion/    # Stable Diffusionパイプライン
│   └── llm/          # プロンプトエンジニアリング
└── scripts/          # バッチ処理・ユーティリティ
```

## 対応モデル

| キー | モデル | 特徴 |
|------|--------|------|
| `anything-v4` | andite/anything-v4.0 | アニメ汎用 (デフォルト) |
| `counterfeit-v3` | gsdf/Counterfeit-V3.0 | 美麗アニメキャラ |
| `dreamshaper` | Lykon/dreamshaper-8 | リアル・アニメ両対応 |
| `realistic-vision` | SG161222/Realistic_Vision_V5.1 | フォトリアル |
