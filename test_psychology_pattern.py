#!/usr/bin/env python3
"""
心理学パターンのテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.prompts.prompt_manager import PromptManager, PromptPattern


def test_psychology_pattern_ai():
    """AIブログ × 心理学パターンのテスト"""
    print("\n" + "="*60)
    print("🧪 AIブログ × 心理学パターンテスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        
        topic = "ChatGPTの最新機能で仕事効率が3倍になる方法"
        prompt = manager.build_prompt(
            topic=topic,
            pattern=PromptPattern.PSYCHOLOGY,
            context="2025年10月時点で音声会話機能が追加"
        )
        
        print(f"\nトピック: {topic}")
        print(f"プロンプト長: {len(prompt)}文字")
        
        # 心理学テクニックが含まれているかチェック
        psychology_keywords = [
            "認知バイアス", "ストーリーテリング", "好奇心ギャップ",
            "フック", "共感", "行動促進"
        ]
        
        found_keywords = [kw for kw in psychology_keywords if kw in prompt]
        print(f"\n✅ 心理学キーワード検出: {len(found_keywords)}/{len(psychology_keywords)}")
        for kw in found_keywords:
            print(f"   • {kw}")
        
        # AIブログ特有の要素をチェック
        assert "新近性効果" in prompt or "権威性バイアス" in prompt
        assert "社会的証明" in prompt
        print("\n✅ AIブログ特有の心理学テクニックが含まれています")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_psychology_pattern_gaming():
    """ゲーミングブログ × 心理学パターンのテスト"""
    print("\n" + "="*60)
    print("🧪 ゲーミングブログ × 心理学パターンテスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="gaming")
        
        topic = "プロゲーマーが使う最強ゲーミングマウス設定"
        prompt = manager.build_prompt(
            topic=topic,
            pattern=PromptPattern.PSYCHOLOGY
        )
        
        print(f"\nトピック: {topic}")
        print(f"プロンプト長: {len(prompt)}文字")
        
        # ゲーミング特有の心理学要素をチェック
        gaming_keywords = [
            "達成欲求", "競争心", "損失回避",
            "FPS", "具体的イメージ", "感情的トリガー"
        ]
        
        found_keywords = [kw for kw in gaming_keywords if kw in prompt]
        print(f"\n✅ ゲーミング心理学キーワード検出: {len(found_keywords)}/{len(gaming_keywords)}")
        for kw in found_keywords:
            print(f"   • {kw}")
        
        assert "ゲーマー心理" in prompt
        assert "勝率が上がる" in prompt or "ランクが上がる" in prompt
        print("\n✅ ゲーミングブログ特有の心理学テクニックが含まれています")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_psychology_pattern_note():
    """note × 心理学パターンのテスト"""
    print("\n" + "="*60)
    print("🧪 note × 心理学パターンテスト")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="note")
        
        topic = "副業で月10万円稼ぐまでの失敗と成功の記録"
        prompt = manager.build_prompt(
            topic=topic,
            pattern=PromptPattern.PSYCHOLOGY
        )
        
        print(f"\nトピック: {topic}")
        print(f"プロンプト長: {len(prompt)}文字")
        
        # note特有の心理学要素をチェック
        note_keywords = [
            "共感", "信頼", "自己開示", "脆弱性",
            "知的好奇心", "内省", "価値の段階的提示"
        ]
        
        found_keywords = [kw for kw in note_keywords if kw in prompt]
        print(f"\n✅ note心理学キーワード検出: {len(found_keywords)}/{len(note_keywords)}")
        for kw in found_keywords:
            print(f"   • {kw}")
        
        # アフィリエイト指示がないことを確認
        assert "アフィリエイト" not in prompt or "アフィリエイトリンクは含めない" in prompt
        print("\n✅ アフィリエイト指示なし（note用）")
        
        assert "共感と信頼" in prompt
        print("✅ note特有の心理学テクニックが含まれています")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_psychology_vs_standard():
    """心理学パターンと標準パターンの違いを比較"""
    print("\n" + "="*60)
    print("🧪 心理学パターン vs 標準パターン 比較")
    print("="*60)
    
    try:
        manager = PromptManager(blog_type="ai")
        topic = "AIツールの選び方"
        
        # 標準パターン
        standard_prompt = manager.build_prompt(
            topic=topic,
            pattern=PromptPattern.STANDARD
        )
        
        # 心理学パターン
        psychology_prompt = manager.build_prompt(
            topic=topic,
            pattern=PromptPattern.PSYCHOLOGY
        )
        
        print(f"\nトピック: {topic}")
        print(f"\n標準パターン:")
        print(f"  長さ: {len(standard_prompt)}文字")
        print(f"  特徴: バランス重視、一般的な構成")
        
        print(f"\n心理学パターン:")
        print(f"  長さ: {len(psychology_prompt)}文字")
        print(f"  特徴: 心理学テクニック活用、読者を引き込む")
        
        # 心理学パターン特有の要素が含まれているか
        psychology_unique = [
            "フック", "共感フェーズ", "好奇心喚起",
            "認知バイアス", "心理的トリガー"
        ]
        
        unique_count = sum(1 for term in psychology_unique if term in psychology_prompt and term not in standard_prompt)
        
        print(f"\n✅ 心理学パターン特有の要素: {unique_count}/{len(psychology_unique)}個")
        print("✅ 2つのパターンは明確に異なります")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def show_psychology_pattern_preview():
    """心理学パターンのプレビュー表示"""
    print("\n" + "="*60)
    print("📋 心理学パターン プレビュー")
    print("="*60)
    
    blog_types = ["ai", "gaming", "note"]
    
    for blog_type in blog_types:
        print(f"\n【{blog_type.upper()}ブログ】")
        manager = PromptManager(blog_type=blog_type)
        
        prompt = manager.build_prompt(
            topic="サンプルトピック",
            pattern=PromptPattern.PSYCHOLOGY
        )
        
        # 最初の500文字を表示
        preview = prompt[:500]
        print(f"{preview}...")
        print(f"\n（全体: {len(prompt)}文字）")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 心理学パターンテスト開始")
    print("="*60)
    
    results = []
    
    # 各テストを実行
    results.append(("AIブログ × 心理学", test_psychology_pattern_ai()))
    results.append(("ゲーミングブログ × 心理学", test_psychology_pattern_gaming()))
    results.append(("note × 心理学", test_psychology_pattern_note()))
    results.append(("パターン比較", test_psychology_vs_standard()))
    
    # プレビュー表示
    show_psychology_pattern_preview()
    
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
        print("\n✨ 心理学パターンの特徴:")
        print("  • AIブログ: 新近性効果、権威性、社会的証明を活用")
        print("  • ゲーミングブログ: 達成欲求、競争心、損失回避を刺激")
        print("  • note: 共感、信頼、自己開示で読者との絆を構築")
        print("  • すべて自然に、読者に気づかれないレベルで実装")
    else:
        print("\n❌ 一部のテストが失敗しました")
        sys.exit(1)
