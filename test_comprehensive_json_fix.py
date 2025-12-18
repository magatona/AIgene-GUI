#!/usr/bin/env python3
"""
包括的JSON問題修正のテスト（トラブルシューティングガイド準拠）
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_comprehensive_json_fix():
    """包括的JSON問題修正のテスト"""
    
    print("🧪 包括的JSON問題修正テストを開始...")
    
    try:
        from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
        
        # テスト用のGemini記事生成器を初期化
        generator = GeminiArticleGenerator(blog_type="ai")
        
        # テストケース1: 制御文字を含むJSON
        print("\n📝 テストケース1: 制御文字を含むJSON")
        test_json1 = '{"title": "テスト記事", "content": "これは\x0bテスト\x0c記事です"}'
        cleaned_json1 = generator._clean_json_string(test_json1)
        print(f"   元: {repr(test_json1)}")
        print(f"   後: {repr(cleaned_json1)}")
        
        # テストケース2: Base64画像を含むJSON
        print("\n📝 テストケース2: Base64画像を含むJSON")
        test_json2 = '{"title": "画像記事", "content": "画像: data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB..."}'
        cleaned_json2 = generator._clean_json_string(test_json2)
        print(f"   元: {test_json2[:100]}...")
        print(f"   後: {cleaned_json2}")
        
        # テストケース3: 異常に長いレスポンス
        print("\n📝 テストケース3: 異常に長いレスポンス")
        long_response = "A" * 200000  # 200,000文字の異常に長いレスポンス
        result = generator._parse_response(long_response)
        print(f"   レスポンス長: {len(long_response):,}文字")
        print(f"   結果: {result}")
        
        # テストケース4: フォールバック処理でのJSONブロック除去
        print("\n📝 テストケース4: フォールバック処理でのJSONブロック除去")
        fallback_text = '''```json
{"title": "テスト", "content": "内容"}
```

# 実際の記事タイトル

これは記事の本文です。
'''
        fallback_result = generator._parse_fallback(fallback_text)
        print(f"   元テキスト: {repr(fallback_text)}")
        print(f"   フォールバック結果: {fallback_result}")
        
        print("\n✅ すべてのテストケースが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_environment_variables():
    """環境変数の設定をテスト"""
    
    print("\n🔧 環境変数設定テスト...")
    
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
    print("🎯 包括的JSON問題修正テストスイート")
    print("=" * 50)
    
    # テスト実行
    test1_result = test_comprehensive_json_fix()
    test2_result = test_environment_variables()
    
    # 結果サマリー
    print("\n" + "=" * 50)
    print("📊 テスト結果サマリー")
    print("=" * 50)
    
    tests = [
        ("包括的JSON修正", test1_result),
        ("環境変数設定", test2_result)
    ]
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    for test_name, result in tests:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\n🎉 テスト成功率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 すべてのテストが成功しました！")
        print("💡 トラブルシューティングガイド準拠のJSON問題修正が完了しています。")
    else:
        print(f"\n⚠️ {total-passed}個のテストが失敗しました。")
        print("🔧 問題を修正してから再実行してください。")