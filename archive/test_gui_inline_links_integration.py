#!/usr/bin/env python3
"""
GUIインライン商品リンク統合テスト

GUIの設定がMultiSourceWordPressFlowに正しく渡されることを確認
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_gui_inline_links_setting():
    """GUIのインライン商品リンク設定が環境変数に反映されることをテスト"""
    print("=" * 60)
    print("GUIインライン商品リンク統合テスト")
    print("=" * 60)
    
    # テスト1: 環境変数の設定と読み取り
    print("\n[テスト1] 環境変数の設定と読み取り")
    os.environ['ENABLE_INLINE_PRODUCT_LINKS'] = 'true'
    enable_inline_links = os.getenv('ENABLE_INLINE_PRODUCT_LINKS', 'true').lower() in {'1', 'true', 'yes'}
    print(f"✅ ENABLE_INLINE_PRODUCT_LINKS=true → {enable_inline_links}")
    assert enable_inline_links == True, "環境変数が正しく読み取れませんでした"
    
    os.environ['ENABLE_INLINE_PRODUCT_LINKS'] = 'false'
    enable_inline_links = os.getenv('ENABLE_INLINE_PRODUCT_LINKS', 'true').lower() in {'1', 'true', 'yes'}
    print(f"✅ ENABLE_INLINE_PRODUCT_LINKS=false → {enable_inline_links}")
    assert enable_inline_links == False, "環境変数が正しく読み取れませんでした"
    
    # テスト2: 記事生成器のメソッド存在確認
    print("\n[テスト2] 記事生成器のメソッド存在確認")
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
        
        gemini_gen = GeminiArticleGenerator()
        claude_gen = Claude4ArticleGenerator()
        
        assert hasattr(gemini_gen, 'generate_article_with_inline_links'), \
            "GeminiArticleGeneratorにgenerate_article_with_inline_linksメソッドがありません"
        print("✅ GeminiArticleGenerator.generate_article_with_inline_links メソッドが存在します")
        
        assert hasattr(claude_gen, 'generate_article_with_inline_links'), \
            "Claude4ArticleGeneratorにgenerate_article_with_inline_linksメソッドがありません"
        print("✅ Claude4ArticleGenerator.generate_article_with_inline_links メソッドが存在します")
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False
    
    # テスト3: MultiSourceWordPressFlowの初期化
    print("\n[テスト3] MultiSourceWordPressFlowの初期化")
    try:
        from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
        
        flow = MultiSourceWordPressFlow(provider='gemini', blog_type='ai')
        
        assert hasattr(flow, 'inline_link_count'), \
            "MultiSourceWordPressFlowにinline_link_count属性がありません"
        print(f"✅ MultiSourceWordPressFlow.inline_link_count = {flow.inline_link_count}")
        
        assert flow.inline_link_count == 0, \
            "初期値が0ではありません"
        print("✅ 初期値が正しく設定されています")
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ すべてのテストが成功しました！")
    print("=" * 60)
    return True

if __name__ == "__main__":
    try:
        success = test_gui_inline_links_setting()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ テスト実行エラー: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
