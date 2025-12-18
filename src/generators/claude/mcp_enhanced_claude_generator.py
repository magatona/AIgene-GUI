#!/usr/bin/env python3
"""
MCP拡張Claude記事生成器

Claude 4 Sonnet記事生成器にMCP機能を統合した拡張版
"""

import os
import logging
import time
import asyncio
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator, ArticleResult

load_dotenv()
logger = logging.getLogger(__name__)

class MCPEnhancedClaudeGenerator:
    """MCP機能拡張版Claude記事生成クラス"""
    
    def __init__(self):
        """初期化"""
        # Claude 4 Sonnet記事生成器の初期化
        self.claude_generator = Claude4ArticleGenerator()
        
        # MCP統合モジュールの初期化（簡略版）
        self.mcp_enabled = os.getenv('ENABLE_MCP', 'false').lower() == 'true'
        self.mcp_server = None
        
        if self.mcp_enabled:
            try:
                # MCPサーバーの簡易実装
                # 直接MCPサーバーをインポートして初期化
                from src.mcp.aigene_mcp_server import AIgeneMCPServer
                self.mcp_server = AIgeneMCPServer()
                logger.info("🚀 MCP機能がClaude記事生成器に統合されました")
            except ImportError as e:
                logger.warning(f"MCPサーバーのインポート失敗: {e}")
                # エラーが発生してもMCPを有効にする（限定的な機能のみ）
                try:
                    from src.mcp.aigene_mcp_server import AIgeneMCPServer
                    self.mcp_server = AIgeneMCPServer.__new__(AIgeneMCPServer)  # 空のインスタンスを作成
                    # 必要な属性を手動で設定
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
    
    def generate_article(self, topic: str) -> ArticleResult:
        """
        通常のClaude記事生成
        
        Args:
            topic: 記事のトピック
            
        Returns:
            ArticleResult: 記事生成結果
        """
        return self.claude_generator.generate_article(topic)
    
    async def generate_enhanced_article(self, topic: str) -> Dict[str, Any]:
        """
        MCP機能を使用した拡張記事生成
        
        Args:
            topic: 記事のトピック
            
        Returns:
            Dict[str, Any]: 拡張された記事生成結果
        """
        logger.info(f"🚀 MCP拡張記事生成開始: {topic}")
        
        try:
            # 通常の記事生成
            logger.info("📝 Claude記事生成中...")
            start_time = time.time()
            article_result = self.claude_generator.generate_article(topic)
            generation_time = time.time() - start_time
            
            if not article_result.success:
                logger.error("Claude記事生成に失敗しました")
                return {
                    "success": False,
                    "error": "Claude記事生成失敗",
                    "content": "",
                    "title": "",
                    "quality_score": 0.0,
                    "metadata": {}
                }
            
            enhanced_content = article_result.content
            metadata = {
                "original_length": len(enhanced_content),
                "generation_time": generation_time,
                "model_used": self.claude_generator.model,
                "enhancements": [],
                "mcp_enhanced": False
            }
            
            # MCP統合が有効な場合
            if self.mcp_enabled and self.mcp_server:
                logger.info("🔧 MCP機能を使用して記事を拡張中...")
                
                # リアルタイム情報の追加
                try:
                    logger.info("📰 最新情報を収集中...")
                    # 非同期関数を同期的に実行
                    news_items = await self._fetch_real_time_news(topic)
                    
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
                "title": article_result.title,
                "quality_score": article_result.quality_score,
                "error": article_result.error,
                "metadata": metadata,
                "original_result": article_result
            }
            
            logger.info("✅ MCP拡張記事生成成功")
            return result
            
        except Exception as e:
            logger.error(f"❌ 拡張記事生成エラー: {e}")
            return {
                "success": False,
                "error": str(e),
                "content": "",
                "title": "",
                "quality_score": 0.0,
                "metadata": {}
            }
    
    async def _fetch_real_time_news(self, topic: str):
        """リアルタイムニュースの取得"""
        if self.mcp_server:
            try:
                # AIgeneMCPServerのreal_time_ai_newsメソッドを呼び出し
                news_items = await self.mcp_server.real_time_ai_news(topic, days_back=7)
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
            "model": self.claude_generator.model,
            "api_url": self.claude_generator.api_url,
            "mcp_enabled": self.mcp_enabled
        }

# テスト用のコード
if __name__ == "__main__":
    import asyncio
    
    # ロギング設定
    logging.basicConfig(level=logging.INFO)
    
    async def test_enhanced_generation():
        """拡張記事生成のテスト"""
        print("MCP拡張Claude記事生成テスト")
        print("=" * 40)
        
        # ジェネレータの初期化
        generator = MCPEnhancedClaudeGenerator()
        
        # モデル情報の表示
        model_info = generator.get_model_info()
        print(f"使用モデル: {model_info['model']}")
        print(f"MCP有効: {model_info['mcp_enabled']}")
        
        # テストトピック
        test_topic = "AIの最新トレンド"
        print(f"\nテストトピック: {test_topic}")
        
        # 拡張記事生成
        print("\n🚀 拡張記事生成を開始...")
        result = await generator.generate_enhanced_article(test_topic)
        
        if result["success"]:
            print("✅ 記事生成成功")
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
        else:
            print(f"❌ 記事生成失敗: {result.get('error', 'Unknown error')}")
    
    # テスト実行
    asyncio.run(test_enhanced_generation())