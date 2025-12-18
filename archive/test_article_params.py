#!/usr/bin/env python3
"""
Claude記事生成パラメータテストスクリプト

記事生成時のパラメータを調整してテストします。
"""

import os
import sys
import requests
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_article_generation_params():
    """記事生成のパラメータをテスト"""
    print("Claude記事生成パラメータテスト")
    print("=" * 40)
    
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
    
    # テスト用の簡単なプロンプト（記事生成の簡易版）
    prompt = """
    以下のトピックについて、**500文字程度**の簡単な記事を作成してください。
    
    トピック: AIの最新トレンド
    
    要件:
    - 最新の情報にすること
    - 一般読者にもわかりやすい言葉で
    - 3つの主要ポイントを含めること
    """
    
    # パラメータの組み合わせをテスト
    test_params = [
        {
            "name": "標準パラメータ",
            "model": "claude-sonnet-4-5-20250929",
            "max_tokens": 1000,
            "temperature": 0.7
        },
        {
            "name": "低温度設定",
            "model": "claude-sonnet-4-5-20250929",
            "max_tokens": 1000,
            "temperature": 0.3
        },
        {
            "name": "Claude 3.5 Sonnetで比較",
            "model": "claude-3-5-sonnet-20241022",
            "max_tokens": 1000,
            "temperature": 0.7
        }
    ]
    
    print("\nパラメータテストを実行中...")
    
    for params in test_params:
        print(f"\nテスト: {params['name']}")
        print(f"  モデル: {params['model']}")
        print(f"  最大トークン数: {params['max_tokens']}")
        print(f"  温度: {params['temperature']}")
        
        data = {
            "model": params['model'],
            "max_tokens": params['max_tokens'],
            "temperature": params['temperature'],
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        try:
            response = requests.post(
                api_url,
                headers=headers,
                json=data,
                timeout=60  # タイムアウトを60秒に設定
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['content'][0]['text']
                print(f"  ✅ 成功 - 生成された文字数: {len(content)}")
                # 最初の100文字を表示
                print(f"  内容（先頭100文字）: {content[:100]}...")
            else:
                print(f"  ❌ 失敗: {response.status_code} - {response.text[:100]}")
                
        except requests.exceptions.Timeout:
            print(f"  ⏱️  タイムアウト")
        except Exception as e:
            print(f"  ❌ エラー: {e}")
    
    return True

if __name__ == "__main__":
    success = test_article_generation_params()
    
    if success:
        print("\n🎉 記事生成パラメータテスト完了")
    else:
        print("\n💥 記事生成パラメータテスト失敗")
    
    sys.exit(0 if success else 1)