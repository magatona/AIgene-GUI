#!/usr/bin/env python3
"""
最も確実なWordPress投稿フロー

区切り文字形式 + WordPress投稿の組み合わせで、最も安定した記事生成・投稿を実現します。
"""

import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class ReliableWordPressFlow:
    """最も確実なWordPress投稿フロー"""
    
    def __init__(self, use_delimiter_format: bool = True, blog_type: str = "ai"):
        """初期化
        
        Args:
            use_delimiter_format: 区切り文字形式を使用するか（推奨: True）
            blog_type: ブログタイプ
        """
        self.use_delimiter_format = use_delimiter_format
        self.blog_type = blog_type
        
        # 必要な環境変数をチェック
        self._check_environment()
        
        logger.info(f"ReliableWordPressFlow初期化完了 (形式: {'区切り文字' if use_delimiter_format else 'JSON'}, ブログ: {blog_type})")
    
    def _check_environment(self) -> None:
        """環境変数をチェック"""
        required_vars = [
            'GEMINI_API_KEY',
            'WORDPRESS_URL',
            'WORDPRESS_USERNAME', 
            'WORDPRESS_APP_PASSWORD'
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            raise ValueError(f"必要な環境変数が不足しています: {missing_vars}")
    
    def generate_and_publish(self, topic: str, 
                           post_status: str = "draft",
                           auto_publish: bool = False,
                           enable_inline_links: bool = True) -> Dict[str, Any]:
        """記事を生成してWordPressに投稿
        
        Args:
            topic: 記事のトピック
            post_status: 投稿ステータス ("draft", "publish", "private", "pending")
            auto_publish: 下書きの場合、自動で公開するか
            enable_inline_links: インライン商品リンクを有効にするか
            
        Returns:
            Dict[str, Any]: 実行結果
        """
        result = {
            'success': False,
            'article': None,
            'wordpress_post': None,
            'error': None,
            'steps': []
        }
        
        try:
            # 1. 記事生成
            logger.info(f"📝 記事生成開始: {topic}")
            result['steps'].append("記事生成開始")
            
            if self.use_delimiter_format:
                from src.generators.gemini.gemini_article_generator_delimiter import GeminiArticleGeneratorDelimiter
                generator = GeminiArticleGeneratorDelimiter(blog_type=self.blog_type, use_delimiter_format=True)
            else:
                from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
                generator = GeminiArticleGenerator(blog_type=self.blog_type)
            
            article_result = generator.generate_article_with_inline_links(topic, enable_inline_links)
            
            if not article_result.success:
                result['error'] = f"記事生成失敗: {article_result.error}"
                return result
            
            result['article'] = {
                'title': article_result.title,
                'content': article_result.content,
                'slug': article_result.slug,
                'meta_description': article_result.meta_description,
                'model_used': article_result.model_used,
                'inline_link_count': getattr(article_result, 'inline_link_count', 0)
            }
            result['steps'].append("記事生成完了")
            logger.info(f"✅ 記事生成完了: {article_result.title}")
            
            # 2. WordPress投稿
            logger.info(f"📤 WordPress投稿開始 (ステータス: {post_status})")
            result['steps'].append(f"WordPress投稿開始 ({post_status})")
            
            from src.publishers.wordpress_publisher import WordPressPublisher
            publisher = WordPressPublisher(blog_type=self.blog_type)
            
            # 初回は必ず下書きとして投稿（安全のため）
            initial_status = 'draft' if post_status == 'publish' and auto_publish else post_status
            
            wordpress_result = publisher.create_post(
                title=article_result.title,
                content=article_result.content,
                status=initial_status,
                use_ai_metadata=True
            )
            
            if not wordpress_result:
                result['error'] = "WordPress投稿失敗"
                return result
            
            result['wordpress_post'] = {
                'id': wordpress_result['id'],
                'link': wordpress_result.get('link', ''),
                'status': initial_status
            }
            result['steps'].append(f"WordPress投稿完了 (ID: {wordpress_result['id']})")
            logger.info(f"✅ WordPress投稿完了: ID={wordpress_result['id']}")
            
            # 3. 自動公開処理
            if post_status == 'publish' and auto_publish and initial_status == 'draft':
                logger.info("🔄 自動公開処理開始")
                result['steps'].append("自動公開処理開始")
                
                publish_result = self._publish_post(publisher, wordpress_result['id'])
                if publish_result:
                    result['wordpress_post']['status'] = 'publish'
                    result['wordpress_post']['link'] = publish_result.get('link', result['wordpress_post']['link'])
                    result['steps'].append("自動公開完了")
                    logger.info("✅ 自動公開完了")
                else:
                    result['steps'].append("自動公開失敗（下書きのまま）")
                    logger.warning("⚠️ 自動公開失敗、下書きのまま保存されました")
            
            result['success'] = True
            return result
            
        except Exception as e:
            logger.error(f"❌ フロー実行エラー: {e}")
            result['error'] = str(e)
            return result
    
    def _publish_post(self, publisher, post_id: int) -> Optional[Dict[str, Any]]:
        """投稿を公開状態に変更"""
        try:
            import requests
            import base64
            
            credentials = f"{publisher.wp_username}:{publisher.wp_password}"
            token = base64.b64encode(credentials.encode()).decode()
            headers = {
                'Authorization': f'Basic {token}',
                'Content-Type': 'application/json'
            }
            
            update_data = {'status': 'publish'}
            response = requests.post(
                f"{publisher.api_url}posts/{post_id}",
                json=update_data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"公開処理失敗: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"公開処理エラー: {e}")
            return None
    
    def get_recommended_settings(self) -> Dict[str, str]:
        """推奨設定を取得"""
        return {
            'safe_mode': 'draft',  # 安全重視: 下書き投稿
            'efficient_mode': 'publish',  # 効率重視: 即座に公開
            'balanced_mode': 'draft + auto_publish=True',  # バランス: 下書き→自動公開
            'team_mode': 'pending'  # チーム運用: レビュー待ち
        }
    
    def print_usage_guide(self) -> None:
        """使用方法ガイドを表示"""
        print("🎯 ReliableWordPressFlow 使用方法")
        print("=" * 50)
        
        settings = self.get_recommended_settings()
        print("\n📋 推奨設定:")
        for mode, setting in settings.items():
            print(f"  {mode}: {setting}")
        
        print("\n💡 使用例:")
        print("# 1. 安全重視（下書き投稿）")
        print("result = flow.generate_and_publish('AIトレンド2025', post_status='draft')")
        
        print("\n# 2. 効率重視（即座に公開）")
        print("result = flow.generate_and_publish('AIトレンド2025', post_status='publish')")
        
        print("\n# 3. バランス重視（下書き→自動公開）")
        print("result = flow.generate_and_publish('AIトレンド2025', post_status='publish', auto_publish=True)")

# 使用例とテスト
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    
    def test_reliable_flow():
        """ReliableWordPressFlowのテスト"""
        print("🧪 ReliableWordPressFlow テスト")
        
        try:
            # フロー初期化
            flow = ReliableWordPressFlow(use_delimiter_format=True, blog_type="ai")
            
            # 使用方法ガイド表示
            flow.print_usage_guide()
            
            # テスト実行（環境変数が設定されている場合のみ）
            if all(os.getenv(var) for var in ['GEMINI_API_KEY', 'WORDPRESS_URL', 'WORDPRESS_USERNAME', 'WORDPRESS_APP_PASSWORD']):
                print("\n🚀 実際のテスト実行")
                result = flow.generate_and_publish(
                    topic="2025年最新AIツール比較",
                    post_status="draft",  # 安全のため下書きで
                    auto_publish=False,
                    enable_inline_links=True
                )
                
                if result['success']:
                    print("✅ テスト成功")
                    print(f"記事: {result['article']['title']}")
                    print(f"WordPress ID: {result['wordpress_post']['id']}")
                    print(f"リンク: {result['wordpress_post']['link']}")
                else:
                    print(f"❌ テスト失敗: {result['error']}")
            else:
                print("\n⚠️ WordPress環境変数が未設定のため、実際のテストはスキップされました")
                
        except Exception as e:
            print(f"❌ テストエラー: {e}")
    
    test_reliable_flow()