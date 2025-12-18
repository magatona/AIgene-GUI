#!/usr/bin/env python3
"""
Google検索エンハンサー

既存の情報収集システムに加えて、Googleカスタム検索APIで
トレンドキーワードの詳細情報を収集します。
"""

import os
import logging
import requests
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class GoogleSearchEnhancer:
    """Google検索で情報を補強するクラス"""
    
    def __init__(self):
        """初期化"""
        # 両方の環境変数名に対応
        self.api_key = os.getenv('GOOGLE_SEARCH_API_KEY') or os.getenv('GCP_SEARCH_API_KEY')
        self.search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID') or os.getenv('CUSTOM_SEARCH_ENGINE_ID')
        
        if not self.api_key or not self.search_engine_id:
            logger.warning("Google検索API未設定。この機能は無効化されます。")
            logger.info("設定方法: https://developers.google.com/custom-search/v1/overview")
            self.enabled = False
        else:
            self.enabled = True
            logger.info("Google検索エンハンサーを初期化しました")
    
    def enhance_with_google_search(
        self, 
        top_keywords: List[tuple], 
        custom_topic: Optional[str] = None,
        max_results_per_keyword: int = 3
    ) -> Dict[str, Any]:
        """
        トップキーワードとカスタムトピックでGoogle検索を実行
        
        Args:
            top_keywords: [(keyword, count), ...] 形式のキーワードリスト
            custom_topic: ユーザー指定のカスタムトピック
            max_results_per_keyword: 各キーワードあたりの最大結果数
        
        Returns:
            検索結果の辞書
        """
        if not self.enabled:
            logger.debug("Google検索は無効化されています")
            return {'enabled': False, 'results': []}
        
        try:
            all_results = []
            
            # 1. カスタムトピックがある場合は優先的に検索
            if custom_topic:
                logger.info(f"🔍 カスタムトピックでGoogle検索: {custom_topic}")
                custom_results = self._search_google(custom_topic, max_results_per_keyword)
                if custom_results:
                    all_results.extend(custom_results)
            
            # 2. トップキーワード（上位3個）で検索
            keywords_to_search = top_keywords[:3]  # 上位3個のみ
            
            for keyword, count in keywords_to_search:
                logger.info(f"🔍 キーワードでGoogle検索: {keyword} (出現回数: {count})")
                
                # 2025年の最新情報に絞る
                search_query = f"{keyword} 2025 最新"
                results = self._search_google(search_query, max_results_per_keyword)
                
                if results:
                    all_results.extend(results)
            
            logger.info(f"✅ Google検索完了: {len(all_results)}件の追加情報を取得")
            
            return {
                'enabled': True,
                'results': all_results,
                'keywords_searched': [kw for kw, _ in keywords_to_search],
                'custom_topic_searched': custom_topic is not None
            }
            
        except Exception as e:
            logger.error(f"Google検索エラー: {e}")
            return {'enabled': False, 'error': str(e), 'results': []}
    
    def _search_google(self, query: str, num_results: int = 3) -> List[Dict[str, Any]]:
        """Google Custom Search APIで検索を実行"""
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.api_key,
                'cx': self.search_engine_id,
                'q': query,
                'num': num_results,
                'dateRestrict': 'm6',  # 過去6ヶ月以内
                'lr': 'lang_ja',  # 日本語優先
                'safe': 'active'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get('items', []):
                result = {
                    'title': item.get('title', ''),
                    'snippet': item.get('snippet', ''),
                    'link': item.get('link', ''),
                    'source': 'google_search',
                    'query': query
                }
                results.append(result)
            
            return results
            
        except requests.exceptions.RequestException as e:
            logger.warning(f"Google検索APIエラー ({query}): {e}")
            return []
        except Exception as e:
            logger.warning(f"Google検索処理エラー ({query}): {e}")
            return []
    
    def format_google_results_for_context(self, google_data: Dict[str, Any]) -> str:
        """Google検索結果をコンテキスト用にフォーマット"""
        if not google_data.get('enabled') or not google_data.get('results'):
            return ""
        
        results = google_data['results']
        
        context_lines = ["\n【Google検索による追加情報】"]
        
        # カスタムトピック検索結果
        if google_data.get('custom_topic_searched'):
            custom_results = [r for r in results if 'カスタムトピック' in r.get('query', '')][:2]
            if custom_results:
                context_lines.append("\n指定トピックの最新情報:")
                for r in custom_results:
                    context_lines.append(f"- {r['title']}: {r['snippet'][:100]}...")
        
        # キーワード検索結果
        keywords_searched = google_data.get('keywords_searched', [])
        if keywords_searched:
            context_lines.append(f"\nトレンドキーワード ({', '.join(keywords_searched)}) の詳細:")
            keyword_results = [r for r in results if any(kw in r.get('query', '') for kw in keywords_searched)][:5]
            for r in keyword_results:
                context_lines.append(f"- {r['title']}: {r['snippet'][:100]}...")
        
        return '\n'.join(context_lines)


# テスト用コード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    def test_google_search_enhancer():
        print("Google検索エンハンサーテスト")
        try:
            enhancer = GoogleSearchEnhancer()
            
            if not enhancer.enabled:
                print("⚠️ Google検索APIが設定されていません")
                print("\n設定方法:")
                print("1. Google Cloud Console (https://console.cloud.google.com/)")
                print("2. Custom Search API を有効化")
                print("3. APIキーを取得")
                print("4. カスタム検索エンジンを作成 (https://programmablesearchengine.google.com/)")
                print("5. .envに以下を追加:")
                print("   GOOGLE_SEARCH_API_KEY=your_api_key")
                print("   GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id")
                return
            
            # テスト1: トップキーワードのみ
            test_keywords = [
                ("ChatGPT", 5),
                ("Gemini", 3),
                ("Claude", 2)
            ]
            
            print("\n📝 テスト1: トップキーワードで検索")
            results1 = enhancer.enhance_with_google_search(test_keywords)
            print(f"結果: {len(results1.get('results', []))}件")
            
            # テスト2: カスタムトピック + キーワード
            print("\n📝 テスト2: カスタムトピック + キーワードで検索")
            custom_topic = "2025年のAI技術トレンド"
            results2 = enhancer.enhance_with_google_search(test_keywords, custom_topic)
            print(f"結果: {len(results2.get('results', []))}件")
            
            # コンテキストフォーマット
            context = enhancer.format_google_results_for_context(results2)
            print(f"\nコンテキスト:\n{context}")
            
            print("\n✅ テスト完了")
            
        except Exception as e:
            print(f"❌ テスト失敗: {e}")
    
    test_google_search_enhancer()
