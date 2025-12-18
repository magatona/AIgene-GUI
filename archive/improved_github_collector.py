#!/usr/bin/env python3
"""
改善されたGitHub情報収集スクリプト

GitHub情報収集プロセスの改善版を実装します。
"""

import os
import sys
import requests
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

class ImprovedGitHubCollector:
    """改善されたGitHub情報収集クラス"""
    
    def __init__(self, focus: str = "ai"):
        self.focus = focus
        self.github_token = os.getenv("GITHUB_TOKEN")  # GitHubトークン（ある場合）
        
        # フォーカス別のクエリ設定
        self.queries = {
            "ai": {
                "primary": "machine learning OR artificial intelligence OR ChatGPT OR LLM OR Gemini OR Claude",
                "secondary": "deep learning OR neural network OR transformer OR 'large language model' OR 'generative AI'",
                "tertiary": "AI OR ML OR NLP OR computer vision OR reinforcement learning"
            },
            "gaming": {
                "primary": "game development OR game engine OR unity OR unreal engine",
                "secondary": "gaming OR game design OR VR OR AR",
                "tertiary": "indie game OR mobile game OR esports"
            }
        }
        
        # GitHub APIの設定
        self.api_url = "https://api.github.com/search/repositories"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "AIgene-GitHub-Collector"
        }
        
        # GitHubトークンがある場合はヘッダーに追加
        if self.github_token:
            self.headers["Authorization"] = f"token {self.github_token}"
    
    def collect_trends(self, max_items: int = 15) -> List[Dict[str, Any]]:
        """改善されたGitHubトレンド収集"""
        trends: List[Dict[str, Any]] = []
        seen_repos = set()  # 重複を避けるためのセット
        
        try:
            # フォーカスに応じたクエリを取得
            focus_queries = self.queries.get(self.focus, self.queries["ai"])
            
            # 複数のクエリで収集（制限に引っかからないように分割）
            queries_to_try = [
                focus_queries["primary"],
                f"({focus_queries['primary']}) OR ({focus_queries['secondary']})",
                f"({focus_queries['primary']}) OR ({focus_queries['tertiary']})"
            ]
            
            items_per_query = max(5, max_items // len(queries_to_try))
            
            for query in queries_to_try:
                if len(trends) >= max_items:
                    break
                    
                query_with_date = f"{query} created:>2025-04-01"
                params = {
                    "q": query_with_date,
                    "sort": "updated",  # 更新日時でソート
                    "order": "desc",
                    "per_page": items_per_query
                }
                
                print(f"GitHub API呼び出し: {query_with_date}")
                
                try:
                    response = requests.get(
                        self.api_url, 
                        headers=self.headers, 
                        params=params, 
                        timeout=15
                    )
                    response.raise_for_status()
                    data = response.json()
                    
                    for repo in data.get("items", []):
                        # 重複チェック
                        repo_id = repo.get("full_name", "")
                        if repo_id in seen_repos:
                            continue
                        seen_repos.add(repo_id)
                        
                        # リポジトリ情報を整形
                        trend_info = {
                            "title": repo.get("full_name", ""),
                            "content": (repo.get("description") or "")[:240],
                            "score": repo.get("stargazers_count", 0),
                            "language": repo.get("language", "Unknown"),
                            "url": repo.get("html_url", ""),
                            "created": repo.get("created_at", ""),
                            "updated": repo.get("updated_at", ""),
                            "source": "github"
                        }
                        
                        trends.append(trend_info)
                        
                        if len(trends) >= max_items:
                            break
                            
                except requests.exceptions.RequestException as e:
                    print(f"GitHub API呼び出しエラー: {e}")
                    continue
                    
            # スコアでソートして上位を返す
            trends.sort(key=lambda x: x.get("score", 0), reverse=True)
            
        except Exception as e:
            print(f"GitHub情報収集エラー: {e}")
            
        return trends[:max_items]
    
    def collect_with_multiple_strategies(self, max_items: int = 15) -> List[Dict[str, Any]]:
        """複数の戦略でGitHubトレンドを収集"""
        trends: List[Dict[str, Any]] = []
        seen_repos = set()
        
        try:
            focus_queries = self.queries.get(self.focus, self.queries["ai"])
            
            # 戦略1: 最新更新されたリポジトリ
            strategy1 = self._collect_with_params(
                f"({focus_queries['primary']}) created:>2025-04-01",
                "updated", "desc", min(10, max_items)
            )
            
            # 戦略2: 高スター数のリポジトリ
            strategy2 = self._collect_with_params(
                f"({focus_queries['primary']}) created:>2025-04-01",
                "stars", "desc", min(10, max_items)
            )
            
            # 戦略3: 二次キーワードで最新更新されたリポジトリ
            strategy3 = self._collect_with_params(
                f"({focus_queries['secondary']}) created:>2025-04-01",
                "updated", "desc", min(5, max_items)
            )
            
            # すべての結果を結合
            all_results = strategy1 + strategy2 + strategy3
            
            # 重複を除去してスコアでソート
            for repo in all_results:
                repo_id = repo.get("title", "")
                if repo_id not in seen_repos:
                    seen_repos.add(repo_id)
                    trends.append(repo)
            
            trends.sort(key=lambda x: x.get("score", 0), reverse=True)
            
        except Exception as e:
            print(f"複数戦略での収集エラー: {e}")
            
        return trends[:max_items]
    
    def _collect_with_params(self, query: str, sort: str, order: str, per_page: int) -> List[Dict[str, Any]]:
        """指定されたパラメータでGitHub情報を収集"""
        results: List[Dict[str, Any]] = []
        
        try:
            params = {
                "q": query,
                "sort": sort,
                "order": order,
                "per_page": per_page
            }
            
            response = requests.get(
                self.api_url,
                headers=self.headers,
                params=params,
                timeout=15
            )
            response.raise_for_status()
            data = response.json()
            
            for repo in data.get("items", []):
                trend_info = {
                    "title": repo.get("full_name", ""),
                    "content": (repo.get("description") or "")[:240],
                    "score": repo.get("stargazers_count", 0),
                    "language": repo.get("language", "Unknown"),
                    "url": repo.get("html_url", ""),
                    "created": repo.get("created_at", ""),
                    "updated": repo.get("updated_at", ""),
                    "source": "github"
                }
                results.append(trend_info)
                
        except Exception as e:
            print(f"パラメータ指定収集エラー: {e}")
            
        return results

def test_improved_collector():
    """改善されたGitHub情報収集のテスト"""
    print("改善されたGitHub情報収集テスト")
    print("=" * 30)
    
    try:
        # 改善されたコレクターの初期化
        print("改善されたGitHubコレクターを初期化中...")
        collector = ImprovedGitHubCollector("ai")
        
        # 基本的な収集テスト
        print("\n基本的な収集テスト...")
        start_time = datetime.now()
        trends = collector.collect_trends(15)
        end_time = datetime.now()
        
        collection_time = (end_time - start_time).total_seconds()
        print(f"収集時間: {collection_time:.2f}秒")
        print(f"収集されたアイテム数: {len(trends)}")
        
        if trends:
            print("\n収集されたGitHubリポジトリ:")
            for i, repo in enumerate(trends, 1):
                print(f"\n{i}. {repo['title']}")
                print(f"   説明: {repo['content']}")
                print(f"   スター数: {repo['score']}")
                print(f"   言語: {repo['language']}")
                print(f"   URL: {repo['url']}")
                print(f"   更新日: {repo['updated']}")
        else:
            print("GitHubリポジトリが収集されませんでした。")
            
        # 複数戦略での収集テスト
        print("\n複数戦略での収集テスト...")
        start_time = datetime.now()
        multi_trends = collector.collect_with_multiple_strategies(15)
        end_time = datetime.now()
        
        multi_collection_time = (end_time - start_time).total_seconds()
        print(f"複数戦略収集時間: {multi_collection_time:.2f}秒")
        print(f"複数戦略で収集されたアイテム数: {len(multi_trends)}")
        
        if multi_trends:
            print("\n複数戦略で収集されたGitHubリポジトリ:")
            for i, repo in enumerate(multi_trends[:5], 1):  # 最初の5件のみ表示
                print(f"\n{i}. {repo['title']}")
                print(f"   説明: {repo['content']}")
                print(f"   スター数: {repo['score']}")
                print(f"   言語: {repo['language']}")
                print(f"   URL: {repo['url']}")
                print(f"   更新日: {repo['updated']}")
                
        return True
        
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" 改善されたGitHub情報収集テスト開始")
    print("=" * 50)
    
    success = test_improved_collector()
    
    if success:
        print("\n🎉 改善されたGitHub情報収集テスト成功")
    else:
        print("\n💥 改善されたGitHub情報収集テスト失敗")
    
    sys.exit(0 if success else 1)