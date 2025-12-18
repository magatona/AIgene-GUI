#!/usr/bin/env python3
"""
JSON問題修正のテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_json_fix():
    """JSON問題修正のテスト"""
    
    print("🧪 JSON問題修正テストを開始...")
    
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        # テスト用のGemini記事生成器を初期化
        generator = GeminiArticleGenerator(blog_type="ai")
        
        # 制御文字を含むJSON文字列をテスト
        test_json = '{"title": "テスト記事", "content": "これは\x0bテスト\x0c記事です"}'
        
        print(f"📝 テスト用JSON: {repr(test_json)}")
        
        # 制御文字除去をテスト
        cleaned_json = generator._clean_json_string(test_json)
        
        print(f"🧹 クリーニング後: {repr(cleaned_json)}")
        
        # JSON解析をテスト
        import json
        parsed_data = json.loads(cleaned_json)
        
        print(f"✅ JSON解析成功: {parsed_data}")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_json_fix()
    
    if success:
        print("\n🎉 JSON問題修正テスト成功！")
        print("💡 制御文字除去機能が正常に動作しています。")
    else:
        print("\n⚠️ JSON問題修正テスト失敗")
        print("🔧 問題を修正してから再実行してください。")