#!/usr/bin/env python3
"""
MCP統合モジュール - AIgeneプロジェクト

このモジュールは既存のArticleGenerationManagerにMCP機能を追加します。
既存コードを変更せずに、新機能として追加できるように設計されています。
"""

import asyncio
import logging
import os
import re
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)

class MCPEnhancedArticleManager:
    """MCP機能拡張版の記事生成マネージャー"""
    
    def __init__(self, base_manager):
        """
        既存のArticleGenerationManagerを拡張
        
        Args:
            base_manager: 既存のArticleGenerationManagerインスタンス
        """
        self.base_manager = base_manager
        self.mcp_enabled = os.getenv('ENABLE_MCP', 'false').lower() == 'true'
        
        if self.mcp_enabled:
            try:
                from src.mcp.aigene_mcp_server import MockMCPServer
                self.mcp_server = MockMCPServer()
                logger.info("🚀 MCP機能が有効化されました")
            except Exception as e:
                self.mcp_server = None
                self.mcp_enabled = False
                logger.warning(f"MCP初期化失敗: {e}")
        else:
            self.mcp_server = None
            logger.info("MCP機能は無効です")
        
        # MCP統合トレンド検索クエリ生成器の初期化
        self.trend_query_generator = None
        if self.mcp_enabled:
            try:
                from src.generators.mcp_trend_query_generator import MCPTrendQueryGenerator
                self.trend_query_generator = MCPTrendQueryGenerator()
                logger.info("🔥 MCP統合トレンド検索クエリ生成器が有効化されました")
            except Exception as e:
                logger.warning(f"トレンド検索クエリ生成器初期化失敗: {e}")
        
        # プレミアム情報収集システム統合
        self.premium_search_enabled = False
        self.premium_search_engine = None
        try:
            from src.generators.real_time_premium_search import PremiumSearchEngine
            self.premium_search_engine = PremiumSearchEngine()
            self.premium_search_enabled = True
            logger.info("🚀 プレミアム情報収集システム統合完了")
        except Exception as e:
            logger.warning(f"プレミアム情報収集システム初期化失敗: {e}")
        
        # GenSpark品質評価システム統合
        self.quality_evaluator = None
        try:
            from src.validators.genspark_quality_evaluator import GenSparkQualityEvaluator
            self.quality_evaluator = GenSparkQualityEvaluator()
            logger.info("📊 GenSpark品質評価システム統合完了")
        except Exception as e:
            logger.warning(f"品質評価システム初期化失敗: {e}")

    async def premium_enhanced_article_generation(self, custom_query: Optional[str] = None) -> Dict[str, Any]:
        """
        プレミアム情報収集 + GenSpark品質評価を統合した最高品質記事生成
        
        Args:
            custom_query: カスタム検索クエリ（オプション）
            
        Returns:
            最高品質の拡張記事生成結果
        """
        logger.info("🚀 プレミアム拡張記事生成開始...")
        
        try:
            # 1. プレミアムトレンドクエリ生成
            trend_query = None
            
            if custom_query:
                query = custom_query
                logger.info(f"📝 カスタムクエリ使用: {query}")
            elif self.trend_query_generator:
                logger.info("🔥 プレミアムトレンドクエリ生成中...")
                trend_query = await self.trend_query_generator.generate_premium_trending_query()
                query = trend_query.query
                logger.info(f"✨ プレミアムトレンドクエリ: {query}")
                logger.info(f"📊 トレンドスコア: {trend_query.trend_score:.2f} | 🔥 新鮮度: {trend_query.freshness}")
            else:
                # フォールバック: 既存のクエリ生成システム
                query, category = self.base_manager.generate_search_query()
                logger.info(f"📝 従来クエリ生成: {query}")
            
            # 2. プレミアム情報収集
            premium_info = None
            if self.premium_search_enabled and self.premium_search_engine:
                logger.info("🔍 プレミアム情報収集中...")
                
                # AIツール・プロダクト特化検索
                search_results = await self.premium_search_engine.search_ai_tools_and_products("all")
                
                if search_results:
                    # 高品質な結果を選択
                    high_quality_results = [r for r in search_results if r.quality_score >= 0.7]
                    if high_quality_results:
                        premium_info = {
                            "results": high_quality_results[:3],  # 上位3件
                            "total_found": len(search_results),
                            "high_quality_count": len(high_quality_results)
                        }
                        logger.info(f"✅ プレミアム情報収集完了: {len(high_quality_results)}件の高品質情報")
            
            # 3. 基本記事生成
            logger.info("📋 基本記事生成中...")
            article_result = self.base_manager.ai_generator.generate_article(query)
            
            if not article_result.success:
                logger.error("基本記事生成に失敗しました")
                return {"success": False, "error": "基本記事生成失敗"}
            
            enhanced_content = article_result.content
            metadata = {
                "original_length": len(enhanced_content),
                "generation_time": article_result.generation_time,
                "model_used": article_result.model_used,
                "enhancements": [],
                "premium_features": []
            }
            
            # 4. プレミアム情報の統合
            if premium_info and premium_info["results"]:
                logger.info("✨ プレミアム情報を記事に統合中...")
                
                premium_section = self._create_premium_info_section(premium_info["results"])
                enhanced_content += "\n\n" + premium_section
                
                metadata["enhancements"].append("premium_info_integrated")
                metadata["premium_features"].append(f"high_quality_sources_{premium_info['high_quality_count']}")
                metadata["premium_info"] = {
                    "sources_found": premium_info["total_found"],
                    "high_quality_sources": premium_info["high_quality_count"],
                    "integration_success": True
                }
            
            # 5. MCP拡張処理（既存システム）
            if self.mcp_enabled and self.mcp_server:
                enhanced_content, metadata = await self._apply_mcp_enhancements(
                    enhanced_content, query, metadata
                )
            
            # 6. GenSpark品質評価
            if self.quality_evaluator:
                logger.info("📊 GenSpark品質評価実行中...")
                
                quality_metrics = self.quality_evaluator.evaluate_content_quality(
                    content=enhanced_content,
                    source_url="",  # 生成コンテンツのため空
                    query=query
                )
                
                metadata["genspark_quality"] = {
                    "overall_score": quality_metrics.overall_score,
                    "quality_level": quality_metrics.quality_level.value,
                    "credibility": quality_metrics.credibility_score,
                    "relevance": quality_metrics.relevance_score,
                    "freshness": quality_metrics.freshness_score,
                    "depth": quality_metrics.depth_score,
                    "utility": quality_metrics.utility_score,
                    "strengths": quality_metrics.strengths[:3],
                    "recommendations": quality_metrics.recommendations[:3]
                }
                
                metadata["premium_features"].append(f"quality_score_{quality_metrics.overall_score:.2f}")
                logger.info(f"✅ 品質評価完了: {quality_metrics.overall_score:.3f} ({quality_metrics.quality_level.value})")
            
            # 7. 最終メタデータ更新
            metadata["enhanced_length"] = len(enhanced_content)
            metadata["enhancement_ratio"] = metadata["enhanced_length"] / metadata["original_length"]
            metadata["premium_enhanced"] = True
            
            # プレミアム特徴のサマリー
            if not custom_query and self.trend_query_generator and trend_query:
                metadata["trend_info"] = {
                    "trend_score": trend_query.trend_score,
                    "freshness": trend_query.freshness,
                    "trending_keywords": trend_query.keywords[:5],
                    "trending_entities": trend_query.entities[:3]
                }
            
            # 8. 結果返却
            result = {
                "success": True,
                "content": enhanced_content,
                "metadata": metadata,
                "original_result": article_result,
                "premium_enhanced": True
            }
            
            logger.info(f"✨ プレミアム拡張記事生成完了!")
            logger.info(f"📊 拡張率: {metadata['enhancement_ratio']:.1f}x")
            logger.info(f"🏆 適用拡張: {', '.join(metadata['enhancements'])}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ プレミアム拡張記事生成エラー: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _create_premium_info_section(self, premium_results: List) -> str:
        """プレミアム情報セクション作成"""
        
        if not premium_results:
            return ""
        
        section = "\n## 🚀 最新情報・プレミアム情報収集\n\n"
        section += "高品質なAI情報収集システムによる最新動向：\n\n"
        
        for i, result in enumerate(premium_results, 1):
            section += f"### {i}. {result.title}\n"
            
            # エンティティタイプと品質情報
            entity_jp = {
                "ai_tool": "AIツール",
                "ai_product": "AIプロダクト",
                "mcp": "MCP統合",
                "api": "APIサービス",
                "platform": "AIプラットフォーム"
            }.get(result.entity_type, "情報")
            
            section += f"**カテゴリ**: {entity_jp} | "
            section += f"**品質スコア**: {result.quality_score:.2f} | "
            section += f"**新鮮度**: {result.freshness_level}\n\n"
            
            # 主要機能
            if result.key_features:
                section += "**主要機能**:\n"
                for feature in result.key_features[:3]:
                    section += f"- {feature}\n"
                section += "\n"
            
            # 価格情報
            if result.pricing_info:
                section += f"**価格**: {result.pricing_info}\n\n"
            
            # API利用可能性
            api_status = "利用可能" if result.api_availability else "情報なし"
            section += f"**API**: {api_status}\n\n"
            
            # コンテンツプレビュー
            preview = result.content[:200].replace("\n", " ")
            section += f"{preview}...\n\n"
            
            # ソース情報
            section += f"*情報源: {result.source}*\n\n"
        
        section += "*上記情報はプレミアム情報収集システムにより自動収集されたものです。*\n"
        
        return section

    async def enhanced_article_generation_with_trend_query(self, custom_query: Optional[str] = None) -> Dict[str, Any]:
        """
        MCP統合トレンド検索クエリを使用した拡張記事生成
        
        Args:
            custom_query: カスタム検索クエリ（オプション）
            
        Returns:
            拡張された記事生成結果
        """
        logger.info("🚀 MCP統合トレンド検索クエリによる記事生成開始...")
        
        try:
            # 1. トレンド検索クエリ生成
            if custom_query:
                query = custom_query
                logger.info(f"📝 カスタムクエリ使用: {query}")
            elif self.trend_query_generator:
                logger.info("🔥 最新トレンド情報に基づく検索クエリ生成中...")
                trend_query = await self.trend_query_generator.generate_trending_query_basic()
                query = trend_query.query
                logger.info(f"✨ トレンド検索クエリ生成: {query}")
                logger.info(f"📊 トレンドスコア: {trend_query.trend_score:.2f} | 🔥 新鮮度: {trend_query.freshness}")
            else:
                # フォールバック: 既存のクエリ生成システム
                query, category = self.base_manager.generate_search_query()
                logger.info(f"📝 従来クエリ生成: {query}")
            
            # 2. 拡張記事生成実行
            result = await self.enhanced_article_generation(query)
            
            # 3. トレンド情報をメタデータに追加
            if self.trend_query_generator and not custom_query:
                result["metadata"]["trend_info"] = {
                    "trend_score": trend_query.trend_score,
                    "freshness": trend_query.freshness,
                    "trending_keywords": trend_query.keywords,
                    "trending_entities": trend_query.entities
                }
            
            return result
            
        except Exception as e:
            logger.error(f"MCP統合トレンド記事生成エラー: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    async def enhanced_article_generation(self, query: str) -> Dict[str, Any]:
        """
        MCP機能を使用した拡張記事生成
        
        Args:
            query: 検索クエリ
            
        Returns:
            拡張された記事生成結果
        """
        logger.info(f"🚀 MCP拡張記事生成開始: {query}")
        
        # 1. 従来の記事生成
        logger.info("📝 基本記事生成中...")
        article_result = self.base_manager.ai_generator.generate_article(query)
        
        if not article_result.success:
            logger.error("基本記事生成に失敗しました")
            return {"success": False, "error": "基本記事生成失敗"}
        
        enhanced_content = article_result.content
        metadata = {
            "original_length": len(enhanced_content),
            "generation_time": article_result.generation_time,
            "model_used": article_result.model_used,
            "enhancements": []
        }
        
        # MCP機能による拡張
        if self.mcp_enabled and self.mcp_server:
            enhanced_content, metadata = await self._apply_mcp_enhancements(
                enhanced_content, query, metadata
            )
        
        # 最終結果
        return {
            "success": True,
            "content": enhanced_content,
            "metadata": metadata,
            "original_result": article_result
        }

    async def _apply_mcp_enhancements(self, content: str, query: str, metadata: Dict) -> tuple:
        """MCP機能による記事拡張"""
        
        enhancements = []
        
        try:
            # 1. リアルタイム情報の追加
            if os.getenv('MCP_ENABLE_REALTIME_INFO', 'true').lower() == 'true' and self.mcp_server:
                logger.info("📰 最新情報を収集中...")
                news_result = await self.mcp_server.call_tool(
                    "real_time_ai_news",
                    {"query": query, "days_back": 7}
                )
                
                if news_result["success"] and news_result["data"]:
                    latest_info_section = self._create_latest_info_section(news_result["data"])
                    content += "\n\n" + latest_info_section
                    enhancements.append("latest_info_added")
                    logger.info(f"✅ 最新情報追加: {len(news_result['data'])}件")
            
            # 2. SEO最適化
            if os.getenv('MCP_ENABLE_SEO', 'true').lower() == 'true' and self.mcp_server:
                logger.info("🔍 SEO最適化分析中...")
                seo_result = await self.mcp_server.call_tool(
                    "seo_optimize_content",
                    {
                        "content": content,
                        "target_keywords": [query, "AI", "技術"]
                    }
                )
                
                if seo_result["success"]:
                    seo_data = seo_result["data"]
                    metadata["seo_analysis"] = seo_data
                    
                    # SEOスコアが低い場合は改善提案を追加
                    if seo_data["score"] < 0.7:
                        content = self._apply_seo_improvements(content, seo_data)
                        enhancements.append("seo_optimized")
                    
                    logger.info(f"✅ SEO分析完了: スコア {seo_data['score']:.2f}")
            
            # 3. 事実確認
            if os.getenv('MCP_ENABLE_FACT_CHECK', 'true').lower() == 'true' and self.mcp_server:
                logger.info("✅ 事実確認中...")
                fact_result = await self.mcp_server.call_tool(
                    "fact_check_article",
                    {"content": content}
                )
                
                if fact_result["success"]:
                    metadata["fact_check"] = fact_result["data"]
                    enhancements.append("fact_checked")
                    logger.info(f"✅ 事実確認完了: 信頼性 {fact_result['data']['credibility_score']:.2f}")
            
            # 4. 画像検索（既存システムと統合）- 適材適所配置対応
            if self.base_manager.image_search_enabled:
                logger.info("🖼️ 関連画像を適材適所配置中...")
                try:
                    # 新しい適材適所配置機能を使用
                    content = self.base_manager.image_search_system.integrate_images_into_article(
                        content, query, max_images=2
                    )
                    enhancements.append("intelligent_image_placement")
                    logger.info("✅ 関連画像の適材適所配置完了")
                except Exception as e:
                    logger.warning(f"画像適材適所配置でエラー、従来方式にフォールバック: {e}")
                    # フォールバック: 従来の画像追加方式
                    image_section = self.base_manager.image_search_system.generate_image_section_for_article(
                        content, query
                    )
                    if image_section:
                        content += "\n\n" + image_section
                        enhancements.append("images_added")
                        logger.info("✅ 関連画像追加完了（従来方式）")
            
        except Exception as e:
            logger.error(f"MCP拡張処理中にエラー: {e}")
            enhancements.append("partial_enhancement")
        
        metadata["enhancements"] = enhancements
        metadata["enhanced_length"] = len(content)
        metadata["enhancement_ratio"] = metadata["enhanced_length"] / metadata["original_length"]
        
        return content, metadata

    def _create_latest_info_section(self, news_data: List[Dict]) -> str:
        """最新情報セクション作成"""
        
        if not news_data:
            return ""
        
        section = "\n## 📰 最新動向・関連ニュース\n\n"
        section += "AI分野の最新動向をお伝えします：\n\n"
        
        for item in news_data[:5]:  # 上位5件
            section += f"### {item['title']}\n"
            section += f"**出典**: [{item['source']}]({item['url']})\n\n"
            section += f"{item['summary']}\n\n"
        
        section += "*上記情報は自動収集されたものです。最新情報については各ソースをご確認ください。*\n"
        
        return section

    def _apply_seo_improvements(self, content: str, seo_data: Dict) -> str:
        """SEO改善の適用"""
        
        improved_content = content
        
        try:
            # メタディスクリプションを記事の冒頭に追加（コメント形式）
            if seo_data.get("meta_description"):
                meta_comment = f"<!-- メタディスクリプション: {seo_data['meta_description']} -->\n\n"
                improved_content = meta_comment + improved_content
            
            # キーワード密度が低い場合の改善提案をコメントで追加
            if seo_data.get("suggestions"):
                seo_comments = "\n\n<!-- SEO改善提案:\n"
                for suggestion in seo_data["suggestions"][:3]:
                    seo_comments += f"- {suggestion}\n"
                seo_comments += "-->\n"
                improved_content += seo_comments
            
        except Exception as e:
            logger.error(f"SEO改善適用エラー: {e}")
        
        return improved_content

    async def _execute_wordpress_posting(self, result: Dict, query: str) -> Optional[Dict]:
        """
        WordPress投稿を実行
        
        Args:
            result: 記事生成結果
            query: 検索クエリ
            
        Returns:
            投稿情報 or None
        """
        if not self.base_manager.wordpress_enabled or not self.base_manager.wordpress_publisher:
            logger.warning("⚠️ WordPress機能が無効のため、投稿をスキップします")
            return None
        
        try:
            logger.info("📤 WordPress投稿準備中...")
            
            # メタデータ生成
            from src.generators.ai_metadata_generator import AIMetadataGenerator
            metadata_generator = AIMetadataGenerator()
            
            wp_metadata = metadata_generator.generate_metadata(result["content"], query)
            
            if not wp_metadata:
                logger.error("❌ WordPressメタデータの生成に失敗しました")
                return None
            
            # SEO情報をWordPressメタデータに統合
            if "seo_analysis" in result["metadata"]:
                seo_data = result["metadata"]["seo_analysis"]
                if hasattr(wp_metadata, 'meta_description') and seo_data.get("meta_description"):
                    wp_metadata.meta_description = seo_data["meta_description"]
                logger.info(f"🎯 SEO情報をメタデータに統合: スコア {seo_data.get('score', 'N/A')}")
            
            # 投稿ステータスの決定（環境変数で設定可能）
            import os
            post_status = os.getenv('WORDPRESS_POST_STATUS', 'draft')  # デフォルトは下書き
            logger.info(f"📝 投稿ステータス: {post_status}")
            
            # WordPress投稿実行
            logger.info(f"🚀 WordPressへ投稿中: 「{wp_metadata.title}」")
            post_info = self.base_manager.wordpress_publisher.publish_with_metadata(
                result["content"], 
                wp_metadata, 
                status=post_status
            )
            
            if post_info:
                logger.info(f"✅ WordPress投稿成功!")
                logger.info(f"  - 投稿 ID: {post_info.get('id', 'N/A')}")
                logger.info(f"  - 投稿 URL: {post_info.get('link', 'N/A')}")
                logger.info(f"  - ステータス: {post_status}")
                
                # 追加情報を含めた投稿情報を返す
                enhanced_post_info = {
                    **post_info,
                    'post_status': post_status,
                    'seo_integrated': 'seo_analysis' in result["metadata"],
                    'mcp_enhanced': self.mcp_enabled
                }
                
                return enhanced_post_info
            else:
                logger.error("❌ WordPress投稿に失敗しました")
                return None
                
        except Exception as e:
            logger.error(f"❌ WordPress投稿中にエラーが発生: {e}", exc_info=True)
            return None

    async def run_premium_enhanced_generation(self, query: Optional[str] = None) -> Dict[str, Any]:
        """
        プレミアムMCP拡張版記事生成の実行
        最高品質の情報収集、品質評価、記事生成を実現
        
        Args:
            query: 検索クエリ（Noneの場合はプレミアム自動生成）
            
        Returns:
            プレミアム品質の生成結果
        """
        try:
            # プレミアム拡張記事生成
            result = await self.premium_enhanced_article_generation(query)
            
            if not result["success"]:
                logger.error("プレミアム拡張記事生成に失敗しました")
                return result
            
            # 品質検証（既存システム）
            if self.base_manager.quality_validator:
                logger.info("📊 記事品質検証中...")
                validation_result = self.base_manager.quality_validator.validate(result["content"])
                result["metadata"]["quality_validation"] = {
                    "is_valid": validation_result.is_valid,
                    "quality_score": validation_result.quality_score,
                    "issues": validation_result.issues
                }
            
            # WordPress投稿（既存システム）
            wordpress_post_result = await self._execute_wordpress_posting(result, query or "プレミアム生成")
            if wordpress_post_result:
                result["metadata"]["wordpress_post"] = wordpress_post_result
                logger.info(f"✅ WordPress投稿成功: {wordpress_post_result.get('link', 'N/A')}")
            
            # プレミアム記事保存
            self._save_premium_enhanced_article(result, query or "プレミアム自動生成")
            
            return result
            
        except Exception as e:
            logger.error(f"プレミアム拡張記事生成中にエラー: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _save_premium_enhanced_article(self, result: Dict, query: str) -> None:
        """プレミアム拡張記事をファイルに保存"""
        try:
            # 保存ディレクトリの作成
            current_date = datetime.now().strftime("%Y%m%d")
            articles_dir = f"articles/{current_date}"
            os.makedirs(articles_dir, exist_ok=True)
            
            # WordPressメタデータからタイトルを取得（存在する場合）
            if "wordpress_post" in result["metadata"] and result["metadata"]["wordpress_post"]:
                # AIメタデータからタイトルを再生成してファイル名に使用
                try:
                    from src.generators.ai_metadata_generator import AIMetadataGenerator
                    metadata_generator = AIMetadataGenerator()
                    wp_metadata = metadata_generator.generate_metadata(result["content"], query)
                    article_title = wp_metadata.title
                    logger.info(f"📋 記事タイトルをファイル名に使用: {article_title}")
                except Exception as e:
                    logger.warning(f"メタデータ再生成失敗、クエリを使用: {e}")
                    article_title = query
            else:
                article_title = query
            
            # ファイル名生成（タイトルベース）
            safe_title = article_title.replace(" ", "_").replace("　", "_")
            safe_title = re.sub(r'[<>:"/\\|?*]', '_', safe_title)  # Windows非対応文字を置換
            safe_title = safe_title[:80]  # 長すぎるファイル名を制限
            
            # プレミアム機能識別子
            premium_suffix = "_premium_enhanced" if self.premium_search_enabled else "_mcp_enhanced"
            filename = f"{articles_dir}/{safe_title}{premium_suffix}.md"
            
            # 記事ヘッダー作成
            metadata = result["metadata"]
            header = f"""---
作成日: {datetime.now().strftime('%Y年%m月%d日')}
生成モデル: {metadata.get('model_used', 'unknown')}
文字数: {metadata.get('enhanced_length', 0)}
生成時間: {metadata.get('generation_time', 0):.2f}秒
MCP拡張: {'有効' if self.mcp_enabled else '無効'}
プレミアム機能: {'有効' if self.premium_search_enabled else '無効'}
適用拡張: {', '.join(metadata.get('enhancements', []))}
拡張率: {metadata.get('enhancement_ratio', 1.0):.1f}x
SEOスコア: {metadata.get('seo_analysis', {}).get('score', 'N/A')}
品質スコア: {metadata.get('quality_validation', {}).get('quality_score', 'N/A')}
GenSpark品質: {metadata.get('genspark_quality', {}).get('overall_score', 'N/A')}
品質レベル: {metadata.get('genspark_quality', {}).get('quality_level', 'N/A')}
---

"""
            
            # プレミアム情報サマリー追加
            if metadata.get('premium_info'):
                premium_info = metadata['premium_info']
                header += f"""
## 🚀 プレミアム情報収集サマリー
- 情報源発見: {premium_info['sources_found']}件
- 高品質情報: {premium_info['high_quality_sources']}件
- 統合成功: {'✅' if premium_info['integration_success'] else '❌'}

"""
            
            # GenSpark品質情報追加
            if metadata.get('genspark_quality'):
                quality = metadata['genspark_quality']
                header += f"""
## 📊 GenSpark品質評価結果
- 総合スコア: {quality['overall_score']:.3f}
- 品質レベル: {quality['quality_level']}
- 信頼性: {quality['credibility']:.3f}
- 関連性: {quality['relevance']:.3f}
- 新鮮度: {quality['freshness']:.3f}
- 詳細度: {quality['depth']:.3f}
- 実用性: {quality['utility']:.3f}

**強み**: {', '.join(quality['strengths'][:3])}

"""
            
            # ファイル保存
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(header + result["content"])
            
            logger.info(f"📄 プレミアム拡張記事保存完了: {filename}")
            
        except Exception as e:
            logger.error(f"記事保存エラー: {e}")

    async def run_enhanced_generation(self, query: Optional[str] = None) -> Dict[str, Any]:
        """
        MCP拡張版記事生成の実行
        
        Args:
            query: 検索クエリ（Noneの場合は自動生成）
            
        Returns:
            生成結果
        """
        try:
            # クエリが指定されていない場合は自動生成
            if not query:
                query, ai_category = self.base_manager.generate_search_query()
            
            # queryがNoneでないことを保証
            assert query is not None, "Query cannot be None"
            
            # MCP拡張記事生成
            result = await self.enhanced_article_generation(query)
            
            if not result["success"]:
                logger.error("拡張記事生成に失敗しました")
                return result
            
            # 品質検証（既存システム）
            if self.base_manager.quality_validator:
                logger.info("📊 記事品質検証中...")
                validation_result = self.base_manager.quality_validator.validate(result["content"])
                result["metadata"]["quality_validation"] = {
                    "is_valid": validation_result.is_valid,
                    "quality_score": validation_result.quality_score,
                    "issues": validation_result.issues
                }
            
            # WordPress投稿（既存システム）
            wordpress_post_result = await self._execute_wordpress_posting(result, query)
            if wordpress_post_result:
                result["metadata"]["wordpress_post"] = wordpress_post_result
            
            # 記事保存
            self._save_enhanced_article(result, query)
            
            return result
            
        except Exception as e:
            logger.error(f"拡張記事生成中にエラー: {e}", exc_info=True)
            return {"success": False, "error": str(e)}

    def _save_enhanced_article(self, result: Dict, query: str) -> None:
        """拡張記事をファイルに保存"""
        try:
            # 保存ディレクトリの作成
            current_date = datetime.now().strftime("%Y%m%d")
            articles_dir = f"articles/{current_date}"
            os.makedirs(articles_dir, exist_ok=True)
            
            # WordPressメタデータからタイトルを取得（存在する場合）
            if "wordpress_post" in result["metadata"] and result["metadata"]["wordpress_post"]:
                # AIメタデータからタイトルを再生成してファイル名に使用
                try:
                    from src.generators.ai_metadata_generator import AIMetadataGenerator
                    metadata_generator = AIMetadataGenerator()
                    wp_metadata = metadata_generator.generate_metadata(result["content"], query)
                    article_title = wp_metadata.title
                    logger.info(f"📝 記事タイトルをファイル名に使用: {article_title}")
                except Exception as e:
                    logger.warning(f"メタデータ再生成失敗、クエリを使用: {e}")
                    article_title = query
            else:
                article_title = query
            
            # ファイル名生成（タイトルベース）
            safe_title = article_title.replace(" ", "_").replace("　", "_")
            safe_title = re.sub(r'[<>:"/\\|?*]', '_', safe_title)  # Windows非対応文字を置換
            safe_title = safe_title[:80]  # 長すぎるファイル名を制限
            enhancements_suffix = "_mcp_enhanced" if self.mcp_enabled else ""
            filename = f"{articles_dir}/{safe_title}{enhancements_suffix}.md"
            
            # 記事ヘッダー作成
            metadata = result["metadata"]
            header = f"""---
作成日: {datetime.now().strftime('%Y年%m月%d日')}
生成モデル: {metadata.get('model_used', 'unknown')}
文字数: {metadata.get('enhanced_length', 0)}
生成時間: {metadata.get('generation_time', 0):.2f}秒
MCP拡張: {'有効' if self.mcp_enabled else '無効'}
適用拡張: {', '.join(metadata.get('enhancements', []))}
SEOスコア: {metadata.get('seo_analysis', {}).get('score', 'N/A')}
品質スコア: {metadata.get('quality_validation', {}).get('quality_score', 'N/A')}
---

"""
            
            # ファイル保存
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(header + result["content"])
            
            logger.info(f"📄 拡張記事保存完了: {filename}")
            
        except Exception as e:
            logger.error(f"記事保存エラー: {e}")

# 使用例とテスト関数
async def test_mcp_integration():
    """MCP統合テスト"""
    print("🧪 MCP統合テスト開始")
    
    # 既存システムをモック（実際には既存のArticleGenerationManagerを使用）
    class MockBaseManager:
        def __init__(self):
            # 最小限の既存システムモック
            class MockGenerator:
                def generate_article(self, query):
                    class MockResult:
                        success = True
                        content = f"# {query}について\n\nこれはテスト記事です。\n\n## 概要\nAI技術の最新動向について解説します。"
                        generation_time = 5.0
                        model_used = "mock-model"
                    return MockResult()
            
            self.ai_generator = MockGenerator()
            self.quality_validator = None
            self.wordpress_enabled = False
            self.image_search_enabled = False
    
    # テスト実行
    base_manager = MockBaseManager()
    enhanced_manager = MCPEnhancedArticleManager(base_manager)
    
    result = await enhanced_manager.enhanced_article_generation("Claude AI ベンチマーク")
    
    if result["success"]:
        print("✅ MCP拡張記事生成成功")
        print(f"  - 元の長さ: {result['metadata']['original_length']}")
        print(f"  - 拡張後の長さ: {result['metadata']['enhanced_length']}")
        print(f"  - 拡張率: {result['metadata']['enhancement_ratio']:.2f}")
        print(f"  - 適用された拡張: {', '.join(result['metadata']['enhancements'])}")
    else:
        print(f"❌ MCP拡張記事生成失敗: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    asyncio.run(test_mcp_integration())