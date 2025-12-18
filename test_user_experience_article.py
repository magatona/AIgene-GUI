#!/usr/bin/env python3
"""
ユーザー体験重視の記事生成テスト

免責事項なし、アフィリエイト特化なし、読者体験重視の記事を生成
"""

import os
import sys
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.collectors.multi_source_collector import MultiSourceCollector
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.publishers.wordpress_publisher import WordPressPublisher
from src.generators.ai_image_generator import AIImageGenerator
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """ユーザー体験重視の記事を生成"""
    
    # 環境変数を設定
    os.environ['ENABLE_DISCLAIMER_LINK'] = 'false'  # 免責事項を無効化
    os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'false'  # 途中アフィリエイトを無効化
    os.environ['ENABLE_END_ARTICLE_AFFILIATE'] = 'true'  # 末尾アフィリエイトは有効（まとめの後）
    os.environ['ENABLE_IMAGE_GENERATION'] = 'true'  # 画像生成を有効化
    os.environ['ENABLE_GOOGLE_SEARCH'] = 'true'  # Google検索を有効化
    os.environ['ENABLE_GAME_SERVER_TEMPLATE'] = 'true'  # ゲームサーバーテンプレートを有効化
    os.environ['ENABLE_IF_TITLE_PREFIX'] = 'true'  # 【IF考察】プレフィックスを有効化
    
    logger.info("=" * 80)
    logger.info("🎮 ユーザー体験重視の記事生成テスト")
    logger.info("=" * 80)
    logger.info("トピック: 【伝説の一騎打ち】リザードン VS ホウオウ - 炎の王者決定戦、どちらが真の炎タイプ最強か？")
    logger.info("ブログタイプ: gaming")
    logger.info("プロバイダー: gemini (Gemini 3 Pro Preview)")
    logger.info("画像生成: 有効")
    logger.info("途中アフィリエイト: 無効")
    logger.info("末尾アフィリエイト: 有効（まとめの後）")
    logger.info("免責事項: 無効")
    logger.info("Google検索: 有効")
    logger.info("=" * 80)
    
    # 記事生成器を初期化
    article_generator = GeminiArticleGenerator(blog_type='gaming')
    
    # カスタムトピック
    custom_topic = "【伝説の一騎打ち】リザードン VS ホウオウ - 炎の王者決定戦、どちらが真の炎タイプ最強か？"
    
    logger.info("🚀 記事生成開始...")
    
    # 記事を生成
    result = article_generator.generate_article(custom_topic)
    
    if result and result.content:
        logger.info("✅ 記事生成成功")
        logger.info(f"タイトル: {result.title}")
        logger.info(f"文字数: {len(result.content)}文字")
        
        # AI画像を生成
        image_generator = AIImageGenerator()
        logger.info("🖼️ AI画像を生成中...")
        
        prompts = image_generator.generate_image_prompts(
            result.title, 
            result.content, 
            num_images=3
        )
        
        if prompts:
            logger.info(f"📝 {len(prompts)}個の画像プロンプトを生成しました")
            images = image_generator.generate_images(prompts)
            
            if images:
                logger.info(f"✅ {len(images)}個のAI画像を生成しました")
        
        # WordPressに投稿
        logger.info("📤 WordPressに投稿中...")
        
        from src.config import WordPressConfig
        
        wp_config = WordPressConfig(
            url=os.getenv('WORDPRESS_URL_GAMING_DEVICES'),
            username=os.getenv('WORDPRESS_USERNAME_GAMING_DEVICES'),
            password=os.getenv('WORDPRESS_APP_PASSWORD_GAMING_DEVICES'),
            post_status='draft',
            blog_type='gaming'
        )
        
        wp_publisher = WordPressPublisher(wp_config)
        
        # アフィリエイトを追加（まとめの後）
        from src.utils.affiliate_helper import generate_ai_affiliate_recommendations
        
        logger.info("🤖 アフィリエイト商品を生成中...")
        recommendation = generate_ai_affiliate_recommendations(
            result.title,
            result.content,
            'gaming'
        )
        
        if recommendation and recommendation.section_markdown:
            # まとめの後に挿入
            content = result.content
            lines = content.split('\n')
            insert_position = len(lines)
            
            # まとめセクションを探す
            summary_keywords = ['まとめ', '結論', '終わりに', '最後に']
            for i in range(len(lines) - 1, -1, -1):
                line = lines[i].strip()
                if line.startswith('##') and not line.startswith('###'):
                    heading_text = line.replace('#', '').strip()
                    if any(keyword in heading_text for keyword in summary_keywords):
                        for j in range(i + 1, len(lines)):
                            if j + 1 < len(lines) and lines[j + 1].strip().startswith('##'):
                                insert_position = j + 1
                                break
                        else:
                            insert_position = len(lines)
                        break
            
            lines.insert(insert_position, "")
            lines.insert(insert_position + 1, recommendation.section_markdown)
            content = '\n'.join(lines)
            
            logger.info(f"✅ アフィリエイトをまとめの後に挿入: {len(recommendation.selections)}商品")
        else:
            content = result.content
        
        # ゲームサーバーテンプレートを追加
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

---

"""
        
        content = content.rstrip() + "\n\n" + game_server_section
        logger.info("✅ ゲームサーバーテンプレートを追加しました")
        
        # 画像をアップロードして挿入
        if images:
            logger.info("📤 画像をWordPressにアップロード中...")
            content = image_generator.insert_images_into_content(
                content,
                images,
                wordpress_uploader=wp_publisher
            )
            logger.info("✅ 画像をアップロードして記事に挿入しました")
        
        # メタデータを最適化
        from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer
        
        optimizer = WordPressMetadataOptimizer()
        optimized = optimizer.optimize_metadata(result.title, content)
        
        # タイトルに【IF考察】を追加
        optimized_title = f"【IF考察】{optimized.get('title', result.title)}"
        
        # WordPressに投稿
        from src.publishers.wordpress_publisher import WordPressMetadata
        
        metadata = WordPressMetadata(
            title=optimized_title,
            slug=optimized.get('slug', ''),
            excerpt=optimized.get('meta_description', '')[:150],
            categories=['ゲーム', 'キャラクター', '考察'],
            tags=['ラプラス', 'ブロック', 'ポケモン', 'マインクラフト', '防御力比較'],
            meta_description=optimized.get('meta_description', '')
        )
        
        post_result = wp_publisher.publish_with_metadata(
            content_markdown=content,
            metadata=metadata,
            status='draft'
        )
        
        if post_result.get('success'):
            logger.info(f"✅ WordPress投稿成功: ID={post_result.get('post_id')}")
            logger.info(f"📝 タイトル: {optimized_title}")
            logger.info(f"🔗 URL: {post_result.get('post_url')}")
        else:
            logger.error(f"❌ WordPress投稿失敗: {post_result.get('error')}")
    else:
        logger.error("❌ 記事生成失敗")
    
    logger.info("=" * 80)
    logger.info("✨ テスト完了")
    logger.info("=" * 80)

if __name__ == "__main__":
    main()
