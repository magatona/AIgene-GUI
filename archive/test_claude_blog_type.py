#!/usr/bin/env python3
"""
Claude4ArticleGeneratorのブログタイプ対応テスト
"""

import os
import sys
import logging

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_blog_type_initialization():
    """ブログタイプの初期化テスト"""
    print("\n=== ブログタイプ初期化テスト ===")
    
    # AIブログタイプ（デフォルト）
    generator_ai = Claude4ArticleGenerator()
    assert generator_ai.blog_type == "ai", "デフォルトのブログタイプはaiであるべき"
    print("✅ デフォルトブログタイプ: ai")
    
    # AIブログタイプ（明示的）
    generator_ai_explicit = Claude4ArticleGenerator(blog_type="ai")
    assert generator_ai_explicit.blog_type == "ai", "明示的なaiブログタイプが設定されるべき"
    print("✅ 明示的AIブログタイプ: ai")
    
    # ゲーミングブログタイプ
    generator_gaming = Claude4ArticleGenerator(blog_type="gaming")
    assert generator_gaming.blog_type == "gaming", "ゲーミングブログタイプが設定されるべき"
    print("✅ ゲーミングブログタイプ: gaming")

def test_prompt_generation():
    """プロンプト生成テスト"""
    print("\n=== プロンプト生成テスト ===")
    
    # AIブログのプロンプト
    generator_ai = Claude4ArticleGenerator(blog_type="ai")
    prompt_ai = generator_ai._build_prompt("AIの最新動向")
    
    assert "技術的な正確性" in prompt_ai, "AIプロンプトに技術的な正確性が含まれるべき"
    assert "エンタープライズ" in prompt_ai, "AIプロンプトにエンタープライズが含まれるべき"
    assert "AI/ML エンジニア" in prompt_ai, "AIプロンプトに対象読者が含まれるべき"
    print("✅ AIブログプロンプト生成成功")
    print(f"   - プロンプト長: {len(prompt_ai)}文字")
    
    # ゲーミングブログのプロンプト
    generator_gaming = Claude4ArticleGenerator(blog_type="gaming")
    prompt_gaming = generator_gaming._build_prompt("ゲーミングマウスのレビュー")
    
    assert "FPS" in prompt_gaming, "ゲーミングプロンプトにFPSが含まれるべき"
    assert "レイテンシ" in prompt_gaming, "ゲーミングプロンプトにレイテンシが含まれるべき"
    assert "ゲーマー" in prompt_gaming, "ゲーミングプロンプトにゲーマーが含まれるべき"
    assert "コストパフォーマンス" in prompt_gaming, "ゲーミングプロンプトにコストパフォーマンスが含まれるべき"
    print("✅ ゲーミングブログプロンプト生成成功")
    print(f"   - プロンプト長: {len(prompt_gaming)}文字")

def test_prompt_differences():
    """AIとゲーミングのプロンプトの違いを確認"""
    print("\n=== プロンプト差異テスト ===")
    
    generator_ai = Claude4ArticleGenerator(blog_type="ai")
    generator_gaming = Claude4ArticleGenerator(blog_type="gaming")
    
    prompt_ai = generator_ai._build_prompt("最新技術")
    prompt_gaming = generator_gaming._build_prompt("最新技術")
    
    assert prompt_ai != prompt_gaming, "AIとゲーミングのプロンプトは異なるべき"
    print("✅ AIとゲーミングのプロンプトは異なる")
    
    # AIプロンプト特有のキーワード
    ai_keywords = ["技術的な正確性", "エンタープライズ", "AI/ML エンジニア"]
    for keyword in ai_keywords:
        assert keyword in prompt_ai, f"AIプロンプトに'{keyword}'が含まれるべき"
        assert keyword not in prompt_gaming, f"ゲーミングプロンプトに'{keyword}'は含まれないべき"
    print(f"✅ AIプロンプト特有のキーワード確認: {ai_keywords}")
    
    # ゲーミングプロンプト特有のキーワード
    gaming_keywords = ["FPS", "レイテンシ", "ゲーマー", "eスポーツ"]
    for keyword in gaming_keywords:
        assert keyword in prompt_gaming, f"ゲーミングプロンプトに'{keyword}'が含まれるべき"
        assert keyword not in prompt_ai, f"AIプロンプトに'{keyword}'は含まれないべき"
    print(f"✅ ゲーミングプロンプト特有のキーワード確認: {gaming_keywords}")

if __name__ == "__main__":
    try:
        print("Claude4ArticleGenerator ブログタイプ対応テスト開始")
        print("=" * 60)
        
        test_blog_type_initialization()
        test_prompt_generation()
        test_prompt_differences()
        
        print("\n" + "=" * 60)
        print("✅ 全てのテストが成功しました！")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ テスト失敗: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
