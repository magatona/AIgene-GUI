#!/usr/bin/env python3
"""
Claudeモデルテストスクリプト

新しいClaudeモデルが使用可能かどうかをテストします。
"""

import os
import sys
import logging
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

# ロギング設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_claude_model():
    """Claudeモデルのテスト"""
    try:
        # Claude 4 Sonnet記事生成器のインポート
        from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
        
        # ジェネレータの初期化
        logger.info("Claude 4 Sonnet記事生成器を初期化中...")
        generator = Claude4ArticleGenerator()
        
        # 使用するモデルの表示
        logger.info(f"使用モデル: {generator.model}")
        
        # 簡単なテストメッセージを送信
        logger.info("モデル接続テストを実行中...")
        
        import requests
        
        # テスト用の簡単なプロンプト
        test_prompt = "Hello, これはテストメッセージです。短く答えてください。"
        
        data = {
            "model": generator.model,
            "max_tokens": 100,
            "temperature": 0.7,
            "messages": [
                {
                    "role": "user",
                    "content": test_prompt
                }
            ]
        }
        
        # APIリクエストの実行（実際の記事生成は行わない）
        response = requests.post(
            generator.api_url,
            headers=generator.headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            content = result['content'][0]['text']
            logger.info("✅ モデル接続テスト成功")
            logger.info(f"レスポンス: {content}")
            return True
        else:
            logger.error(f"❌ モデル接続テスト失敗: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"❌ テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    logger.info(" Claudeモデルテスト開始")
    logger.info("=" * 50)
    
    success = test_claude_model()
    
    if success:
        logger.info("🎉 Claudeモデルテスト完了 - 新しいモデルが使用可能です")
    else:
        logger.error("💥 Claudeモデルテスト失敗 - モデルの確認が必要です")
    
    sys.exit(0 if success else 1)