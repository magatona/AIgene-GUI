#!/usr/bin/env python3
"""
SEO戦略トリプル記事生成フロー

1つのトピックから3つのSEOキーワード戦略で記事を生成：
1. メジャーキーワード: 検索ボリューム大、幅広い層向け
2. マイナーキーワード: 検索ボリューム中、具体的なニーズ
3. ロングテールキーワード: 検索ボリューム小、高コンバージョン

使用方法:
    python run_triple_article_flow.py "AIモデル"
    python run_triple_article_flow.py "ゲーミングPC" --provider gemini --blog-type gaming
    python run_triple_article_flow.py "節約術" --provider gemini --blog-type lifestyle

例:
    トピック: "AIモデル"
    → メジャー: "AIモデルとは？種類と選び方の完全ガイド"
    → マイナー: "AIモデルのAPI比較と料金プラン"
    → ロングテール: "AIモデルをローカルで動かす方法【日本語対応・初心者向け】"
"""

import os
import sys
import logging
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, List

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
    from dotenv import load_dotenv
except ImportError as e:
    print(f"必要なモジュールが見つかりません: {e}", file=sys.stderr)
    sys.exit(1)

# 環境変数を読み込み
load_dotenv()

# ロガー設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# SEO戦略に基づくキーワード定義（改善版）
KEYWORD_STRATEGY = {
    'major': {
        'name': 'メジャーキーワード',
        'description': '検索ボリュームが大きい主要キーワード。幅広い読者層をカバー。',
        'search_volume': '高（月間10,000回以上）',
        'competition': '高',
        'target': '初心者〜中級者、幅広い層',
        'content_focus': '基礎知識、全体像、入門ガイド',
        'tone': '分かりやすく、親しみやすい',
        'article_goal': '読者の基礎理解を深め、興味を喚起する'
    },
    'minor': {
        'name': 'マイナーキーワード（ミドルキーワード）',
        'description': '検索ボリュームは中程度。具体的なニーズに応える実践的な内容。',
        'search_volume': '中（月間1,000〜10,000回）',
        'competition': '中',
        'target': '中級者、具体的な情報を求める人',
        'content_focus': '比較、選び方、実践方法、おすすめ',
        'tone': '実践的で、具体的',
        'article_goal': '読者の意思決定をサポートし、行動を促す'
    },
    'longtail': {
        'name': 'ロングテールキーワード',
        'description': '検索ボリュームは少ないが、非常に具体的なニーズに応える。',
        'search_volume': '低（月間100〜1,000回）',
        'competition': '低',
        'target': '明確なニーズを持つ人、購入・実行直前の人',
        'content_focus': '具体的な手順、詳細ガイド、ニッチな情報',
        'tone': '詳細で、実践的',
        'article_goal': '読者の具体的な問題を解決し、即座に行動できるようにする'
    }
}

class TripleArticleFlow:
    """トリプル記事生成フロー"""
    
    def __init__(self, provider: str = "gemini", blog_type: str = "ai"):
        """初期化"""
        self.provider = provider
        self.blog_type = blog_type
        self.results = []
        
        logger.info(f"トリプル記事生成フロー初期化 (provider: {provider}, blog: {blog_type})")
    
    def generate_triple_articles(self, base_topic: str) -> List[Dict[str, Any]]:
        """SEO戦略に基づいて3つのキーワードで記事を生成
        
        Args:
            base_topic: ベーストピック（例: "AIモデル"）
            
        Returns:
            生成結果のリスト
        """
        logger.info(f"🚀 SEO戦略トリプル記事生成開始: {base_topic}")
        logger.info("=" * 60)
        logger.info("📊 SEO戦略:")
        logger.info("  1. メジャーキーワード: 検索ボリューム大、幅広い層向け")
        logger.info("  2. マイナーキーワード: 検索ボリューム中、具体的なニーズ")
        logger.info("  3. ロングテールキーワード: 検索ボリューム小、高コンバージョン")
        logger.info("=" * 60)
        
        results = []
        
        for keyword_type in ['major', 'minor', 'longtail']:
            strategy = KEYWORD_STRATEGY[keyword_type]
            
            logger.info(f"\n📝 [{strategy['name']}] 記事生成中...")
            logger.info(f"   説明: {strategy['description']}")
            logger.info(f"   検索ボリューム: {strategy['search_volume']}")
            logger.info(f"   競合: {strategy['competition']}")
            logger.info(f"   ターゲット: {strategy['target']}")
            
            # トピックをSEO戦略に合わせて調整
            adjusted_topic = self._adjust_topic_for_seo_strategy(base_topic, keyword_type, strategy)
            logger.info(f"   調整後トピック: {adjusted_topic}")
            
            # 記事生成（SEO戦略情報を含める）
            try:
                # SEO戦略情報を簡潔に追加
                seo_context = self._build_seo_context(keyword_type, strategy)
                # トピックとSEOコンテキストを明確に分離
                enhanced_topic = f"{adjusted_topic}\n\n{seo_context}"
                
                logger.info(f"   📝 記事生成プロンプト長: {len(enhanced_topic)}文字")
                
                flow = MultiSourceWordPressFlow(provider=self.provider, blog_type=self.blog_type)
                success = flow.run_auto_flow(custom_topic=enhanced_topic)
                
                if success:
                    result = {
                        'keyword_type': keyword_type,
                        'keyword_name': strategy['name'],
                        'topic': adjusted_topic,
                        'search_volume': strategy['search_volume'],
                        'competition': strategy['competition'],
                        'target': strategy['target'],
                        'success': True,
                        'flow': flow,
                        'timestamp': datetime.now()
                    }
                    results.append(result)
                    logger.info(f"✅ [{strategy['name']}] 記事生成完了")
                else:
                    logger.error(f"❌ [{strategy['name']}] 記事生成失敗")
                    results.append({
                        'keyword_type': keyword_type,
                        'keyword_name': strategy['name'],
                        'topic': adjusted_topic,
                        'success': False,
                        'error': '記事生成に失敗しました'
                    })
                    
            except Exception as e:
                logger.error(f"❌ [{strategy['name']}] エラー: {e}", exc_info=True)
                results.append({
                    'keyword_type': keyword_type,
                    'keyword_name': strategy['name'],
                    'topic': adjusted_topic,
                    'success': False,
                    'error': str(e)
                })
        
        self.results = results
        self._print_summary(results)
        
        return results
    
    def _adjust_topic_for_seo_strategy(self, base_topic: str, keyword_type: str, strategy: Dict[str, str]) -> str:
        """SEO戦略とブログタイプに合わせてトピックを調整
        
        Args:
            base_topic: ベーストピック（例: "AIモデル"）
            keyword_type: キーワードタイプ（major/minor/longtail）
            strategy: SEO戦略の定義
            
        Returns:
            調整後のトピック
        """
        # ブログタイプ別のトピック調整
        if self.blog_type == 'ai':
            return self._adjust_for_ai_blog(base_topic, keyword_type)
        elif self.blog_type == 'gaming':
            return self._adjust_for_gaming_blog(base_topic, keyword_type)
        elif self.blog_type == 'note':
            return self._adjust_for_note_blog(base_topic, keyword_type)
        elif self.blog_type == 'lifestyle':
            return self._adjust_for_lifestyle_blog(base_topic, keyword_type)
        else:
            # デフォルト
            return self._adjust_for_ai_blog(base_topic, keyword_type)
    
    def _adjust_for_ai_blog(self, base_topic: str, keyword_type: str) -> str:
        """AIブログ用のトピック調整（改善版）"""
        if keyword_type == 'major':
            # メジャー: 基礎知識と全体像
            return f"{base_topic}の基礎知識と最新動向【初心者向け完全ガイド】"
        elif keyword_type == 'minor':
            # マイナー: 実践的な比較と選び方
            return f"{base_topic}の比較と選び方【料金・性能・使いやすさで徹底比較】"
        elif keyword_type == 'longtail':
            # ロングテール: 具体的な実装方法
            return f"{base_topic}を無料で始める方法【初心者向けステップバイステップガイド】"
        return base_topic
    
    def _adjust_for_gaming_blog(self, base_topic: str, keyword_type: str) -> str:
        """ゲーミングブログ用のトピック調整（改善版）"""
        if keyword_type == 'major':
            # メジャー: 基礎知識と選び方
            return f"{base_topic}の選び方【初心者向け完全ガイド・スペック解説付き】"
        elif keyword_type == 'minor':
            # マイナー: おすすめと比較
            return f"{base_topic}おすすめ比較【予算別・用途別に厳選紹介】"
        elif keyword_type == 'longtail':
            # ロングテール: 具体的な条件での選定
            return f"予算5万円で選ぶ{base_topic}【初心者向け・コスパ最強構成】"
        return base_topic
    
    def _adjust_for_note_blog(self, base_topic: str, keyword_type: str) -> str:
        """note用のトピック調整（改善版）"""
        if keyword_type == 'major':
            # メジャー: 基本と始め方
            return f"{base_topic}を始めるための基礎知識【初心者向けガイド】"
        elif keyword_type == 'minor':
            # マイナー: 実践的な方法
            return f"{base_topic}で成果を出すための実践テクニック【具体例付き】"
        elif keyword_type == 'longtail':
            # ロングテール: 失敗しないポイント
            return f"{base_topic}で失敗しないための注意点【初心者が陥りがちな罠】"
        return base_topic
    
    def _adjust_for_lifestyle_blog(self, base_topic: str, keyword_type: str) -> str:
        """生活お得情報ブログ用のトピック調整（改善版）"""
        if keyword_type == 'major':
            # メジャー: 基本的な節約術
            return f"{base_topic}で賢く節約する方法【初心者向け完全ガイド】"
        elif keyword_type == 'minor':
            # マイナー: シーン別・項目別
            return f"{base_topic}のおすすめ活用法【シーン別・予算別に紹介】"
        elif keyword_type == 'longtail':
            # ロングテール: 具体的な状況
            return f"{base_topic}で月1万円節約する具体的な方法【実践ステップ付き】"
        return base_topic
    
    def _build_seo_context(self, keyword_type: str, strategy: Dict[str, str]) -> str:
        """SEO戦略情報をコンテキストとして構築（簡潔版）
        
        Args:
            keyword_type: キーワードタイプ
            strategy: SEO戦略の定義
            
        Returns:
            SEOコンテキスト文字列（簡潔で明確）
        """
        context = f"""
【この記事のSEO戦略】
キーワードタイプ: {strategy['name']}
ターゲット読者: {strategy['target']}
記事の目的: {strategy['article_goal']}
コンテンツの焦点: {strategy['content_focus']}
トーン: {strategy['tone']}

【重要】この記事は3部作の一部です：
"""
        
        if keyword_type == 'major':
            context += """
- **この記事（メジャー）**: 基礎知識と全体像を分かりやすく解説
- マイナー記事: 具体的な比較と選び方を実践的に解説
- ロングテール記事: 詳細な手順とニッチな情報を提供

【この記事で重視すること】
✅ 初心者でも理解できる分かりやすさ
✅ トピックの全体像を把握できる構成
✅ 基礎知識を網羅的にカバー
✅ 次のステップ（マイナー記事）への自然な導線
"""
        elif keyword_type == 'minor':
            context += """
- メジャー記事: 基礎知識と全体像を分かりやすく解説
- **この記事（マイナー）**: 具体的な比較と選び方を実践的に解説
- ロングテール記事: 詳細な手順とニッチな情報を提供

【この記事で重視すること】
✅ 具体的な比較情報（料金、性能、機能など）
✅ 実践的な選び方とおすすめ
✅ 読者の意思決定をサポート
✅ 詳細ガイド（ロングテール記事）への自然な導線
"""
        elif keyword_type == 'longtail':
            context += """
- メジャー記事: 基礎知識と全体像を分かりやすく解説
- マイナー記事: 具体的な比較と選び方を実践的に解説
- **この記事（ロングテール）**: 詳細な手順とニッチな情報を提供

【この記事で重視すること】
✅ 具体的な手順とステップバイステップガイド
✅ ニッチな情報や独自の視点
✅ 読者が即座に行動できる実践的な内容
✅ 詳細で専門的な情報
"""
        
        return context
    

    
    def _print_summary(self, results: List[Dict[str, Any]]):
        """結果サマリーを表示"""
        logger.info("\n" + "=" * 80)
        logger.info("📊 SEO戦略トリプル記事生成結果サマリー")
        logger.info("=" * 80)
        
        success_count = sum(1 for r in results if r['success'])
        total_count = len(results)
        
        logger.info(f"✅ 成功: {success_count}/{total_count}件")
        logger.info("")
        
        for result in results:
            status = "✅" if result['success'] else "❌"
            logger.info(f"{status} [{result['keyword_name']}]")
            logger.info(f"   トピック: {result['topic']}")
            
            if result['success']:
                logger.info(f"   検索ボリューム: {result['search_volume']}")
                logger.info(f"   競合: {result['competition']}")
                logger.info(f"   ターゲット: {result['target']}")
            else:
                if 'error' in result:
                    logger.info(f"   エラー: {result['error']}")
            logger.info("")
        
        logger.info("=" * 80)
        logger.info("💡 SEO戦略のポイント:")
        logger.info("  1. メジャーキーワード記事で幅広いトラフィックを獲得")
        logger.info("  2. マイナーキーワード記事で具体的なニーズに応える")
        logger.info("  3. ロングテール記事で高コンバージョンを狙う")
        logger.info("  4. 3つの記事を内部リンクで繋げてSEO効果を最大化")
        logger.info("=" * 80)

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='トリプル記事生成フロー')
    parser.add_argument('topic', help='ベーストピック（例: AI技術）')
    parser.add_argument('--provider', choices=['gemini', 'gpt5', 'claude4'], default='gemini', help='AIプロバイダー')
    parser.add_argument('--blog-type', choices=['ai', 'gaming', 'note', 'lifestyle'], default='ai', help='ブログタイプ')
    
    args = parser.parse_args()
    
    exit_code = 1
    
    try:
        flow = TripleArticleFlow(provider=args.provider, blog_type=args.blog_type)
        results = flow.generate_triple_articles(args.topic)
        
        success_count = sum(1 for r in results if r['success'])
        
        if success_count == len(results):
            print(f"\n🎉 全ての記事生成が完了しました！")
            exit_code = 0
        elif success_count > 0:
            print(f"\n⚠️ 一部の記事生成に失敗しました（{success_count}/{len(results)}件成功）")
            exit_code = 1
        else:
            print(f"\n❌ 全ての記事生成に失敗しました")
            exit_code = 1
            
    except Exception as e:
        logger.error(f"メイン処理エラー: {e}", exc_info=True)
        print(f"❌ エラーが発生しました: {e}")
        exit_code = 1
    
    finally:
        # 強制的にプログラムを終了
        logger.info("プログラムを終了します...")
        
        # ロギングハンドラーをフラッシュして閉じる
        logging.shutdown()
        
        # 強制終了
        os._exit(exit_code)

if __name__ == "__main__":
    main()
