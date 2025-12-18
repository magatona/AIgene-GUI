#!/usr/bin/env python3
"""
改善されたファクトチェッカーのテスト
"""

import os
import sys
import logging
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(str(Path(__file__).parent))

from src.validators.fact_checker import FactChecker

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_fact_checker_with_various_claims():
    """様々な種類の主張でファクトチェックをテスト"""
    
    print("=" * 80)
    print("改善されたファクトチェッカーのテスト")
    print("=" * 80)
    
    test_cases = [
        {
            "name": "テスト1: 明確な事実を含む記事",
            "title": "2025年のAI技術動向",
            "content": """
# 2025年のAI技術動向

## はじめに
AI技術は急速に進化しています。

## 主要な動向
- GPT-5は2024年12月にリリースされました
- Claude 4.5は最大200Kトークンのコンテキストウィンドウを持ちます
- Gemini 2.5 Proは高速な処理が特徴です

## まとめ
AI技術の進化は続いています。
"""
        },
        {
            "name": "テスト2: 主観的な意見が中心の記事",
            "content": """
# おすすめのAIツール

## はじめに
AIツールは非常に便利です。

## おすすめポイント
- 使いやすいインターフェース
- 高速な処理速度
- 多くのユーザーに支持されています

## まとめ
ぜひ試してみてください。
"""
        },
        {
            "name": "テスト3: 推測表現が多い記事",
            "title": "AI技術の未来",
            "content": """
# AI技術の未来

## はじめに
AI技術は今後さらに発展すると考えられます。

## 予測
- より高度な自然言語処理が可能になると予想されます
- 一般的に、AI技術は様々な分野で活用されると言われています
- レビューによれば、ユーザーの満足度は高いようです

## まとめ
今後の発展が期待されます。
"""
        },
        {
            "name": "テスト4: 混在した記事",
            "title": "最新のスマートフォン",
            "content": """
# 最新のスマートフォン

## スペック
- iPhone 15 Proは6.1インチのディスプレイを搭載しています
- バッテリー容量は3,200mAhです
- 非常に使いやすいと評判です

## 価格
- 価格は159,800円からとなっています
- コストパフォーマンスに優れていると言われています

## まとめ
おすすめのスマートフォンです。
"""
        }
    ]
    
    try:
        checker = FactChecker()
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{'=' * 80}")
            print(f"{test_case['name']}")
            print(f"{'=' * 80}")
            
            title = test_case.get('title', 'テスト記事')
            content = test_case['content']
            
            print(f"\n📄 元の記事:")
            print(content[:300] + "..." if len(content) > 300 else content)
            
            print(f"\n🔍 ファクトチェック実行中...")
            corrected_content, result = checker.check_and_correct_facts(title, content)
            
            print(f"\n📊 結果:")
            print(f"  - チェック実施: {result.get('checked', False)}")
            print(f"  - 主張数: {result.get('claims', 0)}")
            print(f"  - 検証済み: {result.get('verified', 0)}")
            print(f"  - 修正数: {result.get('corrections', 0)}")
            
            if result.get('corrections', 0) > 0:
                print(f"\n✏️ 修正後の記事:")
                print(corrected_content[:500] + "..." if len(corrected_content) > 500 else corrected_content)
            else:
                print(f"\n✅ 修正不要でした")
            
            print(f"\n{'=' * 80}")
        
        print(f"\n✅ 全テスト完了")
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()


def test_claim_extraction():
    """主張抽出のテスト"""
    
    print("\n" + "=" * 80)
    print("主張抽出のテスト")
    print("=" * 80)
    
    test_content = """
# テスト記事

## 事実
- GPT-5は2024年12月にリリースされました
- 価格は月額20ドルです

## 意見
- 非常に便利なツールです
- おすすめです

## 推測
- 今後さらに発展すると考えられます
- 一般的に評価が高いと言われています
"""
    
    try:
        checker = FactChecker()
        claims = checker._extract_key_claims(test_content)
        
        print(f"\n抽出された主張: {len(claims)}個")
        for i, claim in enumerate(claims, 1):
            print(f"  {i}. {claim['text']}")
        
        print(f"\n✅ 主張抽出テスト完了")
        print(f"\n期待される結果:")
        print(f"  - 事実のみが抽出される（意見や推測は除外）")
        print(f"  - 最大3個まで")
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")


if __name__ == "__main__":
    print("\n🧪 改善されたファクトチェッカーのテストを開始します\n")
    
    # APIキーの確認
    anthropic_key = os.getenv('ANTHROPIC_API_KEY') or os.getenv('CLAUDE4_API_KEY') or os.getenv('CLAUDE_API_KEY')
    perplexity_key = os.getenv('PERPLEXITY_API_KEY')
    
    if not anthropic_key:
        print("⚠️ 警告: ANTHROPIC_API_KEY が設定されていません")
        print("   ファクトチェック機能は動作しません")
        sys.exit(1)
    
    if not perplexity_key:
        print("⚠️ 警告: PERPLEXITY_API_KEY が設定されていません")
        print("   Web検索機能が制限されます")
    
    print("✅ APIキーが設定されています\n")
    
    # テスト実行
    test_claim_extraction()
    test_fact_checker_with_various_claims()
    
    print("\n" + "=" * 80)
    print("全テスト完了")
    print("=" * 80)
