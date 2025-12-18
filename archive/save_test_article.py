#!/usr/bin/env python3
"""
Claude記事保存スクリプト

生成された記事をファイルに保存します。
"""

import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def save_test_article():
    """生成された記事をファイルに保存"""
    print("Claude記事保存")
    print("=" * 30)
    
    try:
        # Claude 4 Sonnet記事生成器のインポート
        from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
        
        # ジェネレータの初期化
        print("Claude 4 Sonnet記事生成器を初期化中...")
        generator = Claude4ArticleGenerator()
        
        # 使用するモデルの表示
        print(f"使用モデル: {generator.model}")
        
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
            
            # 記事をファイルに保存
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"generated_article_{timestamp}.md"
            filepath = os.path.join("articles", filename)
            
            # articlesディレクトリが存在しない場合は作成
            os.makedirs("articles", exist_ok=True)
            
            # 記事をファイルに保存
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(result.content)
            
            print(f"\n📝 記事をファイルに保存しました: {filepath}")
            
            # 記事の冒頭部分を表示
            print("\n記事の冒頭部分:")
            print(result.content[:500] + "..." if len(result.content) > 500 else result.content)
            
            return True
        else:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"❌ 実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" Claude記事保存")
    print("=" * 50)
    
    success = save_test_article()
    
    if success:
        print("\n🎉 記事の保存成功")
    else:
        print("\n💥 記事の保存失敗")
    
    sys.exit(0 if success else 1)