#!/usr/bin/env python3
"""
詳細情報付き有料コンテンツ生成テスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_detailed_premium_content():
    """詳細情報付き有料コンテンツ生成のテスト"""
    print("🧪 詳細情報付き有料コンテンツ生成テストを開始...")
    
    try:
        from src.flows.premium_content_flow import PremiumContentFlow
        
        # フローを初期化
        flow = PremiumContentFlow(provider="gemini", platform="note")
        
        # テスト用の詳細情報
        detailed_info = {
            'experience': """
3年間でブログ収益を月5万円から50万円に増加させました。
SNSフォロワーは0から1万人まで成長。
Google AdSense、アフィリエイト、有料note販売で複数収益源を構築。
""",
            'data': """
- ブログPV数: 月間50万PV達成
- 収益成長率: 年間300%増
- 記事執筆時間: 従来の8時間→2時間に短縮
- コンバージョン率: 3.2%（業界平均1.5%の2倍）
""",
            'method': """
独自開発した「3ステップコンテンツ戦略」:
1. ペルソナ設定の超具体化（年収、職業、悩みまで詳細設定）
2. 競合分析による差別化ポイントの発見
3. データ検証による継続的改善サイクル
""",
            'target_issues': """
- 記事を書いても読まれない
- 収益化の方法がわからない
- 継続的な成長ができない
- 競合との差別化ができない
"""
        }
        
        # トピック
        topic = "ブログで月50万円稼ぐ具体的な戦略"
        
        print(f"📝 トピック: {topic}")
        print("🏆 詳細情報:")
        print(f"  経験・実績: {len(detailed_info['experience'])}文字")
        print(f"  数値データ: {len(detailed_info['data'])}文字")
        print(f"  独自手法: {len(detailed_info['method'])}文字")
        print(f"  ターゲット課題: {len(detailed_info['target_issues'])}文字")
        
        # プロンプト生成テスト（実際の生成は時間がかかるのでプロンプトのみ）
        print("\n🔧 プロンプト生成テスト...")
        
        # ダミーの研究データ
        dummy_research_data = {
            'google_context': 'テスト用Google検索結果',
            'enhanced_google_results': [],
            'competitor_analysis': [],
            'trend_analysis': [],
            'content_gaps': [],
            'uniqueness_opportunities': ['独自の視点1', '独自の視点2'],
            'research_depth_score': 95
        }
        
        # プロンプト生成
        enhanced_prompt = flow._build_premium_prompt(topic, dummy_research_data, detailed_info)
        
        print("✅ プロンプト生成成功")
        
        # プロンプトに詳細情報が含まれているかチェック
        assert "経験・実績:" in enhanced_prompt, "経験・実績が含まれていません"
        assert "具体的な数値・データ:" in enhanced_prompt, "数値データが含まれていません"
        assert "独自の手法・ノウハウ:" in enhanced_prompt, "独自手法が含まれていません"
        assert "読者の具体的な課題:" in enhanced_prompt, "ターゲット課題が含まれていません"
        assert "詳細情報活用指示" in enhanced_prompt, "詳細情報活用指示が含まれていません"
        
        print("✅ プロンプト内容検証成功")
        
        # プロンプトの一部を表示
        print("\n📋 生成されたプロンプト（抜粋）:")
        lines = enhanced_prompt.split('\n')
        for i, line in enumerate(lines):
            if "【あなたの詳細情報】" in line:
                # 詳細情報部分を表示
                for j in range(i, min(i+15, len(lines))):
                    print(f"  {lines[j]}")
                break
        
        print("\n🎉 詳細情報付き有料コンテンツ生成テストが成功しました！")
        print("\n💡 期待される効果:")
        print("- より具体的で実体験に基づいた記事")
        print("- 数値データによる説得力の向上")
        print("- 独自手法による差別化")
        print("- ターゲット読者の課題に直結した内容")
        
        return True
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_detailed_premium_content()
    if success:
        print("\n✅ 詳細情報機能の実装が完了しました！")
        print("GUIで「💎 有料コンテンツ」を選択すると、詳細情報入力フィールドが表示されます。")
    else:
        print("\n❌ まだ問題があります。修正が必要です。")