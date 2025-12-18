#!/usr/bin/env python3
"""
メタデータ最適化の統合テスト

記事生成AIとメタデータ最適化の統合動作を確認します。
"""

import os
import logging
from dotenv import load_dotenv
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer

# 環境変数を読み込み
load_dotenv()

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_gemini_integration():
    """Gemini記事生成とメタデータ最適化の統合テスト"""
    print("\n" + "="*80)
    print("統合テスト1: Gemini記事生成 + メタデータ最適化")
    print("="*80)
    
    try:
        # Geminiで記事生成
        generator = GeminiArticleGenerator(blog_type="ai")
        topic = "2025年のAIトレンド"
        
        print(f"\n📝 記事生成中: {topic}")
        result = generator.generate_article(topic)
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功")
        print(f"  モデル: {result.model_used}")
        print(f"  元のタイトル: {result.title}")
        print(f"  元のスラッグ: {result.slug}")
        print(f"  元のメタディスクリプション: {result.meta_description[:50]}...")
        
        # メタデータ最適化
        print(f"\n🔧 メタデータ最適化中...")
        optimizer = WordPressMetadataOptimizer()
        optimized = optimizer.optimize_metadata(
            result.title,
            result.content,
            result.slug,
            result.meta_description
        )
        
        print(f"\n✅ メタデータ最適化完了")
        print(f"  最適化後タイトル: {optimized['title']}")
        print(f"  最適化後スラッグ: {optimized['slug']}")
        print(f"  最適化後メタディスクリプション: {optimized['meta_description'][:50]}...")
        
        # 検証
        import re
        assert len(optimized['title']) <= 60, "タイトルが60文字を超えています"
        assert re.match(r'^[a-z0-9-]+$', optimized['slug']), "スラッグに不正な文字が含まれています"
        assert len(optimized['meta_description']) <= 160, "メタディスクリプションが160文字を超えています"
        assert '```' not in optimized['title'], "タイトルにコードブロックが含まれています"
        assert '{' not in optimized['title'], "タイトルにJSON構造が含まれています"
        
        print("\n✅ すべての検証に合格しました")
        return True
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_claude_integration():
    """Claude記事生成とメタデータ最適化の統合テスト"""
    print("\n" + "="*80)
    print("統合テスト2: Claude記事生成 + メタデータ最適化")
    print("="*80)
    
    # Claude APIキーの確認
    if not os.getenv('CLAUDE_API_KEY'):
        print("⚠️ CLAUDE_API_KEYが設定されていないため、このテストをスキップします")
        return True
    
    try:
        # Claudeで記事生成
        generator = Claude4ArticleGenerator(blog_type="gaming")
        topic = "ゲーミングマウスの選び方"
        
        print(f"\n📝 記事生成中: {topic}")
        result = generator.generate_article(topic)
        
        if not result.success:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
        
        print(f"\n✅ 記事生成成功")
        print(f"  モデル: {result.model_used}")
        print(f"  元のタイトル: {result.title}")
        print(f"  元のスラッグ: {result.slug}")
        print(f"  元のメタディスクリプション: {result.meta_description[:50]}...")
        
        # メタデータ最適化
        print(f"\n🔧 メタデータ最適化中...")
        optimizer = WordPressMetadataOptimizer()
        optimized = optimizer.optimize_metadata(
            result.title,
            result.content,
            result.slug,
            result.meta_description
        )
        
        print(f"\n✅ メタデータ最適化完了")
        print(f"  最適化後タイトル: {optimized['title']}")
        print(f"  最適化後スラッグ: {optimized['slug']}")
        print(f"  最適化後メタディスクリプション: {optimized['meta_description'][:50]}...")
        
        # 検証
        import re
        assert len(optimized['title']) <= 60, "タイトルが60文字を超えています"
        assert re.match(r'^[a-z0-9-]+$', optimized['slug']), "スラッグに不正な文字が含まれています"
        assert len(optimized['meta_description']) <= 160, "メタディスクリプションが160文字を超えています"
        
        print("\n✅ すべての検証に合格しました")
        return True
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_edge_cases():
    """エッジケースのテスト"""
    print("\n" + "="*80)
    print("統合テスト3: エッジケース")
    print("="*80)
    
    optimizer = WordPressMetadataOptimizer()
    
    # テスト1: 空の記事
    print("\n📝 テスト: 空の記事")
    result = optimizer.optimize_metadata("", "")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    assert result['slug'], "スラッグが空です"
    
    # テスト2: 短い記事
    print("\n📝 テスト: 短い記事（100文字未満）")
    result = optimizer.optimize_metadata("", "これは短い記事です。")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    assert result['slug'], "スラッグが空です"
    
    # テスト3: 日本語のみの記事
    print("\n📝 テスト: 日本語のみの記事")
    result = optimizer.optimize_metadata(
        "日本語のタイトル",
        "これは日本語のみで書かれた記事です。英語は含まれていません。"
    )
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    import re
    assert re.match(r'^[a-z0-9-]+$', result['slug']), "スラッグに日本語が含まれています"
    
    print("\n✅ すべてのエッジケーステストに合格しました")
    return True

def main():
    """メインテスト実行"""
    print("\n" + "="*80)
    print("メタデータ最適化 統合テスト開始")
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
        results.append(("Gemini統合テスト", test_gemini_integration()))
    else:
        print("\n⚠️ GEMINI_API_KEYが未設定のため、Gemini統合テストをスキップします")
    
    results.append(("Claude統合テスト", test_claude_integration()))
    results.append(("エッジケーステスト", test_edge_cases()))
    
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
        print("✅ すべての統合テストが完了しました")
        print("="*80)
        return 0
    else:
        print("\n" + "="*80)
        print("❌ 一部のテストが失敗しました")
        print("="*80)
        return 1

if __name__ == "__main__":
    exit(main())
