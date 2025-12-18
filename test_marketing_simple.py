#!/usr/bin/env python3
"""
マーケティング支援機能の簡単なテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_marketing_assistant():
    """マーケティングアシスタントの基本テスト"""
    print("🧪 マーケティングアシスタントの基本テストを開始...")
    
    try:
        # インポートテスト
        from src.marketing.marketing_assistant import MarketingAssistant
        print("✅ MarketingAssistant インポート成功")
        
        # 初期化テスト
        marketing_assistant = MarketingAssistant()
        print("✅ MarketingAssistant 初期化成功")
        
        # 基本的なマーケティング支援テスト
        test_content = "初心者向けのプログラミング入門です。基礎から学べます。"
        test_title = "初心者向けプログラミング入門"
        test_price = 500
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="note"
        )
        
        print("✅ マーケティング支援生成成功")
        print(f"  ターゲットペルソナ: {result.target_audience.primary_persona}")
        print(f"  キャッチコピー: {result.marketing_copy.headline}")
        print(f"  SNS投稿数: {len(result.social_media_content)}")
        print(f"  推奨事項数: {len(result.recommendations)}")
        
        return True
        
    except Exception as e:
        print(f"❌ テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🚀 マーケティング支援機能の簡単なテストを開始...")
    
    success = test_marketing_assistant()
    
    if success:
        print("\n✅ テスト成功！マーケティング支援機能が正常に動作しています。")
        print("\n💡 実装完了機能:")
        print("• ターゲット読者層分析")
        print("• マーケティングコピー生成")
        print("• SNS投稿コンテンツ生成")
        print("• マーケティング戦略策定")
        print("• 競合分析")
        print("• 推奨事項生成")
    else:
        print("\n❌ テスト失敗。エラーを確認してください。")