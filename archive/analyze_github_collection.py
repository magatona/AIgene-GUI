#!/usr/bin/env python3
"""
GitHub情報収集詳細分析スクリプト

GitHub収集プロセスの詳細な分析と改善点の特定を行います。
"""

import os
import sys
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 環境変数の読み込み
load_dotenv()

def analyze_github_collection():
    """GitHub情報収集の詳細分析"""
    print("GitHub情報収集詳細分析")
    print("=" * 30)
    
    try:
        # MultiSourceCollectorのインポート
        from src.collectors.multi_source_collector import MultiSourceCollector, FOCUS_CONFIGS
        
        # AIブログ用のコレクターを初期化
        print("AIブログ用コレクターを初期化中...")
        collector = MultiSourceCollector("ai")
        
        # GitHubクエリの表示
        print(f"GitHubクエリ: {collector.github_query}")
        
        # フォーカス設定の表示
        ai_config = FOCUS_CONFIGS.get("ai", {})
        print(f"AI設定 - GitHubクエリ: {ai_config.get('github_query', 'N/A')}")
        print(f"AI設定 - しきい値: {ai_config.get('thresholds', {}).get('github', 'N/A')}")
        
        # GitHub APIの直接呼び出しで詳細分析
        print("\nGitHub APIの直接呼び出しで詳細分析...")
        
        # 現在のクエリでテスト
        query = collector.github_query
        url = "https://api.github.com/search/repositories"
        params = {
            "q": f"{query} created:>2025-04-01",
            "sort": "stars",
            "order": "desc",
            "per_page": 30  # さらに多くの結果を取得
        }
        
        print(f"クエリパラメータ: {params}")
        
        start_time = datetime.now()
        response = requests.get(url, params=params, timeout=15)
        end_time = datetime.now()
        
        api_call_time = (end_time - start_time).total_seconds()
        print(f"API呼び出し時間: {api_call_time:.2f}秒")
        print(f"ステータスコード: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            total_count = data.get("total_count", 0)
            items = data.get("items", [])
            
            print(f"総ヒット数: {total_count}")
            print(f"取得アイテム数: {len(items)}")
            
            # 収集されたアイテムの分析
            languages = {}
            stars = []
            
            print("\n取得されたリポジトリの詳細:")
            for i, repo in enumerate(items, 1):
                print(f"\n{i}. {repo.get('full_name', 'N/A')}")
                print(f"   説明: {repo.get('description', 'N/A')}")
                print(f"   スター数: {repo.get('stargazers_count', 0)}")
                print(f"   言語: {repo.get('language', 'Unknown')}")
                print(f"   作成日: {repo.get('created_at', 'N/A')}")
                print(f"   更新日: {repo.get('updated_at', 'N/A')}")
                
                # 言語の集計
                lang = repo.get('language', 'Unknown')
                languages[lang] = languages.get(lang, 0) + 1
                
                # スター数の集計
                stars.append(repo.get('stargazers_count', 0))
            
            # 統計情報の表示
            print(f"\n統計情報:")
            print(f"  言語の分布:")
            for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
                print(f"    {lang}: {count}")
            
            if stars:
                print(f"  スター数:")
                print(f"    平均: {sum(stars) / len(stars):.1f}")
                print(f"    最大: {max(stars)}")
                print(f"    最小: {min(stars)}")
            
            # 現在の実装との比較
            print(f"\n現在の実装との比較:")
            current_trends = collector.collect_github_trends(10)
            print(f"  現在の実装での収集数: {len(current_trends)}")
            
            # 結果をJSONファイルに保存
            output_file = "github_collection_detailed_analysis.json"
            analysis_result = {
                "query": query,
                "params": params,
                "total_count": total_count,
                "api_call_time": api_call_time,
                "items_count": len(items),
                "languages": languages,
                "stars": stars,
                "sample_items": items[:10]  # 最初の10件のみ保存
            }
            
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(analysis_result, f, ensure_ascii=False, indent=2)
            print(f"\n詳細分析結果をファイルに保存しました: {output_file}")
            
        else:
            print(f"API呼び出し失敗: {response.status_code} - {response.text}")
            return False
            
        return True
        
    except Exception as e:
        print(f"分析中にエラーが発生しました: {e}")
        return False

def test_improved_collection():
    """改善されたGitHub情報収集のテスト"""
    print("\n改善されたGitHub情報収集のテスト")
    print("=" * 30)
    
    try:
        # MultiSourceCollectorのインポート
        from src.collectors.multi_source_collector import MultiSourceCollector
        
        # AIブログ用のコレクターを初期化
        print("AIブログ用コレクターを初期化中...")
        collector = MultiSourceCollector("ai")
        
        # 現在のクエリの表示
        print(f"現在のGitHubクエリ: {collector.github_query}")
        
        # 改善されたクエリの提案
        improved_query = "machine learning OR artificial intelligence OR ChatGPT OR LLM OR Gemini OR Claude OR 'large language model' OR 'deep learning' OR 'neural network' OR 'transformer' OR 'generative AI' created:>2025-04-01"
        print(f"改善提案クエリ: {improved_query}")
        
        # 改善されたクエリでテスト
        url = "https://api.github.com/search/repositories"
        params = {
            "q": improved_query,
            "sort": "stars",
            "order": "desc",
            "per_page": 10
        }
        
        print(f"改善クエリのパラメータ: {params}")
        
        start_time = datetime.now()
        response = requests.get(url, params=params, timeout=15)
        end_time = datetime.now()
        
        api_call_time = (end_time - start_time).total_seconds()
        print(f"改善クエリAPI呼び出し時間: {api_call_time:.2f}秒")
        print(f"ステータスコード: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            total_count = data.get("total_count", 0)
            items = data.get("items", [])
            
            print(f"改善クエリの総ヒット数: {total_count}")
            print(f"改善クエリの取得アイテム数: {len(items)}")
            
            print("\n改善クエリで取得されたリポジトリ:")
            for i, repo in enumerate(items, 1):
                print(f"\n{i}. {repo.get('full_name', 'N/A')}")
                print(f"   説明: {repo.get('description', 'N/A')}")
                print(f"   スター数: {repo.get('stargazers_count', 0)}")
                print(f"   言語: {repo.get('language', 'Unknown')}")
                
        else:
            print(f"改善クエリAPI呼び出し失敗: {response.status_code} - {response.text}")
            
        return True
        
    except Exception as e:
        print(f"改善テスト中にエラーが発生しました: {e}")
        return False

if __name__ == "__main__":
    print(" GitHub情報収集詳細分析開始")
    print("=" * 50)
    
    success1 = analyze_github_collection()
    success2 = test_improved_collection()
    
    if success1 and success2:
        print("\n🎉 GitHub情報収集詳細分析成功")
    else:
        print("\n💥 GitHub情報収集詳細分析失敗")
    
    sys.exit(0 if (success1 and success2) else 1)