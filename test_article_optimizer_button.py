#!/usr/bin/env python3
"""
記事最適化投稿ボタンのテスト

このテストは、AIgene Complete GUIに記事最適化投稿ボタンが
正しく追加されているかを確認します。
"""

import sys
import os

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_article_optimizer_button():
    """記事最適化投稿ボタンの存在を確認"""
    try:
        from src.gui.aigene_complete_gui import AIgeneCompleteGUI
        
        print("✅ AIgeneCompleteGUIモジュールのインポート成功")
        
        # GUIクラスにopen_article_optimizer_windowメソッドが存在するか確認
        assert hasattr(AIgeneCompleteGUI, 'open_article_optimizer_window'), \
            "open_article_optimizer_window メソッドが見つかりません"
        
        print("✅ open_article_optimizer_window メソッドが存在します")
        
        # メソッドが呼び出し可能か確認
        assert callable(getattr(AIgeneCompleteGUI, 'open_article_optimizer_window')), \
            "open_article_optimizer_window メソッドが呼び出し可能ではありません"
        
        print("✅ open_article_optimizer_window メソッドは呼び出し可能です")
        
        print("\n🎉 すべてのテストが成功しました！")
        print("\n📋 確認内容:")
        print("  1. AIgeneCompleteGUIモジュールが正常にインポートできる")
        print("  2. open_article_optimizer_windowメソッドが存在する")
        print("  3. メソッドが呼び出し可能である")
        print("\n💡 次のステップ:")
        print("  - GUIを起動して「📄 記事最適化投稿」ボタンをクリック")
        print("  - 記事最適化投稿ウィンドウが開くことを確認")
        
        return True
        
    except Exception as e:
        print(f"❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_article_optimizer_button()
    sys.exit(0 if success else 1)
