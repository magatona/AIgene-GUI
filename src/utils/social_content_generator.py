#!/usr/bin/env python3
"""Social content generation utilities for sharing articles across platforms."""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class SocialContentGenerator:
    """Generate platform-specific share content for a blog article."""

    def __init__(self, output_root: str | Path = "output/social") -> None:
        self.output_root = Path(output_root)
        self.output_root.mkdir(parents=True, exist_ok=True)
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self._models = [
            "gemini-2.5-pro",
            "gemini-2.0-flash-exp",
            "gemini-1.5-pro-latest",
            "gemini-pro",
        ]

    def generate_social_pack(
        self,
        title: str,
        article_body: str,
        slug: Optional[str] = None,
        headings: Optional[List[str]] = None,
        hero_image_hint: Optional[str] = None,
        blog_url: Optional[str] = None,
    ) -> Dict[str, str]:
        """Generate social distribution assets and return file map."""
        safe_slug = self._build_safe_slug(slug or title)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = self.output_root / f"{timestamp}_{safe_slug}"
        output_dir.mkdir(parents=True, exist_ok=True)

        pack_data = (
            self._generate_with_gemini(
                title=title,
                article_body=article_body,
                headings=headings or [],
                hero_image_hint=hero_image_hint,
                blog_url=blog_url,
            )
            if self.gemini_api_key
            else self._fallback_pack(title, article_body, headings, blog_url)
        )

        files = {}
        json_path = output_dir / "social_pack.json"
        json_path.write_text(json.dumps(pack_data, ensure_ascii=False, indent=2), encoding="utf-8")
        files["json"] = str(json_path)

        # Friendly text outputs
        files.update(self._write_markdowns(output_dir, pack_data))

        logger.info("📣 ソーシャル配信用コンテンツを生成しました: %s", output_dir)
        return files

    # ------------------------------------------------------------------ helpers
    def _build_safe_slug(self, text: str) -> str:
        base = text.lower()
        base = re.sub(r"[^a-z0-9\-_]+", "-", base)
        base = re.sub(r"-{2,}", "-", base)
        return base.strip("-") or "article"

    def _short_excerpt(self, article_body: str, limit: int = 400) -> str:
        cleaned = re.sub(r"\s+", " ", article_body.strip())
        return cleaned[: limit * 2].rsplit("。", 1)[0] + "。" if "。" in cleaned else cleaned[:limit]

    def _generate_with_gemini(
        self,
        title: str,
        article_body: str,
        headings: List[str],
        hero_image_hint: Optional[str],
        blog_url: Optional[str],
    ) -> Dict[str, any]:
        import google.generativeai as genai  # lazy import

        genai.configure(api_key=self.gemini_api_key)
        prompt = self._build_prompt(
            title=title,
            article_body=article_body,
            headings=headings,
            hero_image_hint=hero_image_hint,
            blog_url=blog_url,
        )

        for model_name in self._models:
            try:
                logger.info("🧠 %s でソーシャル拡散向け文面を生成中...", model_name)
                response = genai.GenerativeModel(model_name).generate_content(prompt)
                text = getattr(response, "text", "") or ""
                if not text:
                    logger.warning("⚠️ %s のレスポンスが空でした", model_name)
                    continue
                payload = self._extract_json(text)
                if payload:
                    return payload
            except Exception as exc:  # pragma: no cover - network failure
                logger.warning("❌ %s での生成に失敗: %s", model_name, exc)
                continue

        logger.warning("⚠️ すべてのGeminiモデルでJSON生成に失敗したためフォールバックします")
        return self._fallback_pack(title, article_body, headings, blog_url)

    def _build_prompt(
        self,
        title: str,
        article_body: str,
        headings: List[str],
        hero_image_hint: Optional[str],
        blog_url: Optional[str],
    ) -> str:
        excerpt = self._short_excerpt(article_body)
        heading_lines = "\n".join(f"- {h}" for h in headings[:6]) if headings else "- （主要見出しがありません）"
        hero_hint = hero_image_hint or "記事内で使用している主要ビジュアルやイラストを活用してください。"
        link_placeholder = blog_url or "【ブログのリンク】"

        return f"""
あなたは日本語のSNSマーケターです。以下のブログ記事を多くのユーザーに広めるためのコンテンツ案を作成してください。

必須要件:
- 文章中で「アフィリエイト」「広告」といった語は使用しない。
- すべて日本語で作成し、自然で親しみやすいトーンにする。
- Twitter（X）は実質140文字以内で3パターンの投稿文を作成する（ハッシュタグ含む）。文字数制約を超えない。
- ハッシュタグは各プラットフォームで最大5個まで。
- 「詳細はプロフィールまたは概要欄のリンクから」といった導線を盛り込み、{link_placeholder} という表記でリンクを示す。
- JSONのみを出力し、説明文は含めない。

記事タイトル:
{title}

記事の抜粋:
{excerpt}

主要見出し:
{heading_lines}

使用できる画像のヒント:
- {hero_hint}

出力形式（JSON）:
{{
  "tiktok_short": {{
    "title": "15文字以内の動画タイトル",
    "hook": "最初の3秒で興味を引く導入",
    "script": [
      {{ "shot": 1, "caption": "1カット目の字幕", "voiceover": "話す内容" }},
      {{ "shot": 2, "caption": "...", "voiceover": "..." }},
      {{ "shot": 3, "caption": "...", "voiceover": "..." }}
    ],
    "cta": "締めの呼びかけ",
    "hashtags": ["#..."]
  }},
  "youtube_short": {{
    "title": "YouTubeショート用タイトル",
    "narration": [
      "ナレーション1文目",
      "ナレーション2文目",
      "ナレーション3文目"
    ],
    "overlay_text": ["1枚目テキスト", "2枚目テキスト", "3枚目テキスト"],
    "cta": "視聴者への一言",
    "notes": "音楽や効果音の雰囲気メモ"
  }},
  "instagram": {{
    "caption": "2～3段落の本文。絵文字は適度に。",
    "carousel_outline": [
      {{ "page": 1, "headline": "スライド1見出し", "point": "要点" }},
      {{ "page": 2, "headline": "スライド2見出し", "point": "要点" }},
      {{ "page": 3, "headline": "スライド3見出し", "point": "要点" }}
    ],
    "hashtags": ["#..."]
  }},
  "twitter": {{
    "posts": [
      {{ "variant": 1, "text": "140文字以内の投稿文", "char_count": 0 }},
      {{ "variant": 2, "text": "...", "char_count": 0 }},
      {{ "variant": 3, "text": "...", "char_count": 0 }}
    ]
  }},
  "pinterest": {{
    "pin_title": "120文字以内のタイトル",
    "description": "500文字以内の説明文",
    "image_direction": "推奨デザイン・レイアウト案",
    "keywords": ["キーワード1", "キーワード2"]
  }}
}}

再度強調: JSON以外の言葉や説明は出力しないこと。
"""

    def _extract_json(self, text: str) -> Optional[Dict[str, any]]:
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            logger.warning("JSON解析に失敗しました。レスポンス: %s", text[:2000])
            return None

    def _fallback_pack(
        self,
        title: str,
        article_body: str,
        headings: Optional[List[str]],
        blog_url: Optional[str],
    ) -> Dict[str, any]:
        link = blog_url or "【ブログのリンク】"
        first_heading = headings[0] if headings else title
        excerpt = self._short_excerpt(article_body, limit=120)

        return {
            "tiktok_short": {
                "title": title[:15],
                "hook": f"{first_heading} を60秒でチェック！",
                "script": [
                    {"shot": 1, "caption": "キーワードを紹介", "voiceover": excerpt[:60]},
                    {
                        "shot": 2,
                        "caption": "押さえておきたいポイント",
                        "voiceover": "ポイントを3つに絞って一言ずつコメント。",
                    },
                    {"shot": 3, "caption": "続きは概要欄へ", "voiceover": f"詳しくは {link} から。"},
                ],
                "cta": f"続きはプロフィールのリンクから！",
                "hashtags": ["#学び", "#最新情報"],
            },
            "youtube_short": {
                "title": f"{first_heading[:25]} | 60秒まとめ",
                "narration": [
                    f"今日は「{first_heading}」のポイントをギュッと紹介します。",
                    excerpt[:70],
                    f"もっと詳しく知りたい方は {link} へ。",
                ],
                "overlay_text": ["ポイント①", "ポイント②", "ポイント③"],
                "cta": f"概要欄の {link} から確認できます！",
                "notes": "明るめのBGM、テンポ良い字幕とシネマティックなトランジション。",
            },
            "instagram": {
                "caption": f"{title}\n\n{excerpt}\n\n続きはプロフィールのリンクからどうぞ👉 {link}",
                "carousel_outline": [
                    {"page": 1, "headline": "導入", "point": first_heading},
                    {"page": 2, "headline": "要点1", "point": "重要な学びやデータを1つ"},
                    {"page": 3, "headline": "要点2", "point": "活用アイデアやメリット"},
                ],
                "hashtags": ["#インプット", "#情報収集", "#学びの時間"],
            },
            "twitter": {
                "posts": [
                    {
                        "variant": 1,
                        "text": f"{first_heading} をサクッと解説。{excerpt[:60]} 続きは {link} でチェック！",
                        "char_count": 0,
                    },
                    {
                        "variant": 2,
                        "text": f"気になるテーマ: {title}。押さえておきたいのはこの3つ👉 {link}",
                        "char_count": 0,
                    },
                    {
                        "variant": 3,
                        "text": f"最新トレンドを1分レビュー。「{first_heading}」。詳細は {link}",
                        "char_count": 0,
                    },
                ]
            },
            "pinterest": {
                "pin_title": f"{first_heading} のまとめ",
                "description": f"{excerpt}\n\n保存しておけばいつでも見返せます。続きは {link}",
                "image_direction": "縦長2:3比率。冒頭キーワード＋3ポイントを箇条書きにしたデザイン。",
                "keywords": ["学び", "まとめ", "最新情報"],
            },
        }

    def _write_markdowns(self, output_dir: Path, pack: Dict[str, any]) -> Dict[str, str]:
        files: Dict[str, str] = {}

        # Short video script
        video_lines = ["# TikTok ショート動画案", ""]
        tiktok = pack.get("tiktok_short", {})
        if tiktok:
            video_lines.append(f"**タイトル**: {tiktok.get('title', '')}")
            video_lines.append(f"**フック**: {tiktok.get('hook', '')}")
            video_lines.append("")
            for shot in tiktok.get("script", []):
                video_lines.append(f"- ショット{shot.get('shot')}: {shot.get('caption')} / {shot.get('voiceover')}")
            video_lines.append("")
            video_lines.append(f"CTA: {tiktok.get('cta', '')}")
            tags = " ".join(f"#{tag.lstrip('#')}" for tag in tiktok.get("hashtags", []))
            if tags:
                video_lines.append(f"ハッシュタグ: {tags}")
            video_lines.append("")

        video_lines.append("# YouTube Shorts 用ナレーション")
        youtube = pack.get("youtube_short", {})
        if youtube:
            video_lines.append(f"**タイトル**: {youtube.get('title', '')}")
            video_lines.append("")
            for idx, narration in enumerate(youtube.get("narration", []), 1):
                video_lines.append(f"{idx}. {narration}")
            video_lines.append("")
            overlays = youtube.get("overlay_text", [])
            if overlays:
                video_lines.append("オーバーレイテキスト:")
                for idx, text in enumerate(overlays, 1):
                    video_lines.append(f"- {idx}枚目: {text}")
                video_lines.append("")
            if youtube.get("notes"):
                video_lines.append(f"Notes: {youtube['notes']}")

        video_path = output_dir / "short_video_scripts.md"
        video_path.write_text("\n".join(video_lines), encoding="utf-8")
        files["short_video"] = str(video_path)

        # Instagram caption
        instagram = pack.get("instagram", {})
        if instagram:
            insta_lines = ["# Instagram 投稿案", "", instagram.get("caption", "")]
            insta_lines.append("")
            insta_lines.append("## カルーセル構成")
            for slide in instagram.get("carousel_outline", []):
                insta_lines.append(f"- {slide.get('page')}枚目: {slide.get('headline')} → {slide.get('point')}")
            insta_lines.append("")
            tags = " ".join(f"#{tag.lstrip('#')}" for tag in instagram.get("hashtags", []))
            if tags:
                insta_lines.append(f"ハッシュタグ: {tags}")
            insta_path = output_dir / "instagram_caption.md"
            insta_path.write_text("\n".join(insta_lines), encoding="utf-8")
            files["instagram"] = str(insta_path)

        # Twitter variants
        twitter = pack.get("twitter", {}).get("posts", [])
        if twitter:
            tw_lines = []
            for post in twitter:
                text = post.get("text", "")
                char_count = len(text)
                tw_lines.append(f"Variant {post.get('variant')}: ({char_count}文字)")
                tw_lines.append(text)
                tw_lines.append("")
            twitter_path = output_dir / "twitter_posts.txt"
            twitter_path.write_text("\n".join(tw_lines), encoding="utf-8")
            files["twitter"] = str(twitter_path)

        # Pinterest
        pinterest = pack.get("pinterest", {})
        if pinterest:
            pin_lines = [
                "# Pinterest ピン案",
                "",
                f"タイトル: {pinterest.get('pin_title', '')}",
                "",
                "説明文:",
                pinterest.get("description", ""),
                "",
                f"画像方向のヒント: {pinterest.get('image_direction', '')}",
                "",
                "キーワード: " + ", ".join(pinterest.get("keywords", [])),
            ]
            pin_path = output_dir / "pinterest_pin.md"
            pin_path.write_text("\n".join(pin_lines), encoding="utf-8")
            files["pinterest"] = str(pin_path)

        return files


__all__ = ["SocialContentGenerator"]
