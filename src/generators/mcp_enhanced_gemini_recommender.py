#!/usr/bin/env python3
"""
MCP拡張Gemini商品推薦システム

Gemini商品推薦システムにMCP機能を統合した拡張版
"""

import os
import logging
import time
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generators.gemini_product_recommender import GeminiProductRecommender

load_dotenv()
logger = logging.getLogger(__name__)

class MCPEnhancedGeminiRecommender:
    """MCP機能拡張版Gemini商品推薦クラス"""
    
    def __init__(self):
        """初期化"""
        # Gemini商品推薦システムの初期化
        self.gemini_recommender = GeminiProductRecommender()
        
        # MCP統合モジュールの初期化（簡略版）
        self.mcp_enabled = os.getenv('ENABLE_MCP', 'false').lower() == 'true'
        self.mcp_server = None
        
        if self.mcp_enabled:
            try:
                # MCPサーバーの簡易実装
                from src.mcp.aigene_mcp_server import AIgeneMCPServer
                self.mcp_server = AIgeneMCPServer()
                logger.info("🚀 MCP機能がGemini商品推薦システムに統合されました")
            except ImportError as e:
                logger.warning(f"MCPサーバーのインポート失敗: {e}")
                # エラーが発生してもMCPを有効にする（限定的な機能のみ）
                try:
                    from src.mcp.aigene_mcp_server import AIgeneMCPServer
                    self.mcp_server = AIgeneMCPServer.__new__(AIgeneMCPServer)
                    self.mcp_server.server_name = "AIgene MCP Server"
                    self.mcp_server.server_version = "1.0.0"
                    logger.info("⚠️ MCPサーバーの限定的な機能を有効化しました")
                except Exception as e2:
                    logger.warning(f"MCPサーバーの限定機能初期化失敗: {e2}")
                    self.mcp_server = None
                    self.mcp_enabled = False
            except Exception as e:
                logger.warning(f"MCP統合初期化失敗: {e}")
                self.mcp_server = None
                self.mcp_enabled = False
        else:
            logger.info("MCP機能は無効です")
    
    def recommend_products(self, query: str, category: str = "general") -> Dict[str, Any]:
        """
        通常のGemini商品推薦
        
        Args:
            query: 検索クエリ
            category: 商品カテゴリ
            
        Returns:
            商品推薦結果
        """
        return self.gemini_recommender.recommend_products(query, category)
    
    async def recommend_enhanced_products(self, query: str, category: str = "general") -> Dict[str, Any]:
        """
        MCP機能を使用した拡張商品推薦
        
        Args:
            query: 検索クエリ
            category: 商品カテゴリ
            
        Returns:
            拡張された商品推薦結果
        """
        logger.info(f"🚀 MCP拡張商品推薦開始: {query} (カテゴリ: {category})")
        
        try:
            # 通常の商品推薦
            logger.info("📝 Gemini商品推薦中...")
            start_time = time.time()
            recommendation_result = self.gemini_recommender.recommend_products(query, category)
            generation_time = time.time() - start_time
            
            if not recommendation_result["success"]:
                logger.error("Gemini商品推薦に失敗しました")
                return {
                    "success": False,
                    "error": "Gemini商品推薦失敗",
                    "content": "",
                    "query": query,
                    "category": category,
                    "metadata": {}
                }
            
            enhanced_content = recommendation_result["content"]
            metadata = {
                "original_length": len(enhanced_content),
                "generation_time": generation_time,
                "model_used": recommendation_result.get("model_used", "unknown"),  # 使用されたモデルを記録
                "enhancements": [],
                "mcp_enhanced": False
            }
            
            # MCP統合が有効な場合
            if self.mcp_enabled and self.mcp_server:
                logger.info("🔧 MCP機能を使用して推薦を拡張中...")
                
                # リアルタイム情報の追加
                try:
                    logger.info("📰 最新情報を収集中...")
                    news_items = await self._fetch_real_time_news(query)
                    
                    if news_items:
                        latest_info_section = self._create_latest_info_section(news_items)
                        enhanced_content += "\n\n" + latest_info_section
                        metadata["enhancements"].append("latest_info_added")
                        metadata["mcp_enhanced"] = True
                        logger.info(f"✅ 最新情報追加: {len(news_items)}件")
                except Exception as e:
                    logger.warning(f"最新情報追加失敗: {e}")
            
            # 最終結果
            result = {
                "success": True,
                "content": enhanced_content,
                "query": query,
                "category": category,
                "metadata": metadata,
                "original_result": recommendation_result
            }
            
            logger.info("✅ MCP拡張商品推薦成功")
            return result
            
        except Exception as e:
            logger.error(f"❌ 拡張商品推薦エラー: {e}")
            return {
                "success": False,
                "error": str(e),
                "content": "",
                "query": query,
                "category": category,
                "metadata": {}
            }
    
    async def _fetch_real_time_news(self, query: str):
        """リアルタイムニュースの取得"""
        if self.mcp_server:
            try:
                # AIgeneMCPServerのreal_time_ai_newsメソッドを呼び出し
                news_items = await self.mcp_server.real_time_ai_news(query, days_back=7)
                return news_items
            except Exception as e:
                logger.error(f"リアルタイムニュース取得エラー: {e}")
                return []
        return []
    
    def _create_latest_info_section(self, news_items) -> str:
        """最新情報セクションの作成"""
        if not news_items:
            return ""
        
        section = "\n## 🚨 最新情報\n\n"
        section += "最新のAI関連情報：\n\n"
        
        for i, item in enumerate(news_items[:5], 1):  # 最大5件
            # itemが辞書の場合とデータクラスの場合の両方に対応
            title = getattr(item, 'title', '') if hasattr(item, 'title') else item.get('title', 'N/A')
            source = getattr(item, 'source', '') if hasattr(item, 'source') else item.get('source', 'N/A')
            relevance_score = getattr(item, 'relevance_score', 0) if hasattr(item, 'relevance_score') else item.get('relevance_score', 0)
            
            section += f"### {i}. {title}\n"
            section += f"**ソース**: {source} | "
            section += f"**関連性スコア**: {relevance_score:.2f}\n\n"
            
            # 要約の追加
            summary = getattr(item, 'summary', '') if hasattr(item, 'summary') else item.get('summary', '')
            content = getattr(item, 'content', '') if hasattr(item, 'content') else item.get('content', '')
            description = summary or content or ''
            
            if description:
                # 200文字に制限
                preview = description[:200] + "..." if len(description) > 200 else description
                section += f"{preview}\n\n"
            
            # URLの追加
            url = getattr(item, 'url', '') if hasattr(item, 'url') else item.get('url', '')
            if url:
                section += f"詳細: [{url}]({url})\n\n"
        
        return section
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        使用しているモデルの情報を取得
        
        Returns:
            Dict[str, Any]: モデル情報
        """
        return {
            "model": self.gemini_recommender.current_model_name,  # 現在使用中のモデル名を使用
            "mcp_enabled": self.mcp_enabled
        }

# テスト用のコード
if __name__ == "__main__":
    import asyncio
    
    # ロギング設定
    logging.basicConfig(level=logging.INFO)
    
    async def test_enhanced_recommendation():
        """拡張商品推薦のテスト"""
        print("MCP拡張Gemini商品推薦テスト")
        print("=" * 40)
        
        # 推薦システムの初期化
        recommender = MCPEnhancedGeminiRecommender()
        
        # モデル情報の表示
        model_info = recommender.get_model_info()
        print(f"使用モデル: {model_info['model']}")
        print(f"MCP有効: {model_info['mcp_enabled']}")
        
        # テストクエリ
        test_query = "AI機能付きのスマートデバイス"
        test_category = "electronics"
        print(f"\nテストクエリ: {test_query}")
        print(f"カテゴリ: {test_category}")
        
        # 拡張商品推薦
        print("\n🚀 拡張商品推薦を開始...")
        result = await recommender.recommend_enhanced_products(test_query, test_category)
        
        if result["success"]:
            print("✅ 商品推薦成功")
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
        else:
            print(f"❌ 商品推薦失敗: {result.get('error', 'Unknown error')}")
    
    # テスト実行
    asyncio.run(test_enhanced_recommendation())