#!/usr/bin/env python3
"""
Claude API接続テストスクリプト

APIキーと接続をテストします。
"""

import os
import sys
import requests
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_claude_api():
    """Claude APIの基本的な接続をテスト"""
    print("Claude API接続テスト")
    print("=" * 30)
    
    # APIキーの確認
    api_key = os.getenv('CLAUDE_API_KEY')
    if not api_key:
        print("❌ エラー: CLAUDE_API_KEY環境変数が設定されていません")
        return False
    
    print(f"APIキー: {api_key[:8]}{'*' * (len(api_key) - 8) if len(api_key) > 8 else ''}")
    
    # APIエンドポイントとヘッダー
    api_url = "https://api.anthropic.com/v1/messages"
    headers = {
        'Content-Type': 'application/json',
        'x-api-key': api_key,
        'anthropic-version': '2023-06-01'
    }
    
    # 簡単なテストメッセージ
    data = {
        "model": "claude-sonnet-4-5-20250929",
        "max_tokens": 100,
        "temperature": 0.7,
        "messages": [
            {
                "role": "user",
                "content": "Hello! This is a connection test. Please respond with 'Connection successful' in English."
            }
        ]
    }
    
    print("\nAPIリクエストを送信中...")
    try:
        response = requests.post(
            api_url,
            headers=headers,
            json=data,
            timeout=30
        )
        
        print(f"ステータスコード: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['content'][0]['text']
            print(f"✅ レスポンス: {content}")
            return True
        else:
            print(f"❌ エラー: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ エラー: リクエストがタイムアウトしました")
        return False
    except requests.exceptions.ConnectionError:
        print("❌ エラー: 接続エラーが発生しました")
        return False
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == "__main__":
    success = test_claude_api()
    
    if success:
        print("\n🎉 Claude API接続テスト成功")
    else:
        print("\n💥 Claude API接続テスト失敗")
    
    sys.exit(0 if success else 1)