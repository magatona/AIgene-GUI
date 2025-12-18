"""
AIブログ記事生成テスト - 創造的自由度版プロンプト
"""
import os
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
load_dotenv()

from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.publishers.wordpress_publisher import WordPressPublisher
from src.generators.ai_image_generator import AIImageGenerator

def test_creative_prompt():
    """創造的自由度版プロンプトで記事生成テスト"""
    
    print("=" * 80)
    print("🎨 AIブログ記事生成テスト - 創造的自由度版プロンプト")
    print("=" * 80)
    
    # トピック設定
    topic = "AIエージェントの進化：2025年、私たちの働き方はどう変わる？"
    
    print(f"\n📝 トピック: {topic}")
    print(f"🎯 プロンプト: 創造的自由度版（予測不可能な展開を期待）")
    
    # 記事生成
    print("\n" + "=" * 80)
    print("📄 ステップ1: 記事生成")
    print("=" * 80)
    
    generator = GeminiArticleGenerator(blog_type="ai")
    
    # 創造的自由度版プロンプトを使用
    article_result = generator.generate_article(
        topic=topic,
        use_creative_prompt=True  # 創造的版フラグ
    )
    
    if not article_result.success:
        print(f"❌ 記事生成に失敗しました: {article_result.error}")
        return
    
    print(f"\n✅ 記事生成成功！")
    print(f"   タイトル: {article_result.title}")
    print(f"   文字数: {len(article_result.content)}文字")
    print(f"   見出し数: {article_result.content.count('##')}個")
    print(f"   使用モデル: {article_result.model_used}")
    
    # AI画像生成
    print("\n" + "=" * 80)
    print("🎨 ステップ2: AI画像生成")
    print("=" * 80)
    
    image_generator = AIImageGenerator()
    
    # プロンプト生成
    image_prompts = image_generator.generate_image_prompts(
        article_title=article_result.title,
        article_content=article_result.content,
        num_images=3
    )
    
    # 画像生成
    images = image_generator.generate_images(image_prompts)
    
    print(f"\n✅ {len(images)}枚の画像を生成しました")
    for i, img in enumerate(images, 1):
        print(f"   {i}. {img.get('alt_text', 'AI生成画像')}")
    
    # WordPress投稿（オプション）
    print("\n" + "=" * 80)
    print("📤 ステップ3: WordPress投稿（スキップ）")
    print("=" * 80)
    
    print("ℹ️ WordPress設定がないため、投稿をスキップします")
    post_id = None
    
    # 記事内容のプレビュー
    print("\n" + "=" * 80)
    print("📖 記事内容プレビュー")
    print("=" * 80)
    
    # 最初の500文字を表示
    preview = article_result.content[:500]
    print(f"\n{preview}...")
    
    # 最終サマリー
    print("\n" + "=" * 80)
    print("🎉 テスト完了！")
    print("=" * 80)
    print(f"\n📊 結果サマリー:")
    print(f"   ✅ 記事生成: {article_result.title}")
    print(f"   ✅ 文字数: {len(article_result.content)}文字")
    print(f"   ✅ 見出し数: {article_result.content.count('##')}個")
    print(f"   ✅ AI画像: {len(images)}枚")
    print(f"   ✅ 使用モデル: {article_result.model_used}")
    
    print(f"\n💡 創造的自由度版プロンプトの特徴:")
    print(f"   🎨 型にはまらない展開")
    print(f"   🎲 予測不可能な切り口")
    print(f"   ✨ 独創的な表現")
    print(f"   🚀 読者を驚かせる内容")
    
    print(f"\n📝 記事の特徴:")
    print(f"   - タイトル: 「{article_result.title}」")
    print(f"   - スラッグ: {article_result.slug}")
    print(f"   - メタディスクリプション: {article_result.meta_description[:80]}...")

if __name__ == "__main__":
    test_creative_prompt()
