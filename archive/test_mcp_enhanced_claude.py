#!/usr/bin/env python3
"""
MCP拡張Claude記事生成テストスクリプト

MCP機能を使用したClaude記事生成のテストを行います。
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

def serialize_article_result(article_result):
    """ArticleResultオブジェクトをシリアライズ可能な辞書に変換"""
    if hasattr(article_result, '__dict__'):
        return {
            "success": getattr(article_result, 'success', False),
            "content": getattr(article_result, 'content', ''),
            "title": getattr(article_result, 'title', ''),
            "quality_score": getattr(article_result, 'quality_score', 0.0),
            "error": getattr(article_result, 'error', None)
        }
    return article_result

async def test_mcp_enhanced_claude():
    """MCP拡張Claude記事生成のテスト"""
    print("MCP拡張Claude記事生成テスト")
    print("=" * 30)
    
    try:
        # MCPEnhancedClaudeGeneratorのインポート
        from src.generators.claude.mcp_enhanced_claude_generator import MCPEnhancedClaudeGenerator
        
        # ジェネレータの初期化
        print("MCP拡張Claudeジェネレータを初期化中...")
        generator = MCPEnhancedClaudeGenerator()
        
        # モデル情報の表示
        model_info = generator.get_model_info()
        print(f"使用モデル: {model_info['model']}")
        print(f"MCP有効: {model_info['mcp_enabled']}")
        
        # テスト用のトピック
        test_topic = "Claude AIの最新機能とその応用"
        print(f"\nテストトピック: {test_topic}")
        
        # 拡張記事生成の開始
        print("\n🚀 MCP拡張記事生成を開始...")
        start_time = datetime.now()
        
        result = await generator.generate_enhanced_article(test_topic)
        
        end_time = datetime.now()
        elapsed_time = (end_time - start_time).total_seconds()
        
        if result["success"]:
            print(f"✅ 記事生成成功 (所要時間: {elapsed_time:.2f}秒)")
            print(f"タイトル: {result.get('title', 'N/A')}")
            print(f"品質スコア: {result.get('quality_score', 0)}")
            print(f"文字数: {len(result.get('content', ''))}")
            
            # メタデータの表示
            metadata = result.get("metadata", {})
            if metadata:
                print(f"生成時間: {metadata.get('generation_time', 'N/A'):.2f}秒")
                print(f"使用モデル: {metadata.get('model_used', 'N/A')}")
                print(f"MCP拡張: {metadata.get('mcp_enhanced', False)}")
                enhancements = metadata.get('enhancements', [])
                if enhancements:
                    print(f"適用された拡張: {', '.join(enhancements)}")
            
            # 記事の冒頭部分を表示
            content = result.get('content', '')
            if content:
                print("\n記事の冒頭部分:")
                print(content[:500] + "..." if len(content) > 500 else content)
            
            # 結果をJSONファイルに保存（ArticleResultをシリアライズ）
            output_result = result.copy()
            if "original_result" in output_result:
                output_result["original_result"] = serialize_article_result(output_result["original_result"])
            
            output_file = f"mcp_enhanced_article_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(output_result, f, ensure_ascii=False, indent=2)
            print(f"\n結果をファイルに保存しました: {output_file}")
            
        else:
            print(f"❌ 記事生成失敗: {result.get('error', 'Unknown error')}")
            return False
            
        return True
        
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" MCP拡張Claude記事生成テスト開始")
    print("=" * 50)
    
    # 非同期関数を実行
    success = asyncio.run(test_mcp_enhanced_claude())
    
    if success:
        print("\n🎉 MCP拡張Claude記事生成テスト成功")
    else:
        print("\n💥 MCP拡張Claude記事生成テスト失敗")
    
    sys.exit(0 if success else 1)