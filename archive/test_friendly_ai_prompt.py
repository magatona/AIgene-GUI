#!/usr/bin/env python3
"""
フレンドリーなAIブログプロンプトのテスト

新しいプロンプトで記事が生成されることを確認します。
"""

import os
import logging
from dotenv import load_dotenv
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator

# 環境変数を読み込み
load_dotenv()

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_gemini_friendly_prompt():
    """Geminiのフレンドリープロンプトテスト"""
    print("\n" + "="*80)
    print("テスト1: Gemini - フレンドリーなAIブログ生成")
    print("="*80)
    
    try:
        generator = GeminiArticleGenerator(blog_type="ai")
        topic = "ChatGPTの使い方"
        
        print(f"\n📝 記事生成中: {topic}")
        result = generator.generate_article(topic)
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功")
        print(f"  モデル: {result.model_used}")
        print(f"  タイトル: {result.title}")
        print(f"  文字数: {len(result.content)}文字")
        
        # コードブロックが含まれていないか確認
        code_blocks = result.content.count("```")
        print(f"\n📊 コードブロック数: {code_blocks}")
        
        if code_blocks > 0:
            print(f"⚠️ 警告: コードブロックが含まれています（{code_blocks}個）")
        else:
            print(f"✅ コードブロックなし（期待通り）")
        
        # 記事の最初の500文字を表示
        print(f"\n📄 記事の冒頭:")
        print("-" * 80)
        print(result.content[:500])
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_claude_friendly_prompt():
    """Claudeのフレンドリープロンプトテスト"""
    print("\n" + "="*80)
    print("テスト2: Claude - フレンドリーなAIブログ生成")
    print("="*80)
    
    # Claude APIキーの確認
    if not os.getenv('CLAUDE_API_KEY'):
        print("⚠️ CLAUDE_API_KEYが設定されていないため、このテストをスキップします")
        return True
    
    try:
        generator = Claude4ArticleGenerator(blog_type="ai")
        topic = "AIアシスタントの活用法"
        
        print(f"\n📝 記事生成中: {topic}")
        result = generator.generate_article(topic)
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功")
        print(f"  モデル: {result.model_used}")
        print(f"  タイトル: {result.title}")
        print(f"  文字数: {len(result.content)}文字")
        
        # コードブロックが含まれていないか確認
        code_blocks = result.content.count("```")
        print(f"\n📊 コードブロック数: {code_blocks}")
        
        if code_blocks > 0:
            print(f"⚠️ 警告: コードブロックが含まれています（{code_blocks}個）")
        else:
            print(f"✅ コードブロックなし（期待通り）")
        
        # 記事の最初の500文字を表示
        print(f"\n📄 記事の冒頭:")
        print("-" * 80)
        print(result.content[:500])
        print("-" * 80)
        
        return True
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """メインテスト実行"""
    print("\n" + "="*80)
    print("フレンドリーなAIブログプロンプト テスト開始")
    print("="*80)
    
    # APIキーの確認
    gemini_key = os.getenv('GEMINI_API_KEY')
    claude_key = os.getenv('CLAUDE_API_KEY')
    
    print(f"\n環境確認:")
    print(f"  GEMINI_API_KEY: {'✅ 設定済み' if gemini_key else '❌ 未設定'}")
    print(f"  CLAUDE_API_KEY: {'✅ 設定済み' if claude_key else '⚠️ 未設定（スキップ）'}")
    
    results = []
    
    # テスト実行
    if gemini_key:
        results.append(("Geminiフレンドリープロンプト", test_gemini_friendly_prompt()))
    else:
        print("\n⚠️ GEMINI_API_KEYが未設定のため、Geminiテストをスキップします")
    
    results.append(("Claudeフレンドリープロンプト", test_claude_friendly_prompt()))
    
    # 結果サマリー
    print("\n" + "="*80)
    print("テスト結果サマリー")
    print("="*80)
    
    for test_name, result in results:
        status = "✅ 合格" if result else "❌ 失敗"
        print(f"  {test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n" + "="*80)
        print("✅ すべてのテストが完了しました")
        print("="*80)
        print("\n📝 新しいプロンプトの特徴:")
        print("  • フレンドリーで親しみやすい文体")
        print("  • プログラムコードを含まない")
        print("  • 具体例や比喩を使った分かりやすい説明")
        print("  • 読者に語りかけるような自然な文章")
        return 0
    else:
        print("\n" + "="*80)
        print("❌ 一部のテストが失敗しました")
        print("="*80)
        return 1

if __name__ == "__main__":
    exit(main())
