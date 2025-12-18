#!/usr/bin/env python3
"""
Gemini商品推薦テストスクリプト

Gemini商品推薦機能のテストを行います。
"""

import os
import sys
import json
import asyncio
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

async def test_gemini_product_recommendation():
    """Gemini商品推薦のテスト"""
    print("Gemini商品推薦テスト")
    print("=" * 30)
    
    try:
        # GeminiProductRecommenderのインポート
        from src.generators.gemini_product_recommender import GeminiProductRecommender
        from src.generators.mcp_enhanced_gemini_recommender import MCPEnhancedGeminiRecommender
        
        # 通常のGemini商品推薦システムのテスト
        print("1. 通常のGemini商品推薦システムをテスト中...")
        recommender = GeminiProductRecommender()
        
        # テストクエリ
        test_query = "AI機能付きのスマートスピーカー"
        test_category = "electronics"
        print(f"   テストクエリ: {test_query}")
        print(f"   カテゴリ: {test_category}")
        
        # 商品推薦の実行
        print("   商品推薦を実行中...")
        result = recommender.recommend_products(test_query, test_category)
        
        if result["success"]:
            print("   ✅ 商品推薦成功")
            print(f"   使用モデル: {result.get('model_used', 'N/A')}")
            print(f"   文字数: {len(result.get('content', ''))}")
        else:
            print(f"   ❌ 商品推薦失敗: {result.get('error', 'Unknown error')}")
        
        # MCP拡張Gemini商品推薦システムのテスト
        print("\n2. MCP拡張Gemini商品推薦システムをテスト中...")
        enhanced_recommender = MCPEnhancedGeminiRecommender()
        
        # モデル情報の表示
        model_info = enhanced_recommender.get_model_info()
        print(f"   使用モデル: {model_info['model']}")
        print(f"   MCP有効: {model_info['mcp_enabled']}")
        
        # テストクエリ
        test_query2 = "最新のAIスマートフォン"
        test_category2 = "smartphones"
        print(f"   テストクエリ: {test_query2}")
        print(f"   カテゴリ: {test_category2}")
        
        # 拡張商品推薦の実行
        print("   拡張商品推薦を実行中...")
        enhanced_result = await enhanced_recommender.recommend_enhanced_products(test_query2, test_category2)
        
        if enhanced_result["success"]:
            print("   ✅ 拡張商品推薦成功")
            print(f"   文字数: {len(enhanced_result.get('content', ''))}")
            
            # メタデータの表示
            metadata = enhanced_result.get("metadata", {})
            if metadata:
                print(f"   生成時間: {metadata.get('generation_time', 'N/A'):.2f}秒")
                print(f"   使用モデル: {metadata.get('model_used', 'N/A')}")
                print(f"   MCP拡張: {metadata.get('mcp_enhanced', False)}")
                enhancements = metadata.get('enhancements', [])
                if enhancements:
                    print(f"   適用された拡張: {', '.join(enhancements)}")
            
            # 推薦内容の冒頭部分を表示
            content = enhanced_result.get('content', '')
            if content:
                print("\n   推薦内容の冒頭部分:")
                print("   " + content[:300].replace("\n", "\n   ") + "..." if len(content) > 300 else content)
            
            # 結果をJSONファイルに保存
            output_file = f"gemini_product_recommendation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(enhanced_result, f, ensure_ascii=False, indent=2)
            print(f"\n   結果をファイルに保存しました: {output_file}")
        else:
            print(f"   ❌ 拡張商品推薦失敗: {enhanced_result.get('error', 'Unknown error')}")
            
        return True
        
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" Gemini商品推薦テスト開始")
    print("=" * 50)
    
    # 非同期関数を実行
    success = asyncio.run(test_gemini_product_recommendation())
    
    if success:
        print("\n🎉 Gemini商品推薦テスト成功")
    else:
        print("\n💥 Gemini商品推薦テスト失敗")
    
    sys.exit(0 if success else 1)