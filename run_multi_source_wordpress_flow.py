#!/usr/bin/env python3
"""
マルチソース AI情報連携記事生成・投稿フロー

1. 複数の情報源からAI関連の最新情報を収集
   - Reddit (r/MachineLearning, r/artificial等)
   - Hacker News
   - GitHub Trending
   - RSS/Atomフィード
2. 情報を分析して記事トピックを生成
3. Gemini/GPT/Claudeで記事を生成
4. Mermaid図解とアフィリエイトリンクを追加
5. WordPressに自動投稿

使用方法:
    python run_multi_source_wordpress_flow.py
    python run_multi_source_wordpress_flow.py --interactive
    python run_multi_source_wordpress_flow.py "カスタムトピック"
"""

import os
import sys
import logging
import argparse
import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List


# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from src.collectors.multi_source_collector import MultiSourceCollector
    from src.collectors.google_search_enhancer import GoogleSearchEnhancer
    from src.publishers.wordpress_publisher import WordPressPublisher, WordPressMetadata
    from src.generators.ai_image_generator import AIImageGenerator
    from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
    from src.config import WordPressConfig
    from src.utils.affiliate_helper import generate_ai_affiliate_recommendations, AffiliateRecommendation, AffiliateSelection
    from src.utils.social_content_generator import SocialContentGenerator
    from src.marketing.marketing_assistant import MarketingAssistant
    from src.publishers.sns_publisher import SNSPublisher
    from dotenv import load_dotenv
    from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator

except ImportError as e:
    print(f"必要なモジュールが見つかりません: {e}", file=sys.stderr)
    print("プロジェクトの構造が正しいか、依存関係がインストールされているか確認してください。", file=sys.stderr)
    sys.exit(1)

# 環境変数を読み込み
load_dotenv()

# ロガー設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BLOG_TYPE_ENV_SUFFIX = {
    'ai': 'AI_NEWS',
    'gaming': 'GAMING_DEVICES',
    'lifestyle': 'LIFESTYLE_DEALS',
    'note': 'NOTE_MANUAL',
    'rakuten_room': 'RAKUTEN_ROOM',
    'premium': 'PREMIUM_CONTENT'
}

BLOG_TYPE_LABELS = {
    'ai': 'AI blog',
    'gaming': 'Gaming blog',
    'lifestyle': '生活お得情報ブログ',
    'note': 'note（手動投稿用）',
    'rakuten_room': '楽天ルーム',
    'premium': '有料コンテンツ'
}

BLOG_TYPE_BRIEFS = {
    'ai': 'Focus on 2025-ready AI innovations, enterprise adoption stories, and trustworthy technical analysis.',
    'gaming': 'Cover 2025 gaming releases, platform roadmaps, hardware upgrades, and community sentiment for players.',
    'lifestyle': 'Create practical lifestyle content focusing on money-saving tips, product reviews, daily life hacks, and smart shopping guides for Japanese readers.',
    'note': 'Create clean, readable content for manual posting to note platform without affiliate links or complex formatting.',
    'rakuten_room': 'Generate product-focused content for Rakuten Room affiliate posts with engaging product descriptions.',
    'premium': 'Create high-value premium content for monetization platforms like note and Coconala with practical insights and actionable advice.'
}

class MultiSourceWordPressFlow:
    """マルチソース情報連携 WordPress 投稿フロー"""
    
    def __init__(self, provider: str = "gemini", blog_type: str = "ai"):
        """Initialize flow for the selected provider and blog type."""
        self.provider = provider
        self.blog_type = blog_type if blog_type in BLOG_TYPE_ENV_SUFFIX else "ai"
        self.blog_label = BLOG_TYPE_LABELS[self.blog_type]
        self.blog_brief = BLOG_TYPE_BRIEFS[self.blog_type]

        self.info_collector = MultiSourceCollector(focus=self.blog_type)
        self.google_enhancer = GoogleSearchEnhancer()

        if provider == "gemini":
            self.article_generator = GeminiArticleGenerator(blog_type=blog_type)
        elif provider in ("claude4", "claude"):
            self.article_generator = Claude4ArticleGenerator(blog_type=blog_type)
        else:
            logger.warning("Provider '%s' is not supported. Falling back to Gemini.", provider)
            self.article_generator = GeminiArticleGenerator(blog_type=blog_type)

        enable_images = os.getenv('ENABLE_IMAGE_GENERATION', 'false').lower() in {'1', 'true', 'yes'}
        if enable_images:
            try:
                self.image_generator = AIImageGenerator()
                logger.info('AI image generator initialised successfully')
            except Exception as exc:
                logger.warning('AI image generator unavailable: %s', exc)
                self.image_generator = None
        else:
            self.image_generator = None
            logger.info('AI image generator disabled via configuration (ENABLE_IMAGE_GENERATION=false)')

        self.wordpress_config = self._build_wordpress_config()
        # note手動投稿、楽天ルーム、有料コンテンツ選択時はWordPressPublisherを初期化しない
        if self.blog_type not in ["note", "rakuten_room", "premium"]:
            self.wordpress_publisher = WordPressPublisher(self.wordpress_config)
        else:
            self.wordpress_publisher = None
        self.last_post_id = None
        self.affiliate_recommendation: Optional[AffiliateRecommendation] = None
        self.affiliate_recommendations: List[AffiliateSelection] = []
        self.last_article_result = None  # 最後に生成された記事結果を保存
        self.inline_link_count = 0
        self.social_generator: Optional[SocialContentGenerator] = None
        self.social_outputs: Optional[Dict[str, str]] = None

        # マーケティング支援とSNS投稿の初期化
        self.marketing_assistant = MarketingAssistant()
        self.sns_publisher = SNSPublisher()

        logger.info(
            "Multi-source WordPress flow ready (provider: %s, blog: %s)",
            self.provider,
            self.blog_label
        )

    def _build_wordpress_config(self) -> WordPressConfig:
        """Resolve WordPress credentials for the active blog."""
        suffix = BLOG_TYPE_ENV_SUFFIX.get(self.blog_type, "AI_NEWS")
        url = os.getenv(f"WORDPRESS_URL_{suffix}") or os.getenv("WP_URL")
        username = os.getenv(f"WORDPRESS_USERNAME_{suffix}") or os.getenv("WP_USERNAME")
        password = os.getenv(f"WORDPRESS_APP_PASSWORD_{suffix}") or os.getenv("WP_PASSWORD")
        post_status = os.getenv("WORDPRESS_POST_STATUS", "draft")

        missing = [
            name for name, value in (
                ("url", url),
                ("username", username),
                ("password", password)
            ) if not value
        ]
        if missing and self.blog_type not in ["rakuten_room", "premium"]:
            logger.warning(
                "Missing WordPress credentials (%s) for %s", ", ".join(missing), self.blog_label
            )

        return WordPressConfig(
            url=url,
            username=username,
            password=password,
            post_status=post_status,
            blog_type=self.blog_type
        )

    def _share_to_sns(self, title: str, content: str, post_url: str, price: int = 0):
        """SNSへ記事をシェアする（自動マーケティング）"""
        enable_sns = os.getenv('ENABLE_SNS_AUTO_POST', 'true').lower() in {'1', 'true', 'yes'}

        if not enable_sns:
            logger.info("SNS自動投稿は無効化されています")
            return

        if not self.sns_publisher or not self.sns_publisher.is_configured:
            logger.warning("SNS Publisher is not configured. Skipping SNS post.")
            return

        logger.info("🚀 SNSへの自動投稿プロセスを開始...")

        try:
            # マーケティングコピーの生成
            marketing_result = self.marketing_assistant.generate_marketing_assistance(
                content=content,
                title=title,
                price=price,
                platform="wordpress"
            )

            # Twitter用のコンテンツを取得
            twitter_content = next((c for c in marketing_result.social_media_content if c.platform == 'twitter'), None)

            if twitter_content:
                # ハッシュタグを付与
                hashtags = " ".join(twitter_content.hashtags)
                post_text = f"{twitter_content.post_text}\n\n{hashtags}\n\n{post_url}"

                # 投稿実行
                self.sns_publisher.post_text(post_text)
            else:
                logger.warning("Twitter用のコンテンツが生成されませんでした")

        except Exception as e:
            logger.error(f"SNSシェア中にエラー: {e}", exc_info=True)

    def _add_disclaimer_link(self, content: str) -> str:
        """記事の最後に免責事項リンクを追加（デフォルトで無効化）"""
        enable_disclaimer = os.getenv('ENABLE_DISCLAIMER_LINK', 'false').lower() in {'1', 'true', 'yes'}
        
        if not enable_disclaimer:
            logger.debug("免責事項リンクは無効に設定されています")
            return content
        
        # note、楽天ルーム、有料コンテンツの場合はスキップ
        if self.blog_type in ['note', 'rakuten_room', 'premium']:
            logger.debug(f"免責事項リンクは{self.blog_type}では無効です")
            return content
        
        try:
            logger.info("📋 記事に免責事項リンクを追加中...")
            
            # 免責事項リンクセクション
            disclaimer_section = """

---

**⚠️ 免責事項**: 本記事はAI技術を活用して生成されています。情報の正確性については保証できませんので、重要な判断をされる際は必ず専門家や一次情報源をご確認ください。詳しくは[免責事項ページ](/disclaimer/)をご覧ください。
"""
            
            # 記事の最後に追加
            updated_content = content.rstrip() + "\n" + disclaimer_section
            
            logger.info("✅ 免責事項リンクを追加しました")
            
            return updated_content
            
        except Exception as e:
            logger.warning(f"免責事項リンク追加中にエラー: {e}")
            return content
    
    def _insert_game_server_template(self, content: str) -> str:
        """ゲーミング記事にゲームサーバーテンプレートを挿入（記事の最後）"""
        # ゲーミングブログでない場合はスキップ
        if self.blog_type != "gaming":
            return content
        
        enable_game_server = os.getenv('ENABLE_GAME_SERVER_TEMPLATE', 'true').lower() in {'1', 'true', 'yes'}
        
        if not enable_game_server:
            logger.debug("ゲームサーバーテンプレート挿入は無効に設定されています")
            return content
        
        try:
            logger.info("🎮 ゲームサーバーテンプレートを記事の最後に挿入中...")
            
            # ゲームサーバーテンプレート
            game_server_section = """

---

## 🎮 マルチプレイゲームを快適に楽しむなら

ゲームサーバーを立てて友達とマルチプレイを楽しみたい方におすすめのレンタルサーバーをご紹介！

### 🔰 初心者におすすめ

**XServer GAMEs** - サーバー知識不要で簡単セットアップ！
- 月額1,150円〜（2GBプラン）
- ワンクリックでゲームサーバー構築
- マイクラ、ARK、Rust、Terraria等に対応

<a href="https://px.a8.net/svt/ejp?a8mat=45E3Q2+BTP2XU+CO4+3H18R6" rel="nofollow">サーバーの知識不要！簡単にマルチプレイを始められる『XServer GAMEs』</a>
<img border="0" width="1" height="1" src="https://www10.a8.net/0.gif?a8mat=45E3Q2+BTP2XU+CO4+3H18R6" alt="">

### ⚡ 高性能重視

**XServer VPS for Game** - 処理性能No.1の本格派！
- 月額1,150円〜（2GBプラン）
- 高速起動で快適プレイ
- カスタマイズ性が高く上級者にも対応

<a href="https://px.a8.net/svt/ejp?a8mat=45E3Q2+BSI7QA+CO4+2NBPO2" rel="nofollow">処理性能No.1！快適なゲーム環境なら「XServer VPS for Game」</a>
<img border="0" width="1" height="1" src="https://www16.a8.net/0.gif?a8mat=45E3Q2+BSI7QA+CO4+2NBPO2" alt="">

### 🛠️ 安定性重視

**さくらのVPS** - 老舗の信頼性とカスタマイズ性
- 月額1,738円〜（2GBプラン）
- 20年以上の運用実績
- 豊富なOS選択肢で自由度が高い

<a href="https://px.a8.net/svt/ejp?a8mat=3BHYIS+5CWJ3E+D8Y+CATCY" rel="nofollow">さくらのVPS</a>
<img border="0" width="1" height="1" src="https://www12.a8.net/0.gif?a8mat=3BHYIS+5CWJ3E+D8Y+CATCY" alt="">

### 💰 コスト重視

**KAGOYA CLOUD VPS** - 柔軟な料金体系
- 月額1,540円〜（2GBプラン）
- 時間課金制も選択可能
- 必要な時だけ使える経済的なプラン

<a href="https://px.a8.net/svt/ejp?a8mat=45E3Q2+CNGR6Q+7YE+NY1YA" rel="nofollow">カゴヤ・ジャパンのVPS</a>
<img border="0" width="1" height="1" src="https://www19.a8.net/0.gif?a8mat=45E3Q2+CNGR6Q+7YE+NY1YA" alt="">

### 👥 プレイ人数別推奨スペック

- **2-4人**: 2GBプラン
- **5-10人**: 4GBプラン
- **10-20人**: 8GBプラン

友達と一緒に快適なマルチプレイ環境を構築しましょう！🎯

---

"""
            
            # 記事の最後に追加（単純に末尾に追加）
            updated_content = content.rstrip() + "\n\n" + game_server_section
            
            logger.info("✅ ゲームサーバーテンプレートを記事の最後に挿入しました")
            
            return updated_content
            
        except Exception as e:
            logger.warning(f"ゲームサーバーテンプレート挿入中にエラー: {e}")
            return content
    
    def _insert_mid_article_affiliate(self, title: str, content: str, context: str = "") -> str:
        """記事の途中（70%地点）にアフィリエイト商品を自然に挿入する"""
        enable_mid_affiliate = os.getenv('ENABLE_MID_ARTICLE_AFFILIATE', 'true').lower() in {'1', 'true', 'yes'}
        
        # note手動投稿と有料コンテンツの場合はアフィリエイトをオフ
        if self.blog_type in ['note', 'premium']:
            logger.debug(f"途中アフィリエイト挿入は{self.blog_type}では無効です")
            return content
        
        if not enable_mid_affiliate:
            logger.debug("途中アフィリエイト挿入は無効に設定されています")
            return content
        
        try:
            logger.info("🎯 記事途中への自然なアフィリエイト挿入を準備中...")
            
            # アフィリエイト商品を生成
            recommendation = generate_ai_affiliate_recommendations(title, content, self.blog_type)
            
            if not recommendation or not recommendation.selections:
                logger.warning("途中挿入用のアフィリエイト商品が生成されませんでした")
                # フォールバック: 固定の文中アフィリエイトを生成
                logger.info("🔄 フォールバック文中アフィリエイトを生成中...")
                return self._insert_fallback_mid_affiliate(content, title)
            
            # 最適な挿入位置を検出
            insert_position = self._find_optimal_mid_position(content)
            
            # 装飾されたアフィリエイトセクションを作成
            mid_section = self._create_decorated_mid_affiliate_section(
                recommendation.selections[:3],  # 最大3商品
                title
            )
            
            # 記事に挿入
            updated_content = self._insert_at_position(content, mid_section, insert_position)
            
            logger.info("✅ 記事途中にアフィリエイトを挿入: %d商品", len(recommendation.selections[:3]))
            for i, selection in enumerate(recommendation.selections[:3], 1):
                logger.info("   %d. %s", i, selection.product.name)
            
            return updated_content
            
        except Exception as e:
            logger.warning(f"途中アフィリエイト挿入中にエラー: {e}")
            return content
    
    def _find_optimal_mid_position(self, content: str, target_ratio: float = 0.7) -> int:
        """記事の最適な挿入位置（指定%地点付近の見出し）を検出
        
        Args:
            content: 記事コンテンツ
            target_ratio: 挿入位置の比率（0.0-1.0）。デフォルトは0.7（70%地点）
        """
        lines = content.split('\n')
        target_position = int(len(lines) * target_ratio)
        
        # 前後10行の範囲で見出しを探す
        for offset in range(0, 11):
            # まず後ろを探す
            check_pos = target_position + offset
            if check_pos < len(lines) and lines[check_pos].startswith('## '):
                return check_pos
            
            # 次に前を探す
            check_pos = target_position - offset
            if check_pos >= 0 and lines[check_pos].startswith('## '):
                return check_pos
        
        # 見出しが見つからない場合は70%地点をそのまま使用
        return target_position
    
    def _create_decorated_mid_affiliate_section(self, selections: List, article_title: str) -> str:
        """装飾された途中アフィリエイトセクションを作成"""
        # 記事タイトルからトピックを抽出
        topic = self._extract_topic_from_title(article_title)
        
        lines = [
            "",
            "---",
            "",
            "## 💡 おすすめの関連ツール・商品",
            "",
            f"ここまで{topic}について解説してきましたが、実際に始める際には以下のツールや商品が特に役立ちます：",
            ""
        ]
        
        for i, selection in enumerate(selections, 1):
            product = selection.product
            
            # 商品セクション
            lines.append(f"### {i}. {product.name}")
            lines.append("")
            
            # 説明文
            if product.blurb:
                lines.append(f"**{product.blurb}**")
                lines.append("")
            
            # 特徴リスト
            if product.bullets:
                lines.append("**主な特徴：**")
                for bullet in product.bullets[:3]:
                    lines.append(f"- ✅ {bullet}")
                lines.append("")
            
            # リンクボタン風
            lines.append(f"👉 **[{product.name}の詳細を見る]({selection.link_url})**")
            lines.append("")
        
        lines.extend([
            "> 💡 **ヒント**: これらのツールを活用することで、より効率的に作業を進めることができます。",
            "",
            "---",
            ""
        ])
        
        return '\n'.join(lines)
    
    def _extract_topic_from_title(self, title: str) -> str:
        """記事タイトルからトピックを抽出"""
        # 「〜の方法」「〜について」などを除去してトピックを抽出
        topic = title
        
        # 不要な部分を削除
        remove_patterns = [
            'の方法', 'について', 'とは', '完全ガイド', '徹底解説',
            '入門', '初心者向け', '2025年', '最新', '！', '？'
        ]
        
        for pattern in remove_patterns:
            topic = topic.replace(pattern, '')
        
        # 長すぎる場合は最初の15文字まで
        if len(topic) > 15:
            topic = topic[:15] + '...'
        
        return topic.strip()
    
    def _insert_at_position(self, content: str, section: str, position: int) -> str:
        """指定位置にセクションを挿入"""
        lines = content.split('\n')
        
        # 位置を調整（範囲外チェック）
        insert_pos = min(position, len(lines))
        
        # 挿入
        lines.insert(insert_pos, section)
        
        return '\n'.join(lines)
    
    def _enrich_with_affiliate(self, title: str, content: str, context: str = "") -> Tuple[str, Optional[AffiliateRecommendation]]:
        """AI多様性機能を使ってアフィリエイト商品を推薦し、記事にCTAブロックを挿入する。"""
        # 環境変数で文末アフィリエイトが無効化されている場合はスキップ
        enable_end_affiliate = os.getenv('ENABLE_END_ARTICLE_AFFILIATE', 'true').lower() in {'1', 'true', 'yes'}
        
        if not enable_end_affiliate:
            logger.info("🚫 文末アフィリエイトは無効化されています")
            return content, None
        
        # note手動投稿と有料コンテンツの場合はアフィリエイトをオフ
        if self.blog_type in ['note', 'premium']:
            logger.info(f"🚫 {self.blog_type}ではアフィリエイトを無効化しています")
            return content, None
        
        logger.info("🤖 AI多様性機能でアフィリエイト商品を生成中...")
        recommendation = generate_ai_affiliate_recommendations(title, content, self.blog_type)
        
        if not recommendation:
            logger.warning("AI多様性機能でアフィリエイト商品の生成に失敗しました")
            # フォールバック: 固定のアフィリエイトセクションを生成
            logger.info("🔄 フォールバックアフィリエイトセクションを生成中...")
            fallback_content = self._generate_fallback_affiliate_section(title, content)
            return fallback_content, None

        updated_content = self._inject_affiliate_section(content, recommendation.section_markdown)
        if updated_content != content:
            logger.info("✅ AI推薦アフィリエイトセクションを挿入: %d商品", len(recommendation.selections))
            for i, selection in enumerate(recommendation.selections[:3], 1):
                logger.info("   %d. %s", i, selection.product.name)
        else:
            logger.debug("アフィリエイトセクションの挿入をスキップ")
        return updated_content, recommendation

    def _generate_social_assets(
        self,
        title: str,
        content: str,
        slug: str,
        blog_url: Optional[str] = None
    ) -> Optional[Dict[str, str]]:
        """Generate SNS distribution assets when enabled."""
        flag = os.getenv('ENABLE_SOCIAL_BOOST') or os.getenv('ENABLE_SOCIAL_PACK') or os.getenv('ENABLE_SOCIAL_BROADCAST')
        if not flag or flag.lower() not in {'1', 'true', 'yes'}:
            return None

        try:
            if not self.social_generator:
                output_root = os.getenv('SOCIAL_OUTPUT_DIR', 'output/social')
                self.social_generator = SocialContentGenerator(output_root=output_root)
            headings = self._extract_article_headings(content)
            hero_hint = self._extract_first_image_hint(content)
            self.social_outputs = self.social_generator.generate_social_pack(
                title=title,
                article_body=content,
                slug=slug,
                headings=headings,
                hero_image_hint=hero_hint,
                blog_url=blog_url,
            )
            return self.social_outputs
        except Exception as exc:  # pragma: no cover
            logger.warning("ソーシャル拡散用コンテンツの生成に失敗しました: %s", exc)
            return None

    def _extract_article_headings(self, content: str, limit: int = 6) -> List[str]:
        """Extract top-level headings for social content prompts."""
        headings: List[str] = []
        for line in content.splitlines():
            match = re.match(r'^##\s+(.*)', line.strip())
            if match:
                heading = match.group(1).strip()
                if heading:
                    headings.append(heading)
                    if len(headings) >= limit:
                        break
        return headings

    def _extract_first_image_hint(self, content: str) -> Optional[str]:
        """Return the first Markdown image reference as a hint."""
        match = re.search(r'!\[(.*?)\]\((.*?)\)', content)
        if not match:
            return None
        alt = (match.group(1) or "").strip()
        src = (match.group(2) or "").strip()
        if alt and src:
            return f"{alt} ({src})"
        return src or alt

    def _add_diagrams_if_enabled(self, title: str, content: str) -> str:
        """図解生成が有効な場合、記事に図解を追加する"""
        enable_diagrams = os.getenv('ENABLE_DIAGRAM_GENERATION', 'false').lower() in {'1', 'true', 'yes'}
        
        if not enable_diagrams:
            logger.debug("図解生成は無効に設定されています")
            return content
        
        try:
            from src.generators.diagram_generator import DiagramGenerator
            
            logger.info("🎨 記事に適した図解を生成中...")
            diagram_generator = DiagramGenerator()
            diagrams = diagram_generator.generate_diagrams_for_article(title, content, max_diagrams=2)
            
            if diagrams:
                enhanced_content = diagram_generator.insert_diagrams_into_article(content, diagrams)
                logger.info(f"✅ {len(diagrams)}個の図解を記事に追加しました")
                return enhanced_content
            else:
                logger.info("この記事には適切な図解が見つかりませんでした")
                return content
                
        except Exception as e:
            logger.warning(f"図解生成中にエラーが発生しました: {e}")
            return content
    
    def _add_ai_images_if_enabled(self, title: str, content: str, wordpress_publisher=None) -> str:
        """AI画像生成が有効な場合、DALL-E 3で画像を生成して記事に挿入する
        
        Args:
            title: 記事タイトル
            content: 記事コンテンツ
            wordpress_publisher: WordPressPublisherインスタンス（画像アップロード用、Noneの場合はローカル保存）
        
        Returns:
            画像が挿入された記事コンテンツ
        """
        enable_images = os.getenv('ENABLE_IMAGE_GENERATION', 'false').lower() in {'1', 'true', 'yes'}
        
        if not enable_images:
            logger.debug("AI画像生成は無効に設定されています")
            return content
        
        # 画像生成器が初期化されていない場合は動的に初期化
        if not self.image_generator:
            try:
                logger.info("🔧 AI画像生成器を初期化中...")
                self.image_generator = AIImageGenerator()
                logger.info("✅ AI画像生成器を初期化しました")
            except Exception as exc:
                logger.warning(f"⚠️ AI画像生成器の初期化に失敗しました: {exc}")
                return content
        
        try:
            logger.info("🖼️ AI画像を生成中...")
            
            # 記事内容から画像プロンプトを生成
            num_images = int(os.getenv('NUM_IMAGES_PER_ARTICLE', '3'))
            prompts = self.image_generator.generate_image_prompts(title, content, num_images=num_images)
            
            if not prompts:
                logger.warning("画像プロンプトの生成に失敗しました")
                return content
            
            logger.info(f"📝 {len(prompts)}個の画像プロンプトを生成しました")
            for i, prompt in enumerate(prompts, 1):
                logger.info(f"   {i}. {prompt['title']}")
            
            # AI画像を生成
            images = self.image_generator.generate_images(prompts)
            
            if images:
                # note手動投稿の場合はローカルに保存
                if self.blog_type in ["note", "rakuten_room", "premium"] or wordpress_publisher is None:
                    logger.info("📁 画像をローカルに保存中...")
                    enhanced_content = self._insert_images_locally(content, images, title)
                else:
                    # WordPressの場合はアップロード
                    enhanced_content = self.image_generator.insert_images_into_content(
                        content, 
                        images, 
                        wordpress_uploader=wordpress_publisher
                    )
                
                logger.info(f"✅ {len(images)}個のAI画像を記事に追加しました")
                return enhanced_content
            else:
                logger.warning("AI画像の生成に失敗しました")
                return content
                
        except Exception as e:
            logger.warning(f"AI画像生成中にエラーが発生しました: {e}")
            return content
    
    def _insert_images_locally(self, content: str, images: List[Dict], title: str) -> str:
        """画像をローカルに保存して記事に挿入
        
        Args:
            content: 記事コンテンツ
            images: 画像データのリスト
            title: 記事タイトル
            
        Returns:
            画像が挿入された記事コンテンツ
        """
        try:
            import base64
            from pathlib import Path
            
            # 画像保存ディレクトリを作成
            image_dir = Path(f"output/{self.blog_type}_articles/images")
            image_dir.mkdir(parents=True, exist_ok=True)
            
            # タイムスタンプを生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 記事を見出しで分割
            sections = content.split('\n## ')
            
            # 画像を挿入
            for i, image_info in enumerate(images):
                # 画像をファイルに保存
                image_filename = f"{timestamp}_{i+1}.png"
                image_path = image_dir / image_filename
                
                # 画像データを取得（image_dataキーの中にある）
                image_data = image_info.get('image_data')
                if not image_data:
                    logger.warning(f"画像{i+1}のデータが見つかりません")
                    continue
                
                # バイナリデータとして保存
                try:
                    with open(image_path, 'wb') as f:
                        if isinstance(image_data, bytes):
                            # バイナリデータの場合
                            f.write(image_data)
                        elif isinstance(image_data, str):
                            # Base64文字列の場合
                            image_bytes = base64.b64decode(image_data)
                            f.write(image_bytes)
                        else:
                            logger.warning(f"画像{i+1}のデータ形式が不明です: {type(image_data)}")
                            continue
                    
                    logger.info(f"✅ 画像を保存しました: {image_path}")
                except Exception as e:
                    logger.error(f"画像{i+1}の保存に失敗: {e}")
                    continue
                
                # 相対パスを生成
                relative_path = f"images/{image_filename}"
                
                # 画像のタイトルと説明（image_infoから取得）
                img_title = image_info.get('title', f'画像{i+1}')
                img_alt = image_info.get('description', img_title)
                
                # Markdown形式で画像を挿入
                image_markdown = f"\n\n![{img_alt}]({relative_path})\n*{img_title}*\n\n"
                
                # 適切なセクションに挿入
                if i < len(sections) - 1:
                    sections[i + 1] = image_markdown + sections[i + 1]
            
            # セクションを結合
            enhanced_content = '\n## '.join(sections)
            
            logger.info(f"✅ {len(images)}個の画像をローカルに保存しました: {image_dir}")
            
            return enhanced_content
            
        except Exception as e:
            logger.error(f"画像のローカル保存中にエラー: {e}", exc_info=True)
            return content

    def _fact_check_if_enabled(self, title: str, content: str) -> Tuple[str, Dict]:
        """ファクトチェックが有効な場合、記事の事実確認と修正を行う"""
        enable_fact_check = os.getenv('ENABLE_FACT_CHECK', 'false').lower() in {'1', 'true', 'yes'}
        
        if not enable_fact_check:
            logger.debug("ファクトチェックは無効に設定されています")
            return content, {'checked': False}
        
        try:
            from src.validators.fact_checker import FactChecker
            
            logger.info("🔍 Claude 4.5でファクトチェック中...")
            fact_checker = FactChecker()
            corrected_content, result = fact_checker.check_and_correct_facts(title, content)
            
            if result.get('corrections', 0) > 0:
                logger.info(f"✅ ファクトチェック完了: {result['corrections']}箇所を修正")
            else:
                logger.info("✅ ファクトチェック完了: 修正不要")
            
            return corrected_content, result
            
        except Exception as e:
            logger.warning(f"ファクトチェック中にエラーが発生しました: {e}")
            return content, {'checked': False, 'error': str(e)}
    
    def _enhance_with_google_search(self, results: Dict[str, Any], custom_topic: Optional[str] = None) -> str:
        """Google検索で情報を補強（オプション）"""
        enable_google_search = os.getenv('ENABLE_GOOGLE_SEARCH', 'false').lower() in {'1', 'true', 'yes'}
        
        if not enable_google_search:
            logger.debug("Google検索は無効に設定されています")
            return ""
        
        try:
            summary = results.get('summary', {})
            top_keywords = summary.get('top_keywords', [])
            
            if not top_keywords:
                logger.debug("トップキーワードが見つかりません")
                return ""
            
            logger.info("🔍 Google検索で追加情報を収集中...")
            google_data = self.google_enhancer.enhance_with_google_search(
                top_keywords, 
                custom_topic,
                max_results_per_keyword=3
            )
            
            if google_data.get('enabled') and google_data.get('results'):
                google_context = self.google_enhancer.format_google_results_for_context(google_data)
                logger.info(f"✅ Google検索完了: {len(google_data['results'])}件の追加情報")
                return google_context
            else:
                return ""
                
        except Exception as e:
            logger.warning(f"Google検索エラー: {e}")
            return ""
    
    def _generate_categories_and_tags(self, title: str, content: str) -> tuple[list[str], list[str]]:
        """記事タイトルと内容からカテゴリーとタグを自動生成（SEO最適化版）"""
        try:
            prompt = f"""
以下の記事のタイトルと内容から、SEOに最適なカテゴリーとタグを日本語で生成してください。

タイトル: {title}

内容:
{content[:1500]}...

【要件】
- カテゴリー: 2-3個（記事の主要テーマ）
- タグ: 10-12個（検索キーワードを意識した具体的なタグ）
  * メインキーワード（2-3個）
  * 関連技術・ツール名（3-4個）
  * ユーザーの検索意図（2-3個：「使い方」「比較」「おすすめ」など）
  * トレンドワード（2-3個：「2025年」「最新」など）

出力形式（必ずこの形式で）:
カテゴリー: カテゴリ1, カテゴリ2, カテゴリ3
タグ: タグ1, タグ2, タグ3, タグ4, タグ5, タグ6, タグ7, タグ8, タグ9, タグ10
"""
            
            # Gemini APIを直接使用
            import google.generativeai as genai
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            response = model.generate_content(prompt)
            
            if response and response.text:
                lines = response.text.strip().split('\n')
                categories = []
                tags = []
                
                for line in lines:
                    if line.startswith('カテゴリー:') or line.startswith('カテゴリ:'):
                        cats = line.split(':', 1)[1].strip()
                        categories = [c.strip() for c in cats.split(',') if c.strip()]
                    elif line.startswith('タグ:'):
                        tag_str = line.split(':', 1)[1].strip()
                        tags = [t.strip() for t in tag_str.split(',') if t.strip()]
                
                # フォールバック
                if not categories:
                    categories = ['AI・テック', '技術トレンド'] if self.blog_type == 'ai' else ['ゲーミング', 'デバイス']
                if not tags:
                    tags = ['AI', '技術', '最新情報', '2025年', '解説', 'おすすめ'] if self.blog_type == 'ai' else ['ゲーミング', 'デバイス', 'レビュー', 'おすすめ', '比較']
                
                logger.info(f"✅ カテゴリー生成: {categories[:3]}")
                logger.info(f"✅ タグ生成: {tags[:12]}")
                
                return categories[:3], tags[:12]
                
        except Exception as e:
            logger.warning(f"カテゴリー・タグ生成エラー: {e}")
        
        # エラー時のフォールバック（SEO最適化版）
        if self.blog_type == 'ai':
            default_categories = ['AI・テック', '技術トレンド']
            default_tags = ['AI', '人工知能', '技術', '最新情報', '2025年', '解説', 'おすすめ', '比較', '使い方', '導入事例']
        else:
            default_categories = ['ゲーミング', 'デバイス']
            default_tags = ['ゲーミング', 'ゲーミングデバイス', 'レビュー', 'おすすめ', '比較', '選び方', '2025年', '最新', 'eスポーツ', 'PC']
        
        return default_categories, default_tags
    
    def _remove_title_from_content(self, content: str, title: str) -> str:
        """コンテンツからタイトル行（# タイトル）を除去する"""
        lines = content.split('\n')
        
        # 最初の行がMarkdownのH1タイトルの場合は除去
        if lines and lines[0].strip().startswith('# '):
            # タイトルが一致するか確認
            first_line_title = lines[0].strip()[2:].strip()
            if first_line_title == title or first_line_title in title or title in first_line_title:
                # タイトル行を除去
                lines = lines[1:]
                # 空行も除去
                while lines and not lines[0].strip():
                    lines = lines[1:]
                logger.debug("コンテンツからタイトル行を除去しました")
        
        return '\n'.join(lines)
    
    def _inject_affiliate_section(self, content: str, section_markdown: str) -> str:
        """小見出しの後にアフィリエイトブロックを挿入する（改良版）"""
        if not section_markdown.strip():
            return content

        content = content.rstrip()
        section = section_markdown.strip()
        
        # まとめセクションを探す
        anchor_patterns = [
            r'^##\s*(まとめ|結論|終わり|おわり|最後に)',
            r'^###\s*(まとめ|結論|終わり|おわり|最後に)'
        ]

        lines = content.splitlines()
        summary_line = None
        
        # まとめセクションを探す
        for idx, line in enumerate(lines):
            stripped = line.strip()
            for pattern in anchor_patterns:
                if re.match(pattern, stripped, re.IGNORECASE):
                    summary_line = idx
                    break
            if summary_line is not None:
                break
        
        if summary_line is not None:
            # まとめセクションの前の小見出しを探す
            prev_heading = self._find_previous_heading_for_affiliate(lines, summary_line)
            
            if prev_heading is not None:
                # その小見出しの後の段落の終わりに挿入
                insert_pos = self._find_paragraph_end_after_heading_for_affiliate(lines, prev_heading)
                
                insertion = ['', section, '']
                lines = lines[:insert_pos] + insertion + lines[insert_pos:]
                logger.info("✅ アフィリエイトセクションを小見出し後に挿入しました")
                return '\n'.join(lines)
        
        # まとめセクションがない場合は末尾に追加
        if content:
            return f"{content}\n\n{section}\n"
        return f"{section}\n"
    
    def _find_previous_heading_for_affiliate(self, lines: List[str], before_line: int) -> Optional[int]:
        """指定行より前の最後の小見出しを探す"""
        heading_pattern = r'^##\s+[^#]'  # ## で始まる小見出し
        
        for i in range(before_line - 1, -1, -1):
            if re.match(heading_pattern, lines[i].strip()):
                return i
        
        return None
    
    def _find_paragraph_end_after_heading_for_affiliate(self, lines: List[str], heading_line: int) -> int:
        """小見出しの後の最初の段落の終わりを探す"""
        i = heading_line + 1
        
        # 空行をスキップ
        while i < len(lines) and lines[i].strip() == '':
            i += 1
        
        # 段落の終わりまで進む
        while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
            i += 1
        
        return i
    
    def _insert_fallback_mid_affiliate(self, content: str, title: str) -> str:
        """フォールバック文中アフィリエイトを挿入"""
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "diza36900-22")
        
        products = [
            {
                "name": "Raspberry Pi 5 8GB",
                "description": "最新のシングルボードコンピューター。AI開発やIoTプロジェクトに最適。",
                "features": ["ARM Cortex-A76 クアッドコア", "8GB LPDDR4X-4267 SDRAM", "デュアル4Kディスプレイ出力"]
            },
            {
                "name": "NVIDIA Jetson Nano 開発者キット",
                "description": "エッジAI開発のためのコンパクトなAIコンピューター。",
                "features": ["128コア Maxwell GPU", "4GB 64-bit LPDDR4", "AI推論性能472 GFLOPS"]
            },
            {
                "name": "Google Nest Hub Max",
                "description": "AIアシスタント搭載のスマートディスプレイ。",
                "features": ["10インチ HD タッチスクリーン", "Google アシスタント内蔵", "ビデオ通話対応"]
            }
        ]
        
        lines = content.split('\n')
        target_position = int(len(lines) * 0.7)  # 70%地点
        
        # 70%地点付近の小見出しを探す
        heading_line = None
        for offset in range(0, 11):
            # 後ろを探す
            check_pos = target_position + offset
            if check_pos < len(lines) and lines[check_pos].startswith('## '):
                heading_line = check_pos
                break
            
            # 前を探す
            check_pos = target_position - offset
            if check_pos >= 0 and lines[check_pos].startswith('## '):
                heading_line = check_pos
                break
        
        if heading_line is not None:
            # 小見出しの後の段落の終わりを探す
            insert_pos = heading_line + 1
            
            # 空行をスキップ
            while insert_pos < len(lines) and lines[insert_pos].strip() == '':
                insert_pos += 1
            
            # 段落の終わりまで進む
            while insert_pos < len(lines) and lines[insert_pos].strip() != '' and not lines[insert_pos].startswith('#'):
                insert_pos += 1
            
            # 文中アフィリエイトセクションを作成
            mid_section_lines = [
                "",
                "---",
                "",
                "## 💡 おすすめの関連ツール・商品",
                "",
                "記事の内容をより深く理解し、実践するためのおすすめツールをご紹介します。",
                ""
            ]
            
            for i, product in enumerate(products, 1):
                search_query = product["name"].replace(" ", "%20")
                amazon_link = f"https://www.amazon.co.jp/s?k={search_query}&tag={amazon_tag}"
                
                mid_section_lines.extend([
                    f"### {i}. {product['name']}",
                    "",
                    f"**{product['description']}**",
                    "",
                    "**主な特徴：**"
                ])
                
                for feature in product['features']:
                    mid_section_lines.append(f"- ✅ {feature}")
                
                mid_section_lines.extend([
                    "",
                    f"👉 **[{product['name']}の詳細を見る]({amazon_link})**",
                    ""
                ])
            
            mid_section_lines.extend([
                "> 💡 **ヒント**: これらのツールを活用することで、より効率的に作業を進めることができます。",
                "",
                "---",
                ""
            ])
            
            # 挿入
            lines = lines[:insert_pos] + mid_section_lines + lines[insert_pos:]
            logger.info("✅ フォールバック文中アフィリエイトを小見出し後に挿入しました")
        
        return '\n'.join(lines)
    
    def _generate_fallback_affiliate_section(self, title: str, content: str) -> str:
        """フォールバックアフィリエイトセクションを生成"""
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "diza36900-22")
        
        products = [
            {
                "name": "Apple MacBook Air M3",
                "description": "最新のM3チップ搭載。AI開発やクリエイティブワークに最適なノートPC。",
                "features": ["M3チップ 8コアCPU", "最大24GBユニファイドメモリ", "最大22時間のバッテリー駆動"]
            },
            {
                "name": "Dell XPS 13 Plus",
                "description": "プレミアムなデザインと高性能を両立したウルトラブック。",
                "features": ["第13世代 Intel Core プロセッサー", "13.4インチ 3.5K OLED ディスプレイ", "最大32GB LPDDR5メモリ"]
            },
            {
                "name": "ASUS ROG Zephyrus G14",
                "description": "ゲーミングとクリエイティブワークを両立するハイパフォーマンスノート。",
                "features": ["AMD Ryzen 9 7940HS", "NVIDIA GeForce RTX 4070", "14インチ 2.5K 165Hz ディスプレイ"]
            },
            {
                "name": "Logitech MX Master 3S",
                "description": "プロフェッショナル向けワイヤレスマウス。精密な作業に最適。",
                "features": ["8000DPI Darkfieldセンサー", "最大70日間のバッテリー", "USB-C高速充電"]
            },
            {
                "name": "Sony WH-1000XM5",
                "description": "業界最高クラスのノイズキャンセリング機能搭載ヘッドホン。",
                "features": ["V1プロセッサー", "最大30時間再生", "マルチポイント接続"]
            }
        ]
        
        affiliate_section = "## 関連プロダクトピックアップ\n\n"
        affiliate_section += "今回の記事に関連する、おすすめの製品をピックアップしました。より効率的な作業環境の構築にお役立てください。\n\n"
        
        for i, product in enumerate(products, 1):
            search_query = product["name"].replace(" ", "%20")
            amazon_link = f"https://www.amazon.co.jp/s?k={search_query}&tag={amazon_tag}"
            
            affiliate_section += f"### {i}. {product['name']}\n\n"
            affiliate_section += f"{product['description']}\n\n"
            affiliate_section += "**主な特徴:**\n"
            for feature in product['features']:
                affiliate_section += f"- ✅ {feature}\n"
            affiliate_section += f"\n👉 [{product['name']}の詳細を見る]({amazon_link})\n\n"
        
        # 小見出しの後に挿入
        return self._inject_affiliate_section(content, affiliate_section)
    
    def _fix_content_truncation(self, content: str, title: str) -> str:
        """記事の途切れ問題を修正"""
        
        # 記事が途中で終わっているかチェック
        if self._is_content_truncated(content):
            logger.warning("記事が途中で途切れていることを検出しました")
            
            # 適切な終了を追加
            fixed_content = self._add_proper_ending(content, title)
            logger.info("✅ 記事の終了部分を修正しました")
            return fixed_content
        
        return content
    
    def _is_content_truncated(self, content: str) -> bool:
        """記事が途中で途切れているかチェック"""
        lines = content.strip().split('\n')
        if not lines:
            return True
        
        last_line = lines[-1].strip()
        
        # 途切れのパターン
        truncation_patterns = [
            r'[。、]$',  # 句読点で終わっていない
            r'[a-zA-Z]$',  # 英字で終わっている
            r'[0-9]$',  # 数字で終わっている
            r'[（\(]',  # 開き括弧で終わっている
            r'、$',  # 読点で終わっている
        ]
        
        # まとめセクションがあるかチェック
        has_summary = any(re.match(r'^##\s*(まとめ|結論|終わり|おわり|最後に)', line.strip(), re.IGNORECASE) for line in lines)
        
        # 最後の行が不自然に短い
        is_too_short = len(last_line) < 10
        
        # 途切れパターンに一致するか
        matches_pattern = any(re.search(pattern, last_line) for pattern in truncation_patterns)
        
        return not has_summary or is_too_short or matches_pattern
    
    def _add_proper_ending(self, content: str, title: str) -> str:
        """適切な記事の終了部分を追加"""
        
        # まとめセクションがない場合は追加
        if not re.search(r'^##\s*(まとめ|結論|終わり|おわり|最後に)', content, re.MULTILINE | re.IGNORECASE):
            
            summary_section = f"""

## まとめ

今回は「{title}」について詳しく解説しました。

AI技術は日々進歩しており、私たちの生活やビジネスに大きな影響を与えています。最新の情報をキャッチアップし、適切に活用することで、より効率的で創造的な作業が可能になります。

今後もAI技術の動向に注目し、実践的な活用方法を探っていきましょう。新しい技術を恐れず、積極的に取り入れることで、未来への準備を整えることができます。

皆さんも、ぜひ今回紹介した内容を参考に、AI技術を活用してみてください。
"""
            
            content += summary_section
        
        return content

    def run_interactive_flow(self):
        """対話形式でフローを実行"""
        print("🔍 マルチソース AI情報連携記事生成フロー")
        print("=" * 50)
        
        try:
            print("\n📡 Step 1: 複数の情報源からAI情報を収集中...")
            results = self.info_collector.collect_all_sources(max_items_per_source=8)
            summary = results['summary']
            total_items = summary.get('total_items', 0)
            print(f"✅ {total_items}件の情報を収集しました")
            
            print(f"\n📊 Step 2: 収集結果の分析")
            
            # トピック選択（対話形式）
            print(f"\n🎯 Step 3: 記事トピックの選択")
            context_info = self._build_context_from_results(results)
            
            # デフォルトトピックを提案
            default_topic = f"2025年最新のAI技術動向と実用化事例"
            print(f"推奨トピック: {default_topic}")
            
            user_topic = input(f"カスタムトピックを入力するか、Enterで推奨トピックを使用: ").strip()
            selected_topic = user_topic if user_topic else default_topic
            
            print(f"選択されたトピック: {selected_topic}")
            
            # Google検索で追加情報を収集（オプション）
            google_context = self._enhance_with_google_search(results, selected_topic if user_topic else None)
            
            # 記事生成
            print(f"\n🤖 Step 4: 記事生成中... (プロバイダー: {self.provider})")
            enhanced_topic = f"{selected_topic}\n\nContext:\n{context_info}{google_context}"
            result = self.article_generator.generate_article(enhanced_topic)

            if not result.success:
                print(f"❌ 記事生成に失敗しました: {result.error}")
                return

            # コンテンツからタイトル行を除去（WordPress側でタイトルを設定するため）
            clean_content = self._remove_title_from_content(result.content, result.title)
            
            # 図解生成（オプション）
            enhanced_content = self._add_diagrams_if_enabled(result.title, clean_content)
            
            # AI画像生成（オプション）
            image_enhanced_content = self._add_ai_images_if_enabled(
                result.title, 
                enhanced_content,
                wordpress_publisher=self.wordpress_publisher
            )
            
            # 途中アフィリエイト挿入
            mid_affiliate_content = self._insert_mid_article_affiliate(result.title, image_enhanced_content, enhanced_topic)
            
            # 末尾アフィリエイト挿入（従来）
            final_content, affiliate_info = self._enrich_with_affiliate(result.title, mid_affiliate_content, enhanced_topic)
            
            # 記事の途切れ問題を修正
            final_content = self._fix_content_truncation(final_content, result.title)
            
            # ゲームサーバーテンプレート挿入（ゲーミングブログのみ、記事の最後）
            final_content = self._insert_game_server_template(final_content)
            
            # 免責事項リンクを追加（オプション）
            final_content = self._add_disclaimer_link(final_content)
            
            # 記事結果を保存（GUIからアクセス可能にするため）
            self.last_article_result = {
                'title': result.title,
                'content': final_content,
                'original_content': result.content,
                'success': result.success
            }
            # ... (rest of the info printing is unchanged)

            # 8. 投稿確認
            publish_choice = input(f"\n📤 この記事をWordPressに投稿しますか？ (y/n): ").strip().lower()
            
            if publish_choice in ['y', 'yes']:
                print(f"\n🌐 Step 5: WordPress投稿中...")
                
                # カテゴリーとタグを自動生成
                categories, tags = self._generate_categories_and_tags(result.title, final_content)
                
                # WordPress メタデータ最適化（NEW!）
                from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer
                optimizer = WordPressMetadataOptimizer()
                optimized_metadata = optimizer.optimize_metadata(
                    title=result.title,
                    content=final_content,
                    original_slug=result.slug,
                    original_meta_description=result.meta_description
                )
                
                # ★★★★★ MODIFIED PART ★★★★★
                metadata = WordPressMetadata(
                    title=optimized_metadata['title'],
                    slug=optimized_metadata['slug'],
                    meta_description=optimized_metadata['meta_description'],
                    categories=categories,
                    tags=tags
                )
                
                post_result = self.wordpress_publisher.publish_with_metadata(
                    content_markdown=final_content,
                    metadata=metadata,
                    status='draft'
                )
                # ★★★★★ END OF MODIFICATION ★★★★★
                
                if post_result and 'id' in post_result:
                    self.last_post_id = post_result['id']
                    print("✅ WordPress draft created successfully!")
                    print(f"   - Post ID: {post_result['id']}")
                    print(f"   - Status: draft")
                    post_url = post_result.get('link') or post_result.get('guid', {}).get('rendered')

                    # ソーシャルアセット生成
                    self._generate_social_assets(result.title, final_content, optimized_metadata['slug'], post_url)

                    # SNS自動投稿
                    self._share_to_sns(result.title, final_content, post_url)
                else:
                    print(f"❌ WordPress投稿に失敗しました")
            else:
                print(f"📝 記事は投稿されませんでした。")
                # ... (rest of the file saving logic is unchanged)
            
        except KeyboardInterrupt:
            print(f"\n\n⚠️ 処理が中断されました。")
        except Exception as e:
            logger.error(f"フロー実行エラー: {e}", exc_info=True)
            print(f"❌ エラーが発生しました: {e}")
    
    def _save_article_to_file(self, title: str, content: str, metadata: Dict[str, Any]) -> str:
        """記事をファイルに保存する
        
        Args:
            title: 記事タイトル
            content: 記事コンテンツ
            metadata: メタデータ（カテゴリー、タグなど）
            
        Returns:
            保存したファイルのパス
        """
        try:
            # 出力ディレクトリを作成
            output_dir = f"output/{self.blog_type}_articles"
            os.makedirs(output_dir, exist_ok=True)
            
            # ファイル名を生成（タイムスタンプ + タイトルの一部）
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = re.sub(r'[\\/:*?"<>|]', '', title)[:30]  # ファイル名に使えない文字を除去
            filename = f"{timestamp}_{safe_title}.md"
            filepath = os.path.join(output_dir, filename)
            
            # メタデータヘッダーを作成
            header = f"""# {title}

生成日時: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}
プロバイダー: {self.provider.upper()}

---

"""
            
            # ファイルに保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(header)
                f.write(content)
            
            logger.info(f"✅ 記事をファイルに保存しました: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"記事保存エラー: {e}", exc_info=True)
            return ""
    
    def run_auto_flow(self, custom_topic: str = None):
        """Run the full publishing flow automatically."""
        try:
            logger.info("Collecting research signals for the %s...", self.blog_label.lower())
            results = self.info_collector.collect_all_sources(max_items_per_source=8)
            
            # トピック選択ロジック
            if custom_topic:
                selected_topic = custom_topic
                logger.info("Using custom topic: %s", selected_topic)
            else:
                # 収集した情報から自動でトピックを生成
                context_info = self._build_context_from_results(results)
                if context_info:
                    selected_topic = f"2025年最新のAI技術動向と実用化事例"
                else:
                    selected_topic = f"2025年のAI技術革新と未来展望"
                logger.info("Auto-generated topic: %s", selected_topic)

            logger.info("Generating article... (provider: %s)", self.provider)
            context_info = self._build_context_from_results(results)
            
            # Google検索で追加情報を収集（オプション）
            google_context = self._enhance_with_google_search(results, custom_topic)
            
            enhanced_topic = f"{selected_topic}\n\nContext:\n{context_info}{google_context}"
            
            # インライン商品リンク設定を取得
            enable_inline_links = os.getenv('ENABLE_INLINE_PRODUCT_LINKS', 'true').lower() in {'1', 'true', 'yes'}
            
            # 創造的プロンプト設定を取得
            use_creative_prompt = os.getenv('USE_CREATIVE_PROMPT', 'false').lower() in {'1', 'true', 'yes'}
            
            # インライン商品リンク機能を使用して記事生成
            if hasattr(self.article_generator, 'generate_article_with_inline_links'):
                result = self.article_generator.generate_article_with_inline_links(
                    enhanced_topic, 
                    enable_inline_links=enable_inline_links,
                    use_creative_prompt=use_creative_prompt
                )
                self.inline_link_count = getattr(result, 'inline_link_count', 0)
            else:
                result = self.article_generator.generate_article(enhanced_topic, use_creative_prompt=use_creative_prompt)
                self.inline_link_count = 0

            if not result.success:
                logger.error("Article generation failed: %s", result.error)
                return False

            logger.info("Article generated: %s", result.title)
            
            # デバッグ: コンテンツの長さを確認
            content_length = len(result.content) if result.content else 0
            logger.info(f"📊 生成されたコンテンツの長さ: {content_length}文字")
            
            if content_length == 0:
                logger.error("❌ 生成されたコンテンツが空です！")
                logger.error(f"   result.success: {result.success}")
                logger.error(f"   result.title: {result.title}")
                logger.error(f"   result.error: {getattr(result, 'error', 'N/A')}")
                return False
            
            # コンテンツからタイトル行を除去（WordPress側でタイトルを設定するため）
            clean_content = self._remove_title_from_content(result.content, result.title)
            
            # 図解生成（オプション）
            enhanced_content = self._add_diagrams_if_enabled(result.title, clean_content)
            
            # AI画像生成（オプション）
            image_enhanced_content = self._add_ai_images_if_enabled(
                result.title, 
                enhanced_content,
                wordpress_publisher=self.wordpress_publisher
            )
            
            # 途中アフィリエイト挿入
            mid_affiliate_content = self._insert_mid_article_affiliate(result.title, image_enhanced_content, enhanced_topic)
            
            # 末尾アフィリエイト挿入（従来）
            final_content, affiliate_info = self._enrich_with_affiliate(result.title, mid_affiliate_content, enhanced_topic)
            
            # 記事の途切れ問題を修正
            final_content = self._fix_content_truncation(final_content, result.title)
            
            # ゲームサーバーテンプレート挿入（ゲーミングブログのみ、記事の最後）
            final_content = self._insert_game_server_template(final_content)
            
            # 免責事項リンクを追加（オプション）
            final_content = self._add_disclaimer_link(final_content)
            
            # ファクトチェック（オプション）
            fact_checked_content, fact_check_result = self._fact_check_if_enabled(result.title, final_content)
            final_content = fact_checked_content
            
            # 記事結果を保存（GUIからアクセス可能にするため）
            self.last_article_result = {
                'title': result.title,
                'content': final_content,
                'original_content': result.content,
                'success': result.success
            }

            logger.info("Posting draft to WordPress...")
            
            # カテゴリーとタグを自動生成
            categories, tags = self._generate_categories_and_tags(result.title, final_content)
            
            # WordPress メタデータ最適化（NEW!）
            from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer
            optimizer = WordPressMetadataOptimizer()
            optimized_metadata = optimizer.optimize_metadata(
                title=result.title,
                content=final_content,
                original_slug=result.slug,
                original_meta_description=result.meta_description
            )
            
            # ゲームブログのIF考察記事の場合、タイトルに【IF考察】を追加
            final_title = optimized_metadata['title']
            if self.blog_type == 'gaming' and os.getenv('ENABLE_IF_TITLE_PREFIX', 'false').lower() in {'1', 'true', 'yes'}:
                if not final_title.startswith('【IF考察】'):
                    final_title = f"【IF考察】{final_title}"
                    logger.info(f"✅ タイトルに【IF考察】を追加: {final_title}")
            
            # ★★★★★ MODIFIED PART ★★★★★
            metadata = WordPressMetadata(
                title=final_title,
                slug=optimized_metadata['slug'],
                meta_description=optimized_metadata['meta_description'],
                categories=categories,
                tags=tags
            )
            
            # note手動投稿、楽天ルーム、有料コンテンツ選択時はWordPressに投稿しない
            if self.blog_type in ["note", "rakuten_room", "premium"]:
                # 記事をファイルに保存
                metadata_dict = {
                    'title': optimized_metadata['title'],
                    'slug': optimized_metadata['slug'],
                    'meta_description': optimized_metadata['meta_description'],
                    'categories': categories,
                    'tags': tags
                }
                saved_path = self._save_article_to_file(result.title, final_content, metadata_dict)
                
                logger.info("✅ %s生成完了 - WordPress投稿はスキップ（手動投稿用）", self.blog_label)
                if saved_path:
                    logger.info("📝 記事ファイル: %s", saved_path)
                    self._generate_social_assets(result.title, final_content, optimized_metadata['slug'], saved_path)
                return True
            
            # wordpress_publisherがNoneの場合もスキップ
            if self.wordpress_publisher is None:
                logger.warning("⚠️ WordPress Publisherが初期化されていません - 投稿をスキップ")
                # それでも記事は保存
                metadata_dict = {
                    'title': optimized_metadata['title'],
                    'slug': optimized_metadata['slug'],
                    'meta_description': optimized_metadata['meta_description'],
                    'categories': categories,
                    'tags': tags
                }
                saved_path = self._save_article_to_file(result.title, final_content, metadata_dict)
                if saved_path:
                    logger.info("📝 記事ファイル: %s", saved_path)
                    self._generate_social_assets(result.title, final_content, optimized_metadata['slug'], saved_path)
                return True
            
            post_result = self.wordpress_publisher.publish_with_metadata(
                content_markdown=final_content,
                metadata=metadata,
                status='draft'
            )
            # ★★★★★ END OF MODIFICATION ★★★★★

            if post_result and 'id' in post_result:
                self.last_post_id = post_result['id']
                logger.info("WordPress draft created successfully: ID %s", post_result['id'])
                post_url = post_result.get('link') or post_result.get('guid', {}).get('rendered')

                # ソーシャルアセット生成
                self._generate_social_assets(result.title, final_content, optimized_metadata['slug'], post_url)

                # SNS自動投稿
                self._share_to_sns(result.title, final_content, post_url)

                return True
            else:
                logger.error("WordPress draft creation failed")
                return False

        except Exception as e:
            logger.error("Auto flow error: %s", e, exc_info=True)
            return False

    def _build_context_from_results(self, results: Dict[str, Any]) -> str:
        """Build context details by delegating to the tuned collector."""
        try:
            return self.info_collector.build_context(results)
        except Exception as exc:
            logger.error("Context build error: %s", exc)
            return BLOG_TYPE_BRIEFS.get(self.blog_type, "Provide authoritative updates.")

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='マルチソース AI情報連携記事生成・投稿フロー')
    parser.add_argument('topic', nargs='?', help='記事のトピック（省略時は自動選択）')
    parser.add_argument('--provider', choices=['gemini', 'gpt5', 'claude4'], default='gemini', help='AIプロバイダー')
    parser.add_argument('--interactive', action='store_true', help='対話形式で実行')
    parser.add_argument('--blog-type', choices=['ai', 'gaming', 'lifestyle'], default='ai', help='Select target blog type')
    
    args = parser.parse_args()
    
    try:
        flow = MultiSourceWordPressFlow(provider=args.provider, blog_type=args.blog_type)
        
        if args.interactive:
            flow.run_interactive_flow()
        else:
            success = flow.run_auto_flow(custom_topic=args.topic)
            if success:
                print("✅ マルチソース情報連携記事生成・投稿が完了しました!")
                logging.shutdown()
                os._exit(0)
            else:
                print("❌ 処理中にエラーが発生しました。")
                logging.shutdown()
                os._exit(1)
                
    except Exception as e:
        logger.error(f"メイン処理エラー: {e}", exc_info=True)
        print(f"❌ エラーが発生しました: {e}")
        logging.shutdown()
        os._exit(1)

if __name__ == "__main__":
    main()
