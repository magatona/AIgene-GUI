#!/usr/bin/env python3
"""Affiliate recommendation utilities for AIgene flows."""

from __future__ import annotations

import logging
import os
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import quote

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# 設定可能なパラメータ
CONFIG = {
  'history_length': 50,        # 履歴保持数
  'popular_ratio': 0.4,        # 人気商品の比率
  'niche_ratio': 0.2,          # ニッチ商品の比率
  'brand_diversity': True,     # ブランド分散を強制
  'price_diversity': True,     # 価格帯分散を強制
  'amazon_tag': 'diza36900-22', # アソシエイトタグ
  'rakuten_affiliate_id': '',  # 楽天アフィリエイトID
  'history_file': 'product_history.json', # 商品履歴ファイル
  'affiliate_providers': ['amazon', 'rakuten', 'a8', 'direct'], # 使用するアフィリエイトプロバイダー
  'default_provider': 'amazon', # デフォルトプロバイダー
  'special_offers_path': os.getenv('SPECIAL_OFFERS_PATH') or os.getenv('A8_OFFERS_PATH', 'data/affiliate/a8_offers.json'),
}

BASE_DIR = Path(__file__).resolve().parents[2]
_SPECIAL_OFFERS_CACHE: Optional[List["AffiliateProduct"]] = None

# ブログ種別ごとの優先案件（フォールバック用）
BLOG_TYPE_DEFAULT_OFFERS: Dict[str, List[str]] = {
    "ai": [
        "議事録作成の手間を大幅削減するAI文字起こしツール Notta",
        "Languise AI翻訳・校正・要約ツール",
        "Aiarty Image Enhancer 画像高画質化AIツール",
    ],
    "gaming": [
        "PLAUD NOTE AIボイスレコーダー",
        "RingConn AIスマートリング",
    ],
    "lifestyle": [
        "RingConn AIスマートリング",
        "Sunday Nine オンラインAI恋活・婚活",
        "1日15分で学べるAI英語レッスン Gymglish",
    ],
}

@dataclass(frozen=True)
class AffiliateProduct:
    name: str
    search_query: str
    blog_types: List[str]
    match_keywords: List[str]
    blurb: str
    bullets: List[str]
    image_title: str
    image_prompt: str
    preferred_provider: str = "amazon"  # 商品に最適なアフィリエイトプロバイダー
    direct_link: Optional[str] = None   # プロバイダー固有のダイレクトリンク（特別案件など）
    call_to_action: Optional[str] = None  # 推奨CTAテキスト
    tags: List[str] = field(default_factory=list)  # 分類・タグ

    def matches(self, text: str, blog_type: str) -> int:
        """
        記事本文やタイトルに含まれるキーワードとのマッチ度をスコア化する。
        """
        if not text:
            return 0

        if blog_type not in self.blog_types and "all" not in self.blog_types:
            return 0

        base_text = text.lower()
        compact_text = base_text.replace(" ", "").replace("\n", "").replace("\u3000", "")

        score = 0
        for keyword in self.match_keywords:
            key = keyword.lower().strip()
            if not key:
                continue

            variants = {
                key,
                key.replace(" ", ""),
                key.replace("-", ""),
                key.replace("\u3000", ""),
            }

            for variant in variants:
                if not variant:
                    continue

                occurrences = base_text.count(variant)
                if not occurrences:
                    occurrences = compact_text.count(variant)

                if occurrences:
                    length_bonus = 3 if len(key) >= 10 else 2 if len(key) >= 6 else 1
                    score += occurrences * length_bonus
                    break

        return score


def _resolve_data_path(path_str: str) -> Path:
    """プロジェクトルートを基準にパスを解決する"""
    path = Path(path_str)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def _load_special_offers() -> List[AffiliateProduct]:
    """特別オファーデータをJSONから読み込む"""
    global _SPECIAL_OFFERS_CACHE
    if _SPECIAL_OFFERS_CACHE is not None:
        return _SPECIAL_OFFERS_CACHE

    offers_path = _resolve_data_path(CONFIG['special_offers_path'])
    if not offers_path.exists():
        logger.debug("特別オファーファイルが見つかりませんでした: %s", offers_path)
        _SPECIAL_OFFERS_CACHE = []
        return _SPECIAL_OFFERS_CACHE

    try:
        with offers_path.open(encoding='utf-8') as fh:
            data = json.load(fh)
    except Exception as exc:
        logger.warning("特別オファーファイルの読み込みに失敗しました: %s", exc)
        _SPECIAL_OFFERS_CACHE = []
        return _SPECIAL_OFFERS_CACHE

    raw_offers = []
    if isinstance(data, dict):
        raw_offers = data.get("offers", [])
    elif isinstance(data, list):
        raw_offers = data

    offers: List[AffiliateProduct] = []
    for entry in raw_offers:
        try:
            name = entry["name"]
            direct_link = entry.get("link") or entry.get("direct_link")
            search_query = entry.get("search_query") or name
            blog_types = entry.get("blog_types") or ["all"]
            keywords = entry.get("keywords") or entry.get("match_keywords") or []
            blurb = entry.get("blurb") or ""
            bullets = entry.get("bullets") or []
            image_title = entry.get("image_title") or name
            image_prompt = entry.get("image_prompt") or f"product photo of {name}"
            call_to_action = entry.get("cta") or entry.get("call_to_action")
            tags = entry.get("tags") or []

            offers.append(
                AffiliateProduct(
                    name=name,
                    search_query=search_query,
                    blog_types=blog_types,
                    match_keywords=keywords,
                    blurb=blurb,
                    bullets=bullets,
                    image_title=image_title,
                    image_prompt=image_prompt,
                    preferred_provider=entry.get("provider", "direct"),
                    direct_link=direct_link,
                    call_to_action=call_to_action,
                    tags=tags,
                )
            )
        except KeyError as exc:
            logger.debug("特別オファーに必要なキーが不足しています: %s | entry=%s", exc, entry)
            continue

    _SPECIAL_OFFERS_CACHE = offers
    logger.info("🟢 特別オファーを読み込みました: %d件 (%s)", len(offers), offers_path)
    return _SPECIAL_OFFERS_CACHE


def _is_special_offer_enabled(blog_type: str) -> bool:
    """特別オファー連携が有効か判定する"""
    if blog_type in {"note", "premium"}:
        return False
    flag = os.getenv('ENABLE_SPECIAL_OFFER')
    if flag is None:
        flag = os.getenv('ENABLE_A8_AFFILIATE', 'true')
    return flag.lower() in {'1', 'true', 'yes'}


def _select_special_offers(article_title: str, article_body: str, blog_type: str, limit: int = 2) -> List["AffiliateSelection"]:
    """記事内容から特別オファーをスコアリングして上位を抽出する"""
    if not _is_special_offer_enabled(blog_type):
        return []

    offers = _load_special_offers()
    if not offers:
        return []

    scored: List[tuple[int, AffiliateProduct]] = []
    for offer in offers:
        # ブログタイプが合致しない場合はスキップ
        if offer.blog_types and blog_type not in offer.blog_types and "all" not in offer.blog_types:
            continue

        body_score = offer.matches(article_body, blog_type)
        title_score = offer.matches(article_title, blog_type) * 2
        score = body_score + title_score

        if score <= 0:
            continue

        # CTAやタグで微調整
        if offer.call_to_action:
            score += 2
        if offer.tags:
            score += min(len(offer.tags), 3)

        scored.append((score, offer))

    if not scored:
        scored = []

    scored.sort(key=lambda item: item[0], reverse=True)

    selections: List["AffiliateSelection"] = []
    seen_names = set()
    for score, offer in scored:
        if offer.name in seen_names:
            continue
        link = offer.direct_link or _build_affiliate_link(offer.search_query, offer.preferred_provider, direct_link=offer.direct_link)
        selections.append(
            AffiliateSelection(
                product=offer,
                link_url=link,
                score=score,
            )
        )
        seen_names.add(offer.name)
        if len(selections) >= limit:
            break

    if selections:
        return selections

    # フォールバック: スコアリング対象が無かった場合でもブログタイプに適合する案件を返す
    fallback_candidates = [
        offer for offer in offers
        if offer.name not in seen_names
        and (blog_type in offer.blog_types or "all" in offer.blog_types)
    ]

    if not fallback_candidates:
        return []

    # ブログ種別ごとの優先順位を適用（存在すれば最優先で採用）
    priority_names = BLOG_TYPE_DEFAULT_OFFERS.get(blog_type, [])
    prioritized_offers: List[AffiliateProduct] = []
    for name in priority_names:
        match = next((offer for offer in fallback_candidates if offer.name == name), None)
        if match:
            prioritized_offers.append(match)

    added_names: set[str] = set()

    def fallback_score(offer: AffiliateProduct) -> tuple[int, int, str]:
        direct_bonus = 1 if offer.direct_link else 0
        tag_score = min(len(offer.tags), 5)
        return (direct_bonus, tag_score, offer.name.lower())

    ranked_candidates = sorted(fallback_candidates, key=fallback_score, reverse=True)

    fallback_selections: List["AffiliateSelection"] = []
    for offer in prioritized_offers + ranked_candidates:
        if offer.name in added_names:
            continue
        link = offer.direct_link or _build_affiliate_link(
            offer.search_query,
            offer.preferred_provider,
            direct_link=offer.direct_link,
        )
        fallback_selections.append(
            AffiliateSelection(
                product=offer,
                link_url=link,
                score=0,
            )
        )
        added_names.add(offer.name)
        if len(fallback_selections) >= limit:
            break

    if fallback_selections:
        logger.info("🌟 特別オファーのフォールバックを適用しました（%d件）", len(fallback_selections))

    return fallback_selections


AFFILIATE_PRODUCTS: List[AffiliateProduct] = [
    AffiliateProduct(
        name="NVIDIA RTX 5000 シリーズ GPU",
        search_query="NVIDIA RTX 5000 GPU",
        blog_types=["gaming", "ai"],
        match_keywords=[
            "rtx 5000", "rtx5000", "rtx 5090", "rtx5090", "rtx 5080", "rtx5080",
            "グラフィックボード", "グラボ", "gpu", "nvidia", "cuda", "tensor core", "dlss", "aiワークステーション",
        ],
        blurb="生成AIワークロードと4Kゲーミングを同時にこなすハイエンドGPU。PCIe Gen5対応で最新マシンに最適です。",
        bullets=[
            "Tensor Coreを活かしたAI推論が最大2倍高速化",
            "DLSS 3.5対応でレイトレーシングの画質を維持",
            "低遅延でのゲーム配信や動画編集に強い",
        ],
        image_title="NVIDIA RTX 5000 GPU リグ",
        image_prompt="cinematic studio photo of a high-end NVIDIA RTX 5000 series graphics card installed in an open PC case, neon cyan and purple lighting, sharp focus, professional product photography",
    ),
    AffiliateProduct(
        name="ASUS ROG Ally X 携帯ゲーミングPC",
        search_query="ASUS ROG Ally X",
        blog_types=["gaming"],
        match_keywords=[
            "rog ally", "ally x", "rog ally x", "携帯ゲーミング", "ハンドヘルドpc",
            "ポータブルpc", "携帯ゲーム機", "windows携帯", "ryzen z1", "steam deck対抗",
        ],
        blurb="最新Ryzen Z1 Extremeを搭載したハンドヘルド型。AI生成アセットを持ち歩いてチェックできます。",
        bullets=[
            "120Hz対応フルHDディスプレイで滑らかな表示",
            "最大24GBメモリで軽いAIタスクもこなせる",
            "軽量ボディで外出先ゲーム開発・検証に便利",
        ],
        image_title="ASUS ROG Ally X",
        image_prompt="high detail product shot of ASUS ROG Ally X handheld gaming PC on a desk with RGB lighting, futuristic background, cinematic lighting",
    ),
    AffiliateProduct(
        name="Anker PowerCore 24000 PD モバイルバッテリー",
        search_query="Anker PowerCore 24000 PD",
        blog_types=["gaming", "ai"],
        match_keywords=[
            "モバイルバッテリー", "携帯電源", "モバイル電源", "anker powercore", "powercore 24000",
            "pd充電", "pd 140w", "usb-c充電", "急速充電", "バッテリーパック",
        ],
        blurb="ハイワットPD出力に対応したモバイル電源。出先でのゲーミングノートやAI端末の動作検証に最適。",
        bullets=[
            "最大140W出力でGPUノートPCも急速充電",
            "USB-C×2 / USB-A×1 の3ポート構成",
            "パススルー充電対応でワークフローを中断しない",
        ],
        image_title="Anker PowerCore 24000 PD",
        image_prompt="styled product photo of a premium USB-C power bank with glowing edges on a workspace, tech aesthetic, professional lighting",
    ),
    AffiliateProduct(
        name="Practical Generative AI 実践ガイド",
        search_query="ジェネレーティブAI 実践",
        blog_types=["ai"],
        match_keywords=[
            "生成ai", "プロンプトエンジニアリング", "ai教材", "ai本", "ai導入",
            "生成ai活用", "llm", "ai戦略", "aiプロジェクト", "生成ai事例",
        ],
        blurb="エンタープライズ向けの生成AI導入ベストプラクティスを網羅した実践書。プロンプト設計から評価指標まで解説。",
        bullets=[
            "最新のプロンプト最適化パターンを収録",
            "PoCから本番展開までのチェックリスト付き",
            "国内企業の成功事例を中心に掲載",
        ],
        image_title="Generative AI Guide Book",
        image_prompt="clean editorial photo of a Japanese business book about generative AI on a minimal desk with coffee and laptop, soft daylight",
    ),
    AffiliateProduct(
        name="Meta Quest 3 VRヘッドセット",
        search_query="Meta Quest 3 VR",
        blog_types=["gaming", "ai"],
        match_keywords=[
            "meta quest", "quest 3", "quest3", "vrヘッドセット", "vrゲーム",
            "mixed reality", "mr", "スタンドアロンvr", "メタバース", "xr",
        ],
        blurb="MR対応で没入感が進化したスタンドアロンVR。AIトレーニング用の3Dシミュレーションにも活用できます。",
        bullets=[
            "4K級解像度で細部まで鮮明に再現",
            "ハンドトラッキングとパススルー機能を強化",
            "豊富なフィットネス・学習コンテンツに対応",
        ],
        image_title="Meta Quest 3",
        image_prompt="dynamic product photo of Meta Quest 3 VR headset hovering in mid-air with mixed reality holograms, bright and modern",
    ),
    AffiliateProduct(
        name="プログラミング学習書籍",
        search_query="Python プログラミング 入門",
        blog_types=["ai", "tech"],
        match_keywords=[
            "python", "プログラミング", "機械学習", "データサイエンス", "書籍",
            "入門書", "技術書", "コーディング", "開発", "学習"
        ],
        blurb="Amazonで見つかるプログラミング学習書籍。豊富なラインナップから最適な技術書を選べます。",
        bullets=[
            "豊富な技術書ラインナップ",
            "レビュー評価で選びやすい",
            "Prime会員なら送料無料"
        ],
        image_title="プログラミング書籍",
        image_prompt="stack of programming books on a clean desk with laptop, warm lighting, educational atmosphere",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="ゲーミングデバイス",
        search_query="ゲーミングマウス キーボード",
        blog_types=["gaming"],
        match_keywords=[
            "ゲーミング", "マウス", "キーボード", "ヘッドセット", "デバイス",
            "eスポーツ", "fps", "mmo", "競技", "プロゲーマー"
        ],
        blurb="Amazonで見つかる高性能ゲーミングデバイス。プロゲーマー推奨モデルも多数。",
        bullets=[
            "プロゲーマー推奨モデル多数",
            "レビュー評価で安心して選択",
            "Prime会員なら翌日配送"
        ],
        image_title="ゲーミングデバイス",
        image_prompt="high-end gaming setup with RGB mechanical keyboard and gaming mouse on dark desk, neon lighting",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="スマートホーム機器",
        search_query="スマートスピーカー IoT",
        blog_types=["ai", "tech"],
        match_keywords=[
            "スマートホーム", "iot", "alexa", "google home", "スマートスピーカー",
            "自動化", "音声認識", "ai", "スマート家電", "連携"
        ],
        blurb="Amazonのスマートホーム機器でAI生活を実現。音声操作で快適な住環境を構築できます。",
        bullets=[
            "音声でのスマート家電操作",
            "Alexa対応製品が豊富",
            "設置・設定が簡単"
        ],
        image_title="スマートホーム",
        image_prompt="modern smart home setup with voice assistant and connected devices, clean minimalist interior",
        preferred_provider="amazon"
    ),
    # 生活お得情報ブログ向け商品
    AffiliateProduct(
        name="アイリスオーヤマ 電気圧力鍋",
        search_query="アイリスオーヤマ 電気圧力鍋",
        blog_types=["lifestyle", "all"],
        match_keywords=[
            "電気圧力鍋", "圧力鍋", "時短調理", "アイリスオーヤマ", "自動調理",
            "ほったらかし調理", "節約", "光熱費", "時短家電"
        ],
        blurb="忙しい毎日の時短調理に最適。光熱費も節約できる電気圧力鍋。",
        bullets=[
            "ボタン一つで本格料理が完成",
            "電気代が安く経済的",
            "予約調理で帰宅時に出来立て"
        ],
        image_title="電気圧力鍋",
        image_prompt="modern electric pressure cooker on kitchen counter, warm lighting, cozy home atmosphere",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="ふるさと納税 返礼品",
        search_query="ふるさと納税 おすすめ",
        blog_types=["lifestyle", "all"],
        match_keywords=[
            "ふるさと納税", "返礼品", "節税", "お得", "税金対策",
            "寄付", "控除", "実質2000円"
        ],
        blurb="実質2000円で豪華な返礼品がもらえるふるさと納税。賢く節税しながらお得に。",
        bullets=[
            "所得税・住民税が控除される",
            "地域の特産品が楽しめる",
            "実質2000円の負担で高額返礼品"
        ],
        image_title="ふるさと納税",
        image_prompt="variety of Japanese local specialty products beautifully arranged, premium quality food items",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="コストコ おすすめ商品",
        search_query="コストコ 人気商品",
        blog_types=["lifestyle", "all"],
        match_keywords=[
            "コストコ", "costco", "大容量", "まとめ買い", "業務用",
            "お得", "節約", "人気商品", "おすすめ"
        ],
        blurb="大容量でコスパ抜群のコストコ商品。まとめ買いで賢く節約。",
        bullets=[
            "大容量でコスパ最高",
            "高品質な商品が揃う",
            "家族で使えばさらにお得"
        ],
        image_title="コストコ商品",
        image_prompt="Costco warehouse shopping cart filled with bulk products, bright warehouse lighting",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="ポイ活 おすすめアプリ",
        search_query="ポイ活 アプリ おすすめ",
        blog_types=["lifestyle", "all"],
        match_keywords=[
            "ポイ活", "ポイント", "ポイントサイト", "お小遣い稼ぎ", "副業",
            "節約", "ポイント還元", "キャッシュバック"
        ],
        blurb="スキマ時間でポイントを貯めて節約。おすすめのポイ活アプリ。",
        bullets=[
            "スキマ時間で簡単にポイントが貯まる",
            "現金や電子マネーに交換可能",
            "アンケートやゲームで楽しく稼げる"
        ],
        image_title="ポイ活アプリ",
        image_prompt="smartphone displaying point reward apps, coins and money icons, bright cheerful atmosphere",
        preferred_provider="amazon"
    ),
    AffiliateProduct(
        name="節約術 おすすめ本",
        search_query="節約術 本 おすすめ",
        blog_types=["lifestyle", "all"],
        match_keywords=[
            "節約", "節約術", "貯金", "家計管理", "マネー本",
            "お金の本", "家計簿", "貯蓄"
        ],
        blurb="プロが教える節約術。読むだけで家計が改善する実践的な本。",
        bullets=[
            "すぐに実践できる節約テクニック",
            "家計管理の基本が学べる",
            "無理なく続けられる方法"
        ],
        image_title="節約術の本",
        image_prompt="stack of personal finance books on desk with calculator and piggy bank, organized home office",
        preferred_provider="amazon"
    ),
]


DEFAULT_AFFILIATE_BY_BLOG = {
    "ai": AFFILIATE_PRODUCTS[3],  # Practical Generative AI Guide
    "gaming": AFFILIATE_PRODUCTS[1],  # ASUS ROG Ally X
    "lifestyle": AFFILIATE_PRODUCTS[8],  # アイリスオーヤマ 電気圧力鍋
    "tech": AFFILIATE_PRODUCTS[5],  # プログラミング学習書籍
}


@dataclass
class AffiliateSelection:
    product: AffiliateProduct
    link_url: str
    score: int


@dataclass
class AffiliateRecommendation:
    product: AffiliateProduct
    link_url: str
    section_markdown: str
    selections: List[AffiliateSelection]
    ai_generated: bool


def _build_amazon_link(search_query: str) -> str:
    """Amazonアフィリエイトリンクを生成"""
    base = f"https://www.amazon.co.jp/s?k={quote(search_query)}"
    associate_tag = os.getenv("AMAZON_PARTNER_TAG", CONFIG['amazon_tag']).strip()
    if associate_tag:
        return f"{base}&tag={associate_tag}"
    return base

def _build_rakuten_link(search_query: str) -> str:
    """楽天アフィリエイトリンクを生成"""
    base = f"https://search.rakuten.co.jp/search/mall/{quote(search_query)}"
    affiliate_id = os.getenv("RAKUTEN_AFFILIATE_ID", CONFIG['rakuten_affiliate_id']).strip()
    if affiliate_id:
        return f"{base}/?f=1&grp=product&p=0&s=1&sid={affiliate_id}"
    return base

def _build_yahoo_link(search_query: str) -> str:
    """Yahoo!ショッピングアフィリエイトリンクを生成"""
    base = f"https://shopping.yahoo.co.jp/search?p={quote(search_query)}"
    # Yahoo!アフィリエイトは別途設定が必要
    return base

def _build_affiliate_link(search_query: str, provider: str = "amazon", direct_link: Optional[str] = None) -> str:
    """指定されたプロバイダーでアフィリエイトリンクを生成"""
    if direct_link:
        return direct_link

    provider = (provider or CONFIG['default_provider']).lower()

    if provider == "rakuten":
        return _build_rakuten_link(search_query)
    if provider == "yahoo":
        return _build_yahoo_link(search_query)
    if provider in {"a8", "direct", "custom", "offer"}:
        # 直接URLが渡されているケースを想定
        if search_query.startswith("http"):
            return search_query
        logger.debug("特別オファーリンク生成にURLが指定されていません: %s", search_query)
        return search_query

    # デフォルトはAmazon
    return _build_amazon_link(search_query)

def _determine_best_provider(product_name: str, search_query: str, blog_type: str) -> str:
    """商品に最適なアフィリエイトプロバイダーを決定（常にAmazonを返す）"""
    # すべての商品でAmazonアソシエイトを使用
    return "amazon"

# --- New History Management Functions ---

def _load_product_history() -> List[str]:
    """商品履歴ファイルを読み込む"""
    history_file = CONFIG['history_file']
    if not os.path.exists(history_file):
        return []
    try:
        with open(history_file, 'r', encoding='utf-8') as f:
            history = json.load(f)
            return history if isinstance(history, list) else []
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"商品履歴ファイルの読み込みに失敗しました: {e}")
        return []

def _save_product_history(new_products: List[str]):
    """新しい商品を履歴に追加して保存する"""
    history_file = CONFIG['history_file']
    history = _load_product_history()
    
    # 新しい商品を履歴の先頭に追加
    updated_history = new_products + history
    
    # 重複を削除（順序は保持）
    unique_history = list(dict.fromkeys(updated_history))
    
    # 履歴の長さを制限
    trimmed_history = unique_history[:CONFIG['history_length']]
    
    try:
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(trimmed_history, f, ensure_ascii=False, indent=2)
    except IOError as e:
        logger.error(f"商品履歴ファイルの書き込みに失敗しました: {e}")

# --- End of New History Management Functions ---


def _select_affiliate_selections(
    article_title: str,
    article_body: str,
    blog_type: str,
    context_text: str,
    top_n: int = 5,
) -> List[AffiliateSelection]:
    text_parts = [article_title or "", article_body or ""]
    if context_text:
        text_parts.append(context_text)
    text = "\n".join(text_parts).lower()
    blog_type = (blog_type or "ai").lower()

    scored: List[tuple[AffiliateProduct, int]] = []
    for product in AFFILIATE_PRODUCTS:
        score = product.matches(text, blog_type)
        scored.append((product, score))

    scored.sort(
        key=lambda item: (
            item[1],
            1 if blog_type in item[0].blog_types or "all" in item[0].blog_types else 0,
        ),
        reverse=True,
    )

    if scored and scored[0][1] == 0:
        # No clear match: prioritize blog default then rest of catalog order
        default_product = DEFAULT_AFFILIATE_BY_BLOG.get(blog_type)
        ordered: List[tuple[AffiliateProduct, int]] = []
        if default_product:
            ordered.append((default_product, 0))
        for product in AFFILIATE_PRODUCTS:
            if default_product and product.name == default_product.name:
                continue
            ordered.append((product, 0))
        scored = ordered

    unique_products: List[AffiliateProduct] = []
    selections: List[AffiliateSelection] = []
    for product, score in scored:
        if product in unique_products:
            continue
        link = _build_affiliate_link(
            product.search_query,
            product.preferred_provider,
            direct_link=product.direct_link,
        )
        selections.append(AffiliateSelection(product=product, link_url=link, score=score))
        unique_products.append(product)
        if len(selections) >= top_n:
            break

    return selections


def _build_fallback_section(selections: List[AffiliateSelection]) -> str:
    if not selections:
        return ""

    lines: List[str] = ["## 関連プロダクトピックアップ", ""]
    for i, selection in enumerate(selections, 1):
        product = selection.product
        lines.append(f"### {i}. {product.name}")
        lines.append("")
        if product.blurb:
            lines.append(product.blurb)
        if product.bullets:
            lines.append("主な特徴：")
            for bullet in product.bullets[:3]:
                lines.append(f" - ✅ {bullet}")
        lines.append("")
        link_text = product.call_to_action or f"{product.name}の詳細を見る"
        lines.append(f"👉 [{link_text}]({selection.link_url})")
        lines.append("")
    
    return "\n".join(line.strip() for line in lines if line is not None)


def _generate_affiliate_section(
    article_title: str,
    article_body: str,
    context_text: str,
    blog_type: str,
    selections: List[AffiliateSelection],
) -> tuple[str, bool]:
    if not selections:
        return "", False

    context_parts = [article_title or "", article_body or ""]
    if context_text:
        context_parts.append(context_text)
    article_context = "\n\n".join(part.strip() for part in context_parts if part.strip())

    products_payload = [
        {
            "name": sel.product.name,
            "url": sel.link_url,
            "bullets": sel.product.bullets,
            "blurb": sel.product.blurb,
            "score": sel.score,
        }
        for sel in selections
    ]

    try:
        from src.generators.affiliate_content_generator import AffiliateContentGenerator

        generator = AffiliateContentGenerator()
        markdown = generator.generate_multi_affiliate_section(
            article_context=article_context,
            products=products_payload,
            blog_type=blog_type,
            partner_tag=os.getenv("AMAZON_PARTNER_TAG", ""),
        ).strip()
        if markdown:
            return markdown, True
    except Exception as exc:  # pragma: no cover - runtime
        logger.warning("AI affiliate section generation failed: %s", exc)

    return _build_fallback_section(selections), False


def select_affiliate_product(
    article_title: str,
    article_body: str,
    blog_type: str,
    context_text: str = "",
    top_n: int = 5,
) -> AffiliateRecommendation | None:
    """Select and enrich affiliate recommendations for the given article."""
    selections = _select_affiliate_selections(article_title, article_body, blog_type, context_text, top_n)
    if not selections:
        return None

    section_markdown, ai_generated = _generate_affiliate_section(
        article_title,
        article_body,
        context_text,
        blog_type,
        selections,
    )

    primary = selections[0]
    return AffiliateRecommendation(
        product=primary.product,
        link_url=primary.link_url,
        section_markdown=section_markdown,
        selections=selections,
        ai_generated=ai_generated,
    )

# --- New Dynamic Prompt Function ---
def _build_diverse_product_prompt(article_title: str, article_body: str, history: List[str]) -> str:
    """多様性を考慮した動的なプロンプトを生成する"""
    
    history_text = "\n".join(f"- {item}" for item in history) if history else "なし"
    
    prompt = f"""
あなたは優秀なテック系ブログの編集者です。以下の記事に最も合う商品を5つ、Amazon.co.jpから選んでください。

### 指示
1.  **多様性の確保**: 毎回同じ商品にならないよう、創造的で多様な選択をしてください。
2.  **関連性**: 記事の内容とテーマに強く関連する商品を選んでください。
3.  **バランス**: 以下の構成比率を参考に、商品のバランスを取ってください。
    - **人気商品**: 2-3個 (多くの人が知っている信頼性の高い商品)
    - **中堅商品**: 2-3個 (コストパフォーマンスや実用性に優れた商品)
    - **ニッチ商品**: 0-1個 (新しい発見や驚きを与える専門的な商品)
4.  **重複の回避**: 以下の「最近提案した商品のリスト」にある商品は絶対に提案しないでください。
5.  **ブランドの分散**: 5つの商品の中で、同じブランドの製品が複数含まれないようにしてください。
6.  **実在性**: 必ずAmazon.co.jpで実際に購入可能な、実在する商品名を選んでください。

### 記事の情報
**記事タイトル**: {article_title}
**記事本文**:
{article_body[:2000]}

### 最近提案した商品のリスト（提案禁止）
{history_text}

### 出力形式
以下のJSON形式で、他のテキストを含めずに回答してください。

{{
    "products": [
        {{
            "name": "商品名",
            "search_query": "Amazon検索用の正確なキーワード",
            "blurb": "商品の魅力を伝える短い説明（50文字程度）",
            "bullets": [
                "特徴やメリット1",
                "特徴やメリット2",
                "特徴やメリット3"
            ]
        }},
        ...
    ]
}}
"""
    return prompt

# --- End of New Dynamic Prompt Function ---


def _generate_dynamic_affiliate_products(article_title: str, article_body: str) -> List[Dict[str, Any]]:
    """
    AIを使って記事に合う多様な商品を5つ提案する機能（改良版）
    """
    try:
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not gemini_api_key:
            logger.warning("GEMINI_API_KEYが設定されていません")
            return []
        
        import google.generativeai as genai
        genai.configure(api_key=gemini_api_key)
        
        # 最新モデルのフォールバックリスト
        models_to_try = [
            "gemini-2.5-pro",
            "gemini-2.0-flash-exp", 
            "gemini-1.5-pro-latest",
            "gemini-pro"
        ]
        
        # 1. 商品履歴を読み込む
        product_history = _load_product_history()
        
        # 2. 多様性を考慮したプロンプトを生成する
        prompt = _build_diverse_product_prompt(article_title, article_body, product_history)
        
        # 3. フォールバック式でAIに商品提案を生成させる
        response = None
        for model_name in models_to_try:
            try:
                logger.info(f"🤖 {model_name}でアフィリエイト商品を生成中...")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                if response and hasattr(response, 'text') and response.text:
                    logger.info(f"✅ {model_name}で生成成功")
                    break
                else:
                    logger.warning(f"⚠️ {model_name}からの応答が空でした")
            except Exception as e:
                logger.warning(f"❌ {model_name}で生成失敗: {e}")
                continue
        
        if response:
            try:
                # レスポンスからJSON部分のみを抽出
                json_text = response.text.strip()
                if json_text.startswith("```json"):
                    json_text = json_text[7:]
                if json_text.endswith("```"):
                    json_text = json_text[:-3]
                
                result = json.loads(json_text)
                products = result.get("products", [])[:5]
                
                # 4. 新しい商品を履歴に保存する
                new_product_names = [p['name'] for p in products if 'name' in p]
                if new_product_names:
                    _save_product_history(new_product_names)
                    
                return products
            except (json.JSONDecodeError, KeyError) as e:
                logger.warning(f"AIのレスポンス解析に失敗しました: {e}\nレスポンス: {response.text}")
                return []
        else:
            logger.warning("全てのGeminiモデルで商品提案に失敗しました")
            return []
            
    except Exception as e:
        logger.error(f"AIによる商品提案生成中にエラーが発生しました: {e}")
        return []


def generate_ai_affiliate_recommendations(article_title: str, article_body: str, blog_type: str = "ai") -> AffiliateRecommendation | None:
    """
    AIを使って記事に合う5つのアフィリエイト商品を推薦する
    
    Args:
        article_title: 記事のタイトル
        article_body: 記事の本文
        blog_type: ブログの種類（ai または gaming）
        
    Returns:
        AffiliateRecommendationオブジェクトまたはNone
    """
    try:
        # 1. AIを使って商品を提案してもらう
        ai_products = _generate_dynamic_affiliate_products(article_title, article_body)

        # 2. 提案された商品をAffiliateSelectionに変換
        selections: List[AffiliateSelection] = []
        if ai_products:
            for product_data in ai_products:
                preferred_provider = _determine_best_provider(
                    product_data["name"],
                    product_data["search_query"],
                    blog_type,
                )

                product = AffiliateProduct(
                    name=product_data["name"],
                    search_query=product_data["search_query"],
                    blog_types=[blog_type, "all"],
                    match_keywords=[],
                    blurb=product_data["blurb"],
                    bullets=product_data["bullets"],
                    image_title=product_data["name"],
                    image_prompt=f"product photo of {product_data['name']}",
                    preferred_provider=preferred_provider,
                )

                link_url = _build_affiliate_link(
                    product.search_query,
                    product.preferred_provider,
                    direct_link=product.direct_link,
                )

                selection = AffiliateSelection(
                    product=product,
                    link_url=link_url,
                    score=100,
                )

                selections.append(selection)
        else:
            logger.warning("AI多様性機能による商品提案に失敗しました（0件）")

        # 3. 特別オファーを記事内容に応じて追加
        special_selections = _select_special_offers(article_title, article_body, blog_type, limit=2)

        combined: List[AffiliateSelection] = []
        seen_names = set()
        for selection in selections + special_selections:
            name = selection.product.name
            if name in seen_names:
                continue
            seen_names.add(name)
            combined.append(selection)

        if not combined:
            return None

        # 4. アフィリエイトセクションを生成
        section_markdown = _build_ai_affiliate_section(combined)
        if special_selections:
            closing_block = _build_special_offer_block(special_selections[0])
            if closing_block:
                if section_markdown:
                    section_markdown = f"{section_markdown}\n\n{closing_block}"
                else:
                    section_markdown = closing_block

        # 5. AffiliateRecommendationオブジェクトを返す
        primary = combined[0]
        return AffiliateRecommendation(
            product=primary.product,
            link_url=primary.link_url,
            section_markdown=section_markdown.strip(),
            selections=combined,
            ai_generated=bool(ai_products),
        )

    except Exception as e:
        logger.error(f"AI多様性アフィリエイト推薦の生成中にエラーが発生しました: {e}")
        return None


def _build_ai_affiliate_section(selections: List[AffiliateSelection]) -> str:
    """
    AIによって提案された商品からアフィリエイトセクションを構築する
    
    Args:
        selections: AffiliateSelectionのリスト
        
    Returns:
        Markdown形式のアフィリエイトセクション
    """
    if not selections:
        return ""

    lines: List[str] = ["## 関連プロダクトピックアップ", ""]

    for i, selection in enumerate(selections, 1):
        product = selection.product
        lines.append(f"### {i}. {product.name}")
        lines.append("")
        if product.blurb:
            lines.append(product.blurb)
        if product.bullets:
            lines.append("主な特徴：")
            for bullet in product.bullets[:3]:
                lines.append(f" - ✅ {bullet}")
        lines.append("")
        link_text = product.call_to_action or f"{product.name}の詳細を見る"
        lines.append(f"👉 [{link_text}]({selection.link_url})")
        lines.append("")

    return "\n".join(line.strip() for line in lines if line is not None)


def _build_special_offer_block(selection: AffiliateSelection) -> str:
    """記事末尾に挿入する特別オファーCTAブロックを構築"""
    product = selection.product
    lines: List[str] = ["---", "", "## 🎁 ここまで読んでくださったあなたへ", ""]

    blurb = product.blurb or "ここまでお読みいただいた特別なあなたに、相性の良いおすすめをご紹介します。"
    lines.append(blurb)
    lines.append("")

    if product.bullets:
        lines.append("注目ポイント：")
        for bullet in product.bullets[:3]:
            lines.append(f"- ⭐ {bullet}")
        lines.append("")

    cta_text = product.call_to_action or f"{product.name}をチェックする"
    lines.append(f"👉 [{cta_text}]({selection.link_url})")
    lines.append("")
    lines.append("---")

    return "\n".join(line.strip() for line in lines if line is not None)


# 新しい関数を追加：GUIで使用するためのシンプルなインターフェース
def generate_affiliate_recommendations_for_gui(article_title: str, article_body: str, blog_type: str = "ai") -> AffiliateRecommendation | None:
    """
    GUIから使用するためのAI多様性アフィリエイト商品推薦関数
    
    Args:
        article_title: 記事のタイトル
        article_body: 記事の本文
        blog_type: ブログの種類（ai または gaming）
        
    Returns:
        AffiliateRecommendationオブジェクトまたはNone
    """
    logger.info("🎯 GUI: AI多様性機能でアフィリエイト商品を推薦中...")
    return generate_ai_affiliate_recommendations(article_title, article_body, blog_type)

__all__ = [
    "AffiliateProduct",
    "AffiliateSelection", 
    "AffiliateRecommendation",
    "generate_ai_affiliate_recommendations",
    "generate_affiliate_recommendations_for_gui",
]


def generate_rakuten_room_posts(article_title: str, article_body: str, num_posts: int = 5) -> List[Dict[str, str]]:
    """
    楽天ルーム用の投稿文を生成する
    
    Args:
        article_title: 記事のタイトル
        article_body: 記事の本文
        num_posts: 生成する投稿数（デフォルト5）
        
    Returns:
        楽天ルーム投稿データのリスト
    """
    try:
        # 1. 記事に関連する商品を生成
        ai_products = _generate_dynamic_affiliate_products(article_title, article_body)
        
        if not ai_products:
            logger.warning("楽天ルーム用商品の生成に失敗しました")
            return []
        
        # 2. 楽天ルーム用の投稿文を生成
        room_posts = []
        for i, product_data in enumerate(ai_products[:num_posts]):
            # 楽天ルーム用の紹介文を生成
            room_post = _generate_rakuten_room_post_text(
                product_data["name"],
                product_data["blurb"],
                product_data["bullets"],
                article_title
            )
            
            # ハッシュタグを生成
            hashtags = _generate_rakuten_room_hashtags(
                product_data["name"],
                product_data["search_query"],
                article_title
            )
            
            room_posts.append({
                "product_name": product_data["name"],
                "search_query": product_data["search_query"],
                "post_text": room_post,
                "hashtags": hashtags,
                "rakuten_link": _build_rakuten_link(product_data["search_query"])
            })
        
        return room_posts
        
    except Exception as e:
        logger.error(f"楽天ルーム投稿生成中にエラーが発生しました: {e}")
        return []


def _generate_rakuten_room_post_text(product_name: str, blurb: str, bullets: List[str], article_context: str) -> str:
    """楽天ルーム用の投稿文を生成"""
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        # Gemini生成器を初期化
        generator = GeminiArticleGenerator()
        
        # 楽天ルーム用プロンプト（改良版）
        prompt = f"""
楽天ルーム用の魅力的な商品紹介文を生成してください。

商品名: {product_name}
商品説明: {blurb}
特徴: {', '.join(bullets)}
関連記事コンテキスト: {article_context}

要件:
- 140文字以内で簡潔に（楽天ルーム最適化）
- 楽天ルーマーらしい親しみやすく自然な口調
- 商品の魅力を具体的かつ感情的に伝える
- 絵文字を2-3個効果的に使用
- 購買意欲を刺激する表現を含める
- 「楽天ルームで発見！」「これ気になってた！」「実際使ってみたい」などの自然な表現

スタイル例:
- 「✨ {product_name[:15]}...を楽天ルームで発見！これ前から気になってたんです🤔 [商品の魅力的な特徴] 楽天ポイントも貯まるし、今度試してみようかな💕」
- 「🛍️ 楽天ルームで見つけた {product_name[:15]}...が良さそう！[具体的な魅力] これは要チェックですね✨」

出力形式: 投稿文のみ（説明文や引用符は不要）
"""
        
        # Geminiで生成
        import google.generativeai as genai
        model = genai.GenerativeModel('gemini-2.0-flash-exp')
        response = model.generate_content(prompt)
        
        if response and response.text:
            return response.text.strip()
        else:
            # フォールバック
            return f"✨ {product_name}を楽天ルームで見つけました！{blurb[:50]}...気になる方はチェックしてみてください🛍️"
            
    except Exception as e:
        logger.warning(f"楽天ルーム投稿文生成に失敗: {e}")
        # フォールバック
        return f"✨ {product_name}を楽天ルームで見つけました！{blurb[:50]}...気になる方はチェックしてみてください🛍️"


def _generate_rakuten_room_hashtags(product_name: str, search_query: str, article_context: str) -> str:
    """楽天ルーム用のハッシュタグを生成"""
    try:
        # 基本ハッシュタグ（楽天ルーム必須）
        base_tags = ["#楽天ルーム", "#楽天市場", "#楽天ポイント"]
        
        # トレンドハッシュタグ（時期に応じて）
        trend_tags = ["#楽天お買い物マラソン", "#楽天スーパーSALE", "#ポイント還元"]
        
        # 商品関連ハッシュタグ（改良版）
        product_words = product_name.lower().replace('-', ' ').replace('_', ' ').split()
        query_words = search_query.lower().replace('-', ' ').replace('_', ' ').split()
        
        # 除外する一般的な単語
        exclude_words = ["の", "を", "に", "は", "が", "で", "と", "から", "まで", "など", "用", "向け", "対応", "compatible", "for", "with", "and", "or"]
        
        product_tags = []
        for word in product_words + query_words:
            if len(word) > 2 and word not in exclude_words and not word.isdigit():
                # 英語の場合は最初の文字を大文字に
                if word.isalpha() and word.isascii():
                    product_tags.append(f"#{word.capitalize()}")
                else:
                    product_tags.append(f"#{word}")
        
        # カテゴリー別ハッシュタグ（拡張版）
        category_tags = []
        product_lower = product_name.lower()
        
        if any(keyword in product_lower for keyword in ["本", "書籍", "book", "読書"]):
            category_tags.extend(["#読書好き", "#本好きと繋がりたい", "#読書記録"])
        elif any(keyword in product_lower for keyword in ["ゲーム", "gaming", "pc", "プレイステーション", "nintendo"]):
            category_tags.extend(["#ゲーム好き", "#ゲーミング", "#ゲーマー"])
        elif any(keyword in product_lower for keyword in ["ai", "プログラミング", "技術", "python", "javascript"]):
            category_tags.extend(["#プログラミング学習", "#エンジニア", "#技術書"])
        elif any(keyword in product_lower for keyword in ["家電", "スマート", "iot", "alexa", "google"]):
            category_tags.extend(["#スマートホーム", "#便利グッズ", "#時短"])
        elif any(keyword in product_lower for keyword in ["美容", "コスメ", "スキンケア", "化粧品"]):
            category_tags.extend(["#美容好き", "#コスメ好き", "#スキンケア"])
        elif any(keyword in product_lower for keyword in ["ファッション", "服", "アクセサリー", "バッグ"]):
            category_tags.extend(["#ファッション", "#おしゃれ", "#コーデ"])
        elif any(keyword in product_lower for keyword in ["食品", "グルメ", "お菓子", "調味料"]):
            category_tags.extend(["#グルメ", "#おうちごはん", "#食べ物"])
        else:
            # デフォルトの汎用タグ
            category_tags.extend(["#おすすめ商品", "#お買い物"])
        
        # 全てのタグを結合（重複除去）
        all_tags = base_tags + trend_tags[:1] + product_tags[:2] + category_tags[:3]
        unique_tags = list(dict.fromkeys(all_tags))  # 順序を保持して重複除去
        
        return " ".join(unique_tags[:10])  # 最大10個のハッシュタグ
        
    except Exception as e:
        logger.warning(f"ハッシュタグ生成に失敗: {e}")
        return "#楽天ルーム #楽天お買い物マラソン #楽天ポイント"


def save_rakuten_room_posts_to_file(posts: List[Dict[str, str]], article_title: str) -> str:
    """楽天ルーム投稿をファイルに保存"""
    try:
        from pathlib import Path
        from datetime import datetime
        
        # 保存先ディレクトリ
        output_dir = Path("output/rakuten_room_posts")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # ファイル名生成
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_title = "".join(c for c in article_title if c.isalnum() or c in (' ', '-', '_')).strip()
        filename = f"{timestamp}_{safe_title}_楽天ルーム投稿.md"
        filepath = output_dir / filename
        
        # ファイル内容を構築
        content_parts = []
        content_parts.append(f"# 楽天ルーム投稿素材\n\n")
        content_parts.append(f"**記事タイトル**: {article_title}\n")
        content_parts.append(f"**生成日時**: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
        content_parts.append(f"**投稿数**: {len(posts)}件\n\n")
        content_parts.append("---\n\n")
        
        for i, post in enumerate(posts, 1):
            content_parts.append(f"## 投稿 {i}: {post['product_name']}\n\n")
            content_parts.append(f"**投稿文**:\n```\n{post['post_text']}\n```\n\n")
            content_parts.append(f"**ハッシュタグ**: {post['hashtags']}\n\n")
            content_parts.append(f"**楽天リンク**: {post['rakuten_link']}\n\n")
            content_parts.append("---\n\n")
        
        # 使用方法を追加
        content_parts.append("## 使用方法\n\n")
        content_parts.append("1. 上記の投稿文をコピー\n")
        content_parts.append("2. 楽天ルームアプリで商品を検索\n")
        content_parts.append("3. 商品をルームに追加\n")
        content_parts.append("4. 投稿文とハッシュタグを貼り付け\n")
        content_parts.append("5. 投稿完了！\n\n")
        content_parts.append("💡 **ヒント**: 楽天お買い物マラソン期間中の投稿が効果的です\n")
        
        # ファイルに保存
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(''.join(content_parts))
        
        return str(filepath.absolute())
        
    except Exception as e:
        logger.error(f"楽天ルーム投稿ファイル保存中にエラー: {e}")
        return ""
