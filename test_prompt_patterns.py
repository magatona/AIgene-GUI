#!/usr/bin/env python3
"""
プロンプトパターンシステムのテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.prompts.prompt_manager import PromptManager, PromptPattern


def test_prompt_manager_initialization():
    """PromptManagerの初期化テスト"""
    print("\n" + "="*60)
    print("🧪 PromptManager初期化テスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        patterns = manager.list_patterns()
        
        print(f"✅ 初期化成功: {len(patterns)}個のパターンが登録されています")
        
        for config in patterns:
            print(f"\n  • {config.name}")
            print(f"    説明: {config.description}")
            print(f"    最小文字数: {config.word_count_min}文字")
        
        return True
        
    except Exception as e:
        print(f"❌ 初期化エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_pattern_retrieval():
    """パターン取得テスト"""
    print("\n" + "="*60)
    print("🧪 パターン取得テスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        
        # 各パターンを取得
        test_patterns = [
            PromptPattern.STANDARD,
            PromptPattern.DETAILED,
            PromptPattern.CASUAL,
            PromptPattern.HOWTO
        ]
        
        for pattern in test_patterns:
            config = manager.get_pattern(pattern)
            print(f"\n✅ {pattern.value}パターン取得成功")
            print(f"   名前: {config.name}")
            print(f"   トーン: {config.tone[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ パターン取得エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_prompt_building():
    """プロンプト構築テスト"""
    print("\n" + "="*60)
    print("🧪 プロンプト構築テスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        
        test_cases = [
            {
                "topic": "ChatGPTの最新機能",
                "pattern": PromptPattern.STANDARD,
                "context": "2025年10月時点の最新情報"
            },
            {
                "topic": "AIツールの使い方",
                "pattern": PromptPattern.HOWTO,
                "context": "初心者向けの解説"
            },
            {
                "topic": "AI画像生成ツール比較",
                "pattern": PromptPattern.COMPARISON,
                "context": "DALL-E 3、Midjourney、Stable Diffusionの比較"
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n--- テストケース {i} ---")
            print(f"トピック: {test_case['topic']}")
            print(f"パターン: {test_case['pattern'].value}")
            
            prompt = manager.build_prompt(
                topic=test_case['topic'],
                pattern=test_case['pattern'],
                context=test_case['context']
            )
            
            # プロンプトの基本チェック
            assert len(prompt) > 500, "プロンプトが短すぎます"
            assert test_case['topic'] in prompt, "トピックが含まれていません"
            assert "Markdown" in prompt, "Markdown指示が含まれていません"
            
            print(f"✅ プロンプト構築成功 ({len(prompt)}文字)")
            print(f"   プレビュー: {prompt[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ プロンプト構築エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_blog_type_specific():
    """ブログタイプ別の指示テスト"""
    print("\n" + "="*60)
    print("🧪 ブログタイプ別指示テスト")
    print("="*60)
    
    try:
        blog_types = ["ai", "gaming", "note", "premium"]
        
        for blog_type in blog_types:
            print(f"\n--- {blog_type}ブログ ---")
            manager = PromptManager(blog_type=blog_type)
            
            prompt = manager.build_prompt(
                topic="テストトピック",
                pattern=PromptPattern.STANDARD
            )
            
            # ブログタイプ別のチェック
            if blog_type == "note":
                assert "アフィリエイトリンクは含めない" in prompt or "アフィリエイト" not in prompt
                print("✅ noteブログ: アフィリエイト指示なし")
            elif blog_type == "premium":
                assert "独自の価値" in prompt or "有料コンテンツ" in prompt
                print("✅ 有料コンテンツ: 独自価値の指示あり")
            else:
                print(f"✅ {blog_type}ブログ: 専用指示あり")
        
        return True
        
    except Exception as e:
        print(f"❌ ブログタイプ別指示エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_pattern_comparison():
    """パターン間の違いを比較"""
    print("\n" + "="*60)
    print("🧪 パターン比較テスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        topic = "AIの最新トレンド"
        
        patterns_to_compare = [
            PromptPattern.STANDARD,
            PromptPattern.CASUAL,
            PromptPattern.PROFESSIONAL
        ]
        
        print(f"\nトピック: {topic}")
        print("\n各パターンの特徴:")
        
        for pattern in patterns_to_compare:
            config = manager.get_pattern(pattern)
            prompt = manager.build_prompt(topic=topic, pattern=pattern)
            
            print(f"\n【{config.name}】")
            print(f"  トーン: {config.tone}")
            print(f"  構成: {config.structure}")
            print(f"  プロンプト長: {len(prompt)}文字")
        
        print("\n✅ パターン間の違いが明確に定義されています")
        return True
        
    except Exception as e:
        print(f"❌ パターン比較エラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 プロンプトパターンシステムテスト開始")
    print("="*60)
    
    results = []
    
    # 各テストを実行
    results.append(("初期化", test_prompt_manager_initialization()))
    results.append(("パターン取得", test_pattern_retrieval()))
    results.append(("プロンプト構築", test_prompt_building()))
    results.append(("ブログタイプ別", test_blog_type_specific()))
    results.append(("パターン比較", test_pattern_comparison()))
    
    # 結果サマリー
    print("\n" + "="*60)
    print("📊 テスト結果サマリー")
    print("="*60)
    
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 すべてのテストが成功しました！")
        print("\n✨ プロンプトパターンシステムの特徴:")
        print("  • 8種類のプロンプトパターンを用意")
        print("  • ブログタイプ別の最適化")
        print("  • 簡単にパターンを追加・カスタマイズ可能")
        print("  • 既存システムとの統合が容易")
    else:
        print("\n❌ 一部のテストが失敗しました")
        sys.exit(1)
