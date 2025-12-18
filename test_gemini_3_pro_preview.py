#!/usr/bin/env python3
"""
Gemini 3 Pro Preview テスト

最新モデルの動作確認とフォールバックのテスト
"""

import os
import sys
import logging
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_gemini_3_pro_preview():
    """Gemini 3 Pro Previewのテスト"""
    print("=" * 60)
    print("🧪 Gemini 3 Pro Preview テスト開始")
    print("=" * 60)
    
    # 環境変数チェック
    load_dotenv()
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("❌ GEMINI_API_KEY環境変数が設定されていません")
        return False
    
    print(f"✅ GEMINI_API_KEY: {api_key[:10]}...")
    
    try:
        # 記事生成器の初期化
        print("\n📝 GeminiArticleGeneratorを初期化中...")
        generator = GeminiArticleGenerator(blog_type="ai")
        
        # モデルリストの確認
        print(f"\n🔧 設定されたモデルリスト:")
        for i, model in enumerate(generator.model_names, 1):
            marker = "🆕" if model == "gemini-3-pro-preview" else "✅" if model == "gemini-2.5-pro" else "  "
            print(f"  {i}. {marker} {model}")
        
        # テストトピック
        test_topic = "AIの最新トレンド2025"
        print(f"\n📰 テストトピック: {test_topic}")
        print(f"⏳ 記事生成中...\n")
        
        # 記事生成
        result = generator.generate_article(test_topic)
        
        # 結果の表示
        print("\n" + "=" * 60)
        if result.success:
            print("✅ 記事生成成功！")
            print("=" * 60)
            print(f"🤖 使用モデル: {result.model_used}")
            print(f"📝 タイトル: {result.title}")
            print(f"🔗 スラッグ: {result.slug}")
            print(f"📊 品質スコア: {result.quality_score}")
            print(f"📏 文字数: {len(result.content):,}文字")
            print(f"📄 メタディスクリプション: {result.meta_description[:80]}...")
            
            # モデル確認
            if result.model_used == "gemini-3-pro-preview":
                print("\n🎉 Gemini 3 Pro Previewが正常に動作しています！")
            elif result.model_used == "gemini-2.5-pro":
                print("\n⚠️ Gemini 2.5 Proにフォールバックしました")
                print("   （Gemini 3 Pro Previewが利用できない可能性があります）")
            else:
                print(f"\n⚠️ {result.model_used}にフォールバックしました")
            
            return True
        else:
            print("❌ 記事生成失敗")
            print("=" * 60)
            print(f"エラー: {result.error}")
            return False
            
    except Exception as e:
        print(f"\n❌ テスト実行中にエラーが発生: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_gemini_3_pro_preview()
    sys.exit(0 if success else 1)
