#!/usr/bin/env python3
"""
GeminiArticleGeneratorのブログタイプ対応テスト
"""

import logging
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_blog_type_initialization():
    """ブログタイプの初期化テスト"""
    print("\n=== ブログタイプ初期化テスト ===")
    
    # AIブログタイプ（デフォルト）
    generator_ai = GeminiArticleGenerator()
    assert generator_ai.blog_type == "ai", "デフォルトのブログタイプはaiであるべき"
    print("✅ デフォルトブログタイプ: ai")
    
    # AIブログタイプ（明示的）
    generator_ai_explicit = GeminiArticleGenerator(blog_type="ai")
    assert generator_ai_explicit.blog_type == "ai", "明示的なaiブログタイプが設定されるべき"
    print("✅ 明示的なAIブログタイプ: ai")
    
    # ゲーミングブログタイプ
    generator_gaming = GeminiArticleGenerator(blog_type="gaming")
    assert generator_gaming.blog_type == "gaming", "ゲーミングブログタイプが設定されるべき"
    print("✅ ゲーミングブログタイプ: gaming")
    
    # 無効なブログタイプ（デフォルトにフォールバック）
    generator_invalid = GeminiArticleGenerator(blog_type="invalid")
    assert generator_invalid.blog_type == "ai", "無効なブログタイプはaiにフォールバックすべき"
    print("✅ 無効なブログタイプはaiにフォールバック")
    
    print("\n✅ すべての初期化テストが成功しました")

def test_prompt_generation():
    """プロンプト生成テスト"""
    print("\n=== プロンプト生成テスト ===")
    
    # AIブログ用プロンプト
    generator_ai = GeminiArticleGenerator(blog_type="ai")
    prompt_ai = generator_ai._build_prompt("AIの最新動向")
    
    # AIブログ特有のキーワードをチェック
    assert "技術的な正確性" in prompt_ai, "AIプロンプトに技術的な正確性が含まれるべき"
    assert "エンタープライズ" in prompt_ai, "AIプロンプトにエンタープライズが含まれるべき"
    assert "AI/ML エンジニア" in prompt_ai, "AIプロンプトに対象読者が含まれるべき"
    print("✅ AIブログ用プロンプトに必要なキーワードが含まれています")
    
    # ゲーミングブログ用プロンプト
    generator_gaming = GeminiArticleGenerator(blog_type="gaming")
    prompt_gaming = generator_gaming._build_prompt("ゲーミングマウスのレビュー")
    
    # ゲーミングブログ特有のキーワードをチェック
    assert "FPS" in prompt_gaming, "ゲーミングプロンプトにFPSが含まれるべき"
    assert "レイテンシ" in prompt_gaming, "ゲーミングプロンプトにレイテンシが含まれるべき"
    assert "ゲーマー" in prompt_gaming, "ゲーミングプロンプトにゲーマーが含まれるべき"
    assert "コストパフォーマンス" in prompt_gaming, "ゲーミングプロンプトにコストパフォーマンスが含まれるべき"
    print("✅ ゲーミングブログ用プロンプトに必要なキーワードが含まれています")
    
    # プロンプトが異なることを確認
    assert prompt_ai != prompt_gaming, "AIとゲーミングのプロンプトは異なるべき"
    print("✅ AIとゲーミングで異なるプロンプトが生成されます")
    
    print("\n✅ すべてのプロンプト生成テストが成功しました")

def test_method_existence():
    """必要なメソッドの存在確認"""
    print("\n=== メソッド存在確認テスト ===")
    
    generator = GeminiArticleGenerator()
    
    # 必要なメソッドが存在することを確認
    assert hasattr(generator, '_build_prompt'), "_build_promptメソッドが存在すべき"
    assert hasattr(generator, '_build_ai_prompt'), "_build_ai_promptメソッドが存在すべき"
    assert hasattr(generator, '_build_gaming_prompt'), "_build_gaming_promptメソッドが存在すべき"
    
    print("✅ すべての必要なメソッドが存在します")
    print("  - _build_prompt")
    print("  - _build_ai_prompt")
    print("  - _build_gaming_prompt")
    
    print("\n✅ すべてのメソッド存在確認テストが成功しました")

if __name__ == "__main__":
    try:
        test_blog_type_initialization()
        test_prompt_generation()
        test_method_existence()
        
        print("\n" + "="*50)
        print("🎉 すべてのテストが成功しました！")
        print("="*50)
        
    except AssertionError as e:
        print(f"\n❌ テスト失敗: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
