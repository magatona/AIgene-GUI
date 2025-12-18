#!/usr/bin/env python3
"""
GitHub情報収集テストスクリプト

GitHubからの情報収集プロセスのパフォーマンスを評価します。
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def test_github_collection():
    """GitHub情報収集のテスト"""
    print("GitHub情報収集テスト")
    print("=" * 30)
    
    try:
        # MultiSourceCollectorのインポート
        from src.collectors.multi_source_collector import MultiSourceCollector
        
        # AIブログ用のコレクターを初期化
        print("AIブログ用コレクターを初期化中...")
        collector = MultiSourceCollector("ai")
        
        # GitHubクエリの表示
        print(f"GitHubクエリ: {collector.github_query}")
        
        # GitHubトレンドの収集
        print("\nGitHubトレンドを収集中...")
        start_time = datetime.now()
        github_trends = collector.collect_github_trends(10)
        end_time = datetime.now()
        
        collection_time = (end_time - start_time).total_seconds()
        print(f"収集時間: {collection_time:.2f}秒")
        print(f"収集されたアイテム数: {len(github_trends)}")
        
        # 収集されたアイテムの詳細を表示
        if github_trends:
            print("\n収集されたGitHubリポジトリ:")
            for i, repo in enumerate(github_trends, 1):
                print(f"\n{i}. {repo['title']}")
                print(f"   説明: {repo['content']}")
                print(f"   スター数: {repo['score']}")
                print(f"   言語: {repo['language']}")
                print(f"   URL: {repo['url']}")
                print(f"   作成日: {repo['created']}")
        else:
            print("GitHubリポジトリが収集されませんでした。")
            
        # 結果をJSONファイルに保存
        output_file = "github_collection_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(github_trends, f, ensure_ascii=False, indent=2)
        print(f"\n結果をファイルに保存しました: {output_file}")
            
        return True
        
    except Exception as e:
        print(f"テスト実行中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" GitHub情報収集テスト開始")
    print("=" * 50)
    
    success = test_github_collection()
    
    if success:
        print("\n🎉 GitHub情報収集テスト成功")
    else:
        print("\n💥 GitHub情報収集テスト失敗")
    
    sys.exit(0 if success else 1)