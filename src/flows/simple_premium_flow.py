#!/usr/bin/env python3
"""
シンプル有料コンテンツ生成フロー

既存のMultiSourceWordPressFlowをベースにした
シンプルな有料コンテンツ生成システム
"""

import os
import sys
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow

logger = logging.getLogger(__name__)

class SimplePremiumFlow(MultiSourceWordPressFlow):
    """シンプル有料コンテンツフロー"""
    
    def __init__(self, provider: str = "gemini", platform: str = "note"):
        """
        シンプル有料コンテンツフローの初期化
        
        Args:
            provider: AI プロバイダー ("gemini" or "claude4")
            platform: 投稿プラットフォーム ("note", "coconala", "brain")
        """
        # 親クラスを premium ブログタイプで初期化
        super().__init__(provider, blog_type="premium")
        
        self.platform = platform
        self.output_dir = Path("output/premium_content")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(
            "Simple premium content flow initialized (provider: %s, platform: %s)",
            self.provider,
            self.platform
        )
    
    def generate_premium_content(self, topic: str, content_memo: str = "") -> Dict[str, Any]:
        """
        有料コンテンツ生成（シンプル版）
        
        Args:
            topic: 記事トピック
            content_memo: 記事内容メモ（オプション）
            
        Returns:
            生成結果辞書
        """
        try:
            logger.info("🎯 シンプル有料コンテンツ生成開始: %s", topic)
            
            # Step 1: 情報収集（既存のフローを使用）
            logger.info("📡 情報収集中...")
            results = self.info_collector.collect_all_sources()
            
            # Step 2: Google検索で情報を強化
            logger.info("🔍 Google検索で情報を強化中...")
            enhanced_results = self.google_enhancer.enhance_with_google_search(results, topic)
            
            # Step 3: 有料コンテンツ専用の記事生成
            logger.info("🤖 有料コンテンツ生成中...")
            
            # 有料コンテンツ用のプロンプトを作成
            premium_prompt = self._create_premium_prompt(topic, content_memo, enhanced_results)
            
            # 記事生成（アフィリエイトや画像生成は無効化）
            article_result = self.article_generator.generate_article(premium_prompt)
            
            if not article_result.success:
                return {
                    'success': False,
                    'error': f'記事生成に失敗しました: {article_result.error}'
                }
            
            # 記事内容をクリーンアップ（JSONフォーマットを除去）
            clean_content = self._clean_article_content(article_result.content, article_result.title)
            
            # Step 4: ファイル保存
            logger.info("💾 ファイル保存中...")
            saved_files = self._save_premium_content(topic, clean_content)
            
            return {
                'success': True,
                'article': clean_content,
                'files': saved_files,
                'platform': self.platform,
                'topic': topic,
                'title': article_result.title
            }
            
        except Exception as e:
            logger.error("有料コンテンツ生成エラー: %s", str(e))
            return {
                'success': False,
                'error': f'生成エラー: {str(e)}'
            }
    

    
    def _create_premium_prompt(self, topic: str, content_memo: str, enhanced_results: Dict[str, Any]) -> str:
        """有料コンテンツ用のプロンプトを作成"""
        
        base_prompt = f"""あなたは有料コンテンツ専門のライターです。以下の条件で高品質な有料記事を作成してください。

【記事設定】
- プラットフォーム: {self.platform}
- トピック: {topic}
- 目標文字数: 3000文字以上
- 品質レベル: 有料販売可能な高品質コンテンツ

【コンテンツ要件】
1. 実用性の高い具体的な情報
2. 読者が即座に活用できるノウハウ
3. 他では得られない独自の視点
4. 体系的で理解しやすい構成
5. 具体例や数値データの豊富な使用

【記事構成】
1. 魅力的なタイトル
2. 読者の課題を明確にする導入
3. 解決策の体系的な説明（3-5つのポイント）
4. 具体的な実践方法
5. 期待できる成果・効果
6. まとめと次のアクション

【重要な注意事項】
- 有料コンテンツとして価値のある内容にする
- 読者が「お金を払って良かった」と思える品質を保つ
- 具体的で実践的な内容を重視する
- 専門性と分かりやすさのバランスを取る
- オリジナリティのある視点を含める
- アフィリエイトリンクは含めない
- 商品紹介は最小限にする

"""
        
        if content_memo:
            base_prompt += f"""
【記事内容の指針】
{content_memo}

上記の内容を参考に、より具体的で実践的な記事を作成してください。
"""
        
        # 収集した情報を追加（簡潔に）
        if enhanced_results.get('search_results'):
            search_info = str(enhanced_results['search_results'])[:500]  # 500文字に制限
            base_prompt += f"""
【参考情報】
{search_info}...

上記の最新情報も参考にして、トレンドを踏まえた内容にしてください。
"""
        
        base_prompt += """
それでは、上記の条件に従って高品質な有料記事を作成してください。
記事はMarkdown形式で、見出しや箇条書きを適切に使用してください。
"""
        
        return base_prompt
    
    def _clean_article_content(self, content: str, title: str) -> str:
        """記事内容をクリーンアップ（JSONフォーマットなどを除去）"""
        
        # JSONブロックを除去
        import re
        
        # ```json から ``` までのブロックを除去
        content = re.sub(r'```json.*?```', '', content, flags=re.DOTALL)
        
        # 単独のJSONオブジェクトを除去
        content = re.sub(r'^\s*\{.*?\}\s*$', '', content, flags=re.MULTILINE | re.DOTALL)
        
        # 余分な改行を整理
        content = re.sub(r'\n{3,}', '\n\n', content)
        
        # 先頭と末尾の空白を除去
        content = content.strip()
        
        # タイトルが重複している場合は除去
        if content.startswith(f'# {title}'):
            lines = content.split('\n')
            content = '\n'.join(lines[1:]).strip()
        
        return content
    
    def _save_premium_content(self, topic: str, article_content: str) -> Dict[str, str]:
        """有料コンテンツをファイルに保存"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).strip()[:50]
        
        # メインコンテンツファイル
        content_filename = f"{timestamp}_{safe_topic}_{self.platform}.md"
        content_path = self.output_dir / content_filename
        
        # 記事内容をそのまま使用
        
        with open(content_path, 'w', encoding='utf-8') as f:
            f.write(f"# {topic}\n\n")
            f.write(f"**プラットフォーム**: {self.platform}\n")
            f.write(f"**生成日時**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**文字数**: {len(article_content)}文字\n\n")
            f.write("---\n\n")
            f.write(article_content)
        
        logger.info("✅ 有料コンテンツを保存しました: %s", content_path)
        
        return {
            'content': str(content_path),
            'platform': self.platform,
            'timestamp': timestamp
        }

if __name__ == "__main__":
    # テスト実行
    flow = SimplePremiumFlow(provider="gemini", platform="note")
    
    test_topic = "AIを活用した副業で月10万円稼ぐ具体的な方法"
    test_memo = """
    - ChatGPTを使った記事作成代行
    - AI画像生成でのデザイン制作
    - プロンプト販売
    - 具体的な収益例と手順
    """
    
    result = flow.generate_premium_content(test_topic, test_memo)
    
    if result['success']:
        print("✅ 有料コンテンツ生成成功！")
        print(f"保存先: {result['files']['content']}")
    else:
        print(f"❌ 生成失敗: {result['error']}")