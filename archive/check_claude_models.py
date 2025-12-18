#!/usr/bin/env python3
"""
Claudeモデル確認スクリプト

使用可能なClaudeモデルを確認します。
"""

import os
import sys
import requests
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def check_claude_models():
    """Claudeで使用可能なモデルを確認"""
    print("Claudeモデル確認")
    print("=" * 30)
    
    # APIキーの確認
    api_key = os.getenv('CLAUDE_API_KEY')
    if not api_key:
        print("❌ エラー: CLAUDE_API_KEY環境変数が設定されていません")
        return False
    
    print(f"APIキー: {api_key[:8]}{'*' * (len(api_key) - 8) if len(api_key) > 8 else ''}")
    
    # モデルリストを取得するエンドポイント（Anthropic APIにはこのエンドポイントがないため、
    # 代わりに一般的に利用可能なモデルをテストします）
    models_to_test = [
        "claude-sonnet-4-5-20250929",
        "claude-3-5-sonnet-20241022",
        "claude-3-5-haiku-20241022",
        "claude-3-opus-20240229",
        "claude-3-sonnet-20240229",
        "claude-3-haiku-20240307"
    ]
    
    # APIエンドポイントとヘッダー
    api_url = "https://api.anthropic.com/v1/messages"
    headers = {
        'Content-Type': 'application/json',
        'x-api-key': api_key,
        'anthropic-version': '2023-06-01'
    }
    
    print("\nモデルテストを実行中...")
    
    available_models = []
    
    for model in models_to_test:
        print(f"\nテスト中: {model}")
        
        # 簡単なテストメッセージ
        data = {
            "model": model,
            "max_tokens": 50,
            "temperature": 0.7,
            "messages": [
                {
                    "role": "user",
                    "content": "Hi"
                }
            ]
        }
        
        try:
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                timeout=15
            )
            
            if response.status_code == 200:
                print(f"  ✅ 利用可能")
                available_models.append(model)
            elif response.status_code == 404:
                print(f"  ❌ モデルが見つかりません")
            elif response.status_code == 400:
                print(f"  ❌ 無効なリクエスト: {response.text[:100]}")
            else:
                print(f"  ❓ ステータス {response.status_code}: {response.text[:100]}")
                
        except requests.exceptions.Timeout:
            print(f"  ⏱️  タイムアウト")
        except Exception as e:
            print(f"  ❌ エラー: {e}")
    
    print("\n" + "=" * 50)
    print("利用可能なモデル:")
    for model in available_models:
        print(f"  ✅ {model}")
    
    if not available_models:
        print("  利用可能なモデルが見つかりませんでした")
        return False
    
    return True

if __name__ == "__main__":
    success = check_claude_models()
    
    if success:
        print("\n🎉 モデル確認完了")
    else:
        print("\n💥 モデル確認失敗")
    
    sys.exit(0 if success else 1)