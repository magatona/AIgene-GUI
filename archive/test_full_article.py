#!/usr/bin/env python3
"""
Claude記事生成テストスクリプト

調整後のパラメータで記事生成をテストします。
"""

import os
import sys
import time
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_article_generation():
    """調整後のパラメータで記事生成をテスト"""
    print("Claude記事生成テスト")
    print("=" * 30)
    
    try:
        # Claude 4 Sonnet記事生成器のインポート
        from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
        
        # ジェネレータの初期化
        print("Claude 4 Sonnet記事生成器を初期化中...")
        generator = Claude4ArticleGenerator()
        
        # 使用するモデルの表示
        print(f"使用モデル: {generator.model}")
        print(f"最大トークン数: {4000}")  # 調整後の値
        
        # テスト用のトピック
        test_topic = "AIの最新トレンドとその社会への影響"
        print(f"\nテストトピック: {test_topic}")
        
        # 記事生成の開始
        print("\n記事生成を開始...")
        start_time = time.time()
        
        result = generator.generate_article(test_topic)
        
        end_time = time.time()
        elapsed_time = end_time - start_time
        
        if result.success:
            print(f"✅ 記事生成成功 (所要時間: {elapsed_time:.2f}秒)")
            print(f"タイトル: {result.title}")
            print(f"品質スコア: {result.quality_score}")
            print(f"文字数: {len(result.content)}")
            print("\n記事の冒頭部分:")
            print(result.content[:500] + "..." if len(result.content) > 500 else result.content)
        else:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"❌ テスト実行中にエラーが発生しました: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print(" Claude記事生成テスト開始")
    print("=" * 50)
    
    success = test_article_generation()
    
    if success:
        print("\n🎉 Claude記事生成テスト成功")
    else:
        print("\n💥 Claude記事生成テスト失敗")
    
    sys.exit(0 if success else 1)