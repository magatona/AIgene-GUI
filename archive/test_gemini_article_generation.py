#!/usr/bin/env python3
"""
Gemini記事生成テストスクリプト

Gemini記事生成機能のテストを行います。
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_gemini_article_generation():
    """Gemini記事生成のテスト"""
    print("Gemini記事生成テスト")
    print("=" * 30)
    
    try:
        # GeminiArticleGeneratorのインポート
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        # 記事生成器の初期化
        print("Gemini記事生成器を初期化中...")
        generator = GeminiArticleGenerator()
        
        # テストトピック
        test_topic = "AIの最新トレンドとその社会への影響"
        print(f"テストトピック: {test_topic}")
        
        # 記事生成の実行
        print("\n記事生成を実行中...")
        result = generator.generate_article(test_topic)
        
        if result.success:
            print("✅ 記事生成成功")
            print(f"使用モデル: {result.model_used}")
            print(f"タイトル: {result.title}")
            print(f"品質スコア: {result.quality_score}")
            print(f"文字数: {len(result.content)}")
            
            # 記事の冒頭部分を表示
            print("\n記事の冒頭部分:")
            print(result.content[:500] + "..." if len(result.content) > 500 else result.content)
            
            # 結果をファイルに保存
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"generated_article_{timestamp}.md"
            filepath = os.path.join("articles", filename)
            
            # articlesディレクトリが存在しない場合は作成
            os.makedirs("articles", exist_ok=True)
            
            # 記事をファイルに保存
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(result.content)
            
            print(f"\n📝 記事をファイルに保存しました: {filepath}")
            
            # 結果のメタデータをJSONファイルに保存
            metadata = {
                "success": result.success,
                "title": result.title,
                "quality_score": result.quality_score,
                "content_length": len(result.content),
                "model_used": result.model_used,
                "timestamp": timestamp
            }
            
            metadata_filename = f"generated_article_{timestamp}_metadata.json"
            metadata_filepath = os.path.join("articles", metadata_filename)
            
            with open(metadata_filepath, "w", encoding="utf-8") as f:
                json.dump(metadata, f, ensure_ascii=False, indent=2)
            
            print(f"📝 メタデータをファイルに保存しました: {metadata_filepath}")
            
        else:
            print(f"❌ 記事生成失敗: {result.error}")
            return False
            
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print(" Gemini記事生成テスト開始")
    print("=" * 50)
    
    success = test_gemini_article_generation()
    
    if success:
        print("\n🎉 Gemini記事生成テスト成功")
    else:
        print("\n💥 Gemini記事生成テスト失敗")
    
    sys.exit(0 if success else 1)