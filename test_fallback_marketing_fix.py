#!/usr/bin/env python3
"""
フォールバックマーケティングデータの修正テスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_fallback_marketing_data():
    """フォールバックマーケティングデータのテスト"""
    print("🧪 フォールバックマーケティングデータのテストを開始...")
    
    try:
        from src.flows.premium_content_flow import PremiumContentFlow
        
        # フローを初期化
        flow = PremiumContentFlow(provider="gemini", platform="note")
        
        # フォールバックマーケティングデータを生成
        title = "AI時代に必要な能力"
        price = 400
        platform = "note"
        
        marketing_data = flow._create_fallback_marketing_data(title, price, platform)
        
        print("✅ フォールバックマーケティングデータ生成成功")
        
        # 属性の存在確認
        assert hasattr(marketing_data, 'marketing_copy'), "marketing_copy属性が存在しません"
        assert hasattr(marketing_data.marketing_copy, 'headline'), "headline属性が存在しません"
        assert hasattr(marketing_data, 'social_media_content'), "social_media_content属性が存在しません"
        assert hasattr(marketing_data, 'marketing_strategy'), "marketing_strategy属性が存在しません"
        
        print("✅ 必要な属性の存在確認完了")
        
        # 内容確認
        print(f"📝 ヘッドライン: {marketing_data.marketing_copy.headline}")
        print(f"📱 SNS投稿数: {len(marketing_data.social_media_content)}")
        print(f"🎯 ポジショニング: {marketing_data.marketing_strategy.positioning}")
        
        # ファイル保存テスト
        from src.utils.premium_file_manager import PremiumFileManager
        import tempfile
        
        with tempfile.TemporaryDirectory() as temp_dir:
            file_manager = PremiumFileManager(base_output_dir=temp_dir)
            
            # テスト用結果データ
            test_result = {
                'title': title,
                'content': 'テスト用コンテンツ' * 100,
                'platform': platform,
                'marketing_assistance': marketing_data
            }
            
            # マーケティング素材保存テスト
            marketing_path = file_manager.save_marketing_materials(test_result)
            
            if marketing_path and marketing_path.exists():
                print("✅ マーケティング素材保存テスト成功")
                print(f"📁 保存先: {marketing_path}")
            else:
                print("❌ マーケティング素材保存テスト失敗")
                return False
        
        print("🎉 すべてのテストが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_fallback_marketing_data()
    if success:
        print("\n✅ フォールバックマーケティングデータの修正が完了しました！")
        print("次回の有料コンテンツ生成では、マーケティング素材も正常に保存されるはずです。")
    else:
        print("\n❌ まだ問題があります。修正が必要です。")