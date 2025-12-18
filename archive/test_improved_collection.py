#!/usr/bin/env python3
"""
改善された情報収集プロセステストスクリプト

改善された情報収集プロセスのテストを行います。
"""

import os
import sys
import json
from datetime import datetime
from typing import Dict, Any, Union, List
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_improved_collection():
    """改善された情報収集プロセスのテスト"""
    print("改善された情報収集プロセステスト")
    print("=" * 30)
    
    try:
        # MultiSourceCollectorのインポート
        from src.collectors.multi_source_collector import MultiSourceCollector
        
        # AIブログ用のコレクターを初期化
        print("AIブログ用コレクターを初期化中...")
        collector = MultiSourceCollector("ai")
        
        # すべてのソースから情報を収集
        print("\nすべてのソースから情報を収集中...")
        start_time = datetime.now()
        results = collector.collect_all_sources(10)
        end_time = datetime.now()
        
        collection_time = (end_time - start_time).total_seconds()
        print(f"収集時間: {collection_time:.2f}秒")
        
        # 収集結果のサマリーを表示
        summary = results.get("summary", {})
        # summaryが辞書であることを確認
        if isinstance(summary, dict):
            print(f"\n収集結果サマリー:")
            print(f"  フォーカス: {summary.get('focus', 'N/A')}")
            print(f"  総アイテム数: {summary.get('total_items', 0)}")
            
            sources_count = summary.get('sources_count', {})
            print(f"  ソース別アイテム数:")
            print(f"    Reddit: {sources_count.get('reddit', 0)}")
            print(f"    Hacker News: {sources_count.get('hackernews', 0)}")
            print(f"    GitHub: {sources_count.get('github', 0)}")
            print(f"    RSS: {sources_count.get('rss', 0)}")
            
            # トップキーワードを表示
            top_keywords = summary.get('top_keywords', [])
            if top_keywords:
                print(f"  トップキーワード:")
                for keyword, count in top_keywords[:5]:
                    print(f"    {keyword}: {count}")
        else:
            print("\nサマリー情報がありません。")
        
        # GitHubリポジトリの詳細を表示
        github_items = results.get("github", [])
        # github_itemsがリストであることを確認
        if isinstance(github_items, list) and github_items:
            print(f"\nGitHubリポジトリ (トップ5):")
            for i, repo in enumerate(github_items[:5], 1):
                if isinstance(repo, dict):
                    print(f"\n{i}. {repo.get('title', 'N/A')}")
                    print(f"   説明: {repo.get('content', 'N/A')}")
                    print(f"   スター数: {repo.get('score', 0)}")
                    print(f"   言語: {repo.get('language', 'Unknown')}")
                    print(f"   URL: {repo.get('url', 'N/A')}")
                    print(f"   更新日: {repo.get('updated', 'N/A')}")
        else:
            print("\nGitHubリポジトリが収集されませんでした。")
            
        # 記事トピックの生成をテスト
        print(f"\n記事トピック生成をテスト中...")
        topics = collector.generate_article_topics(results)
        if topics:
            print(f"  生成された記事トピック:")
            for i, topic in enumerate(topics, 1):
                print(f"    {i}. {topic}")
        else:
            print("  記事トピックが生成されませんでした。")
            
        # 結果をJSONファイルに保存
        output_file = "improved_collection_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n結果をファイルに保存しました: {output_file}")
            
        return True
        
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" 改善された情報収集プロセステスト開始")
    print("=" * 50)
    
    success = test_improved_collection()
    
    if success:
        print("\n🎉 改善された情報収集プロセステスト成功")
    else:
        print("\n💥 改善された情報収集プロセステスト失敗")
    
    sys.exit(0 if success else 1)