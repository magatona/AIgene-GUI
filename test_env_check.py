#!/usr/bin/env python3
"""
環境変数設定チェック
"""

import os
from dotenv import load_dotenv

load_dotenv()

def test_environment_variables():
    """環境変数の設定をテスト"""
    
    print("🔧 環境変数設定テスト...")
    
    # 推奨設定をチェック
    recommended_settings = {
        'ENABLE_RAW_CODE_DETECTION': 'true',
        'ENABLE_RAW_CODE_CLEANING': 'true',
        'RAW_CODE_MAX_LENGTH': '100000',
        'RAW_CODE_LOG_SAMPLE_LENGTH': '500',
        'ENABLE_IMAGE_GENERATION': 'false'
    }
    
    all_correct = True
    
    for key, expected_value in recommended_settings.items():
        actual_value = os.getenv(key, 'NOT_SET')
        status = "✅" if actual_value == expected_value else "❌"
        print(f"   {status} {key}: {actual_value} (期待値: {expected_value})")
        
        if actual_value != expected_value:
            all_correct = False
    
    if all_correct:
        print("✅ すべての環境変数が正しく設定されています！")
    else:
        print("⚠️ 一部の環境変数が推奨設定と異なります。")
    
    return all_correct

if __name__ == "__main__":
    success = test_environment_variables()
    
    if success:
        print("\n🎉 環境変数設定テスト成功！")
        print("💡 トラブルシューティングガイド準拠の設定が完了しています。")
    else:
        print("\n⚠️ 環境変数設定に問題があります。")
        print("🔧 .envファイルを確認してください。")