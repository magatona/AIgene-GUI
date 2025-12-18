#!/usr/bin/env python3
"""
プラットフォーム最適化機能の使用例

note、ココナラ、Brain向けの最適化機能の実践的な使用方法を示すサンプルコード。
"""

import os
import sys
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.platforms.platform_optimizer import PlatformOptimizer


def example_note_optimization():
    """note向け最適化の実践例"""
    print("📝 note向け最適化の実践例")
    print("="*50)
    
    # 実際のブログ記事コンテンツ例
    sample_content = """
# ChatGPTを使った効率的な記事作成術

最近、AI技術の進歩により、記事作成の効率化が注目されています。
特にChatGPTを活用することで、従来の半分以下の時間で高品質な記事を作成することが可能になりました。

## ChatGPTの基本的な使い方

### プロンプトの設計
効果的なプロンプトを作成するためには、以下の要素が重要です：

- 明確な指示
- 具体的な例
- 期待する出力形式の指定

### 記事構成の最適化
ChatGPTを使って記事を作成する際は、以下の手順で進めると効果的です：

1. 記事の目的と読者層の明確化
2. 見出し構成の作成
3. 各セクションの詳細化
4. 全体の流れの調整

## 実践的な活用事例

私が実際にChatGPTを使って記事作成を行った結果：

- 作成時間：従来の8時間 → 3時間に短縮
- 品質：読者からの反応が30%向上
- 効率：月間記事数が2倍に増加

## 注意点とコツ

### よくある失敗パターン
- プロンプトが曖昧すぎる
- 一度に長すぎる文章を生成しようとする
- ファクトチェックを怠る

### 成功のコツ
- 段階的にコンテンツを作成する
- 複数のバリエーションを生成して比較する
- 人間の視点での最終チェックを必ず行う

## まとめ

ChatGPTを活用した記事作成は、適切な使い方をマスターすれば大幅な効率化が可能です。
ただし、AI生成コンテンツの品質管理と事実確認は必須です。

今後もAI技術の進歩に合わせて、より効果的な活用方法を探求していきましょう。
"""
    
    optimizer = PlatformOptimizer()
    
    # note向け最適化実行
    result = optimizer.optimize_for_platform(
        platform="note",
        content=sample_content,
        title="ChatGPTを使った効率的な記事作成術",
        price=300
    )
    
    print(f"🎯 最適化結果:")
    print(f"  最適化スコア: {result.optimization_score}/100")
    print(f"  適用された最適化: {len(result.applied_optimizations)}件")
    
    print(f"\n📝 最適化されたタイトル:")
    print(f"  {result.optimized_content.title}")
    
    print(f"\n🏷️ 生成されたタグ:")
    print(f"  {', '.join(result.optimized_content.tags)}")
    
    print(f"\n📞 行動喚起:")
    print(f"  {result.optimized_content.call_to_action}")
    
    print(f"\n📊 note固有の特徴:")
    for key, value in result.optimized_content.platform_specific.items():
        print(f"  {key}: {value}")
    
    # エンゲージメント要素の確認
    if "スキ" in result.optimized_content.content:
        print(f"\n✅ エンゲージメント要素が追加されました")
    
    return result


def example_coconala_service_optimization():
    """ココナラ向けサービス最適化の実践例"""
    print("\n\n🛒 ココナラ向けサービス最適化の実践例")
    print("="*50)
    
    # サービス内容例
    service_content = """
# プロが教えるSEO対策完全マニュアル

Webサイトの検索順位を向上させるための実践的なSEO対策手法をお教えします。
10年以上のSEO経験を持つプロが、実際に効果のあった手法のみを厳選してお伝えします。

## 基本的なSEO対策

### キーワード選定
- 検索ボリュームの調査方法
- 競合分析のやり方
- ロングテールキーワードの活用法

### コンテンツ最適化
- タイトルタグの最適化
- メタディスクリプションの書き方
- 見出し構造の設計

## 高度なSEO戦略

### 内部リンク最適化
- 効果的な内部リンク構造
- アンカーテキストの最適化
- サイト全体の情報設計

### 外部対策
- 質の高い被リンク獲得方法
- ソーシャルシグナルの活用
- ローカルSEOの実践

## 実績と成果事例

私がこれまでに手がけたサイトの成果：

- ECサイト：検索流入3倍、売上2.5倍向上
- 企業サイト：主要キーワードで1位獲得
- ブログサイト：月間PV数10倍増加

## 提供内容

このサービスでは以下をお渡しします：

1. SEO対策完全マニュアル（PDF 50ページ）
2. キーワード選定シート（Excel）
3. SEOチェックリスト（PDF）
4. 実践事例集（PDF 20ページ）

## サポート内容

- 購入後1週間の質問対応
- 実践時のアドバイス
- 追加資料の提供（必要に応じて）
"""
    
    optimizer = PlatformOptimizer()
    
    # ココナラ向け最適化実行
    result = optimizer.optimize_for_platform(
        platform="coconala",
        content=service_content,
        title="プロが教えるSEO対策完全マニュアル",
        price=1500
    )
    
    print(f"🎯 サービス最適化結果:")
    print(f"  最適化スコア: {result.optimization_score}/100")
    print(f"  適用された最適化: {len(result.applied_optimizations)}件")
    
    print(f"\n📝 最適化されたサービスタイトル:")
    print(f"  {result.optimized_content.title}")
    
    print(f"\n🏷️ サービスタグ:")
    print(f"  {', '.join(result.optimized_content.tags)}")
    
    print(f"\n💰 価格表示:")
    price_lines = result.optimized_content.price_display.split('\n')[:5]
    for line in price_lines:
        if line.strip():
            print(f"  {line.strip()}")
    
    print(f"\n📊 ココナラ固有データ:")
    for key, value in result.optimized_content.platform_specific.items():
        if key == "service_benefits":
            print(f"  {key}: {len(value)}件のメリット")
        else:
            print(f"  {key}: {value}")
    
    # FAQ追加の確認
    if "よくある質問" in result.optimized_content.content:
        print(f"\n✅ FAQ セクションが追加されました")
    
    if "特典" in result.optimized_content.content:
        print(f"✅ 特典・付加価値セクションが追加されました")
    
    return result


def example_brain_content_optimization():
    """Brain向けコンテンツ最適化の実践例"""
    print("\n\n🧠 Brain向けコンテンツ最適化の実践例")
    print("="*50)
    
    # Brain向けコンテンツ例
    brain_content = """
# 【秘密公開】Twitterで月100万円稼ぐ完全攻略法

一般には公開されていない、Twitterマネタイズの裏技を全て公開します。
私が実際に月100万円を達成した具体的な手法を、ステップバイステップで解説します。

## Twitter攻略の基本戦略

### アカウント設計
- プロフィール最適化の秘訣
- フォロワーが増えるアイコン・ヘッダーの作り方
- バイオ文の黄金パターン

### コンテンツ戦略
- バズるツイートの法則
- エンゲージメント率を高める投稿時間
- リツイートされやすい文章構造

## 収益化の具体的手法

### アフィリエイト戦略
- 高単価案件の見つけ方
- 自然な紹介方法のテクニック
- 成約率を高める導線設計

### 独自商品販売
- 情報商材の作成方法
- 価格設定の戦略
- セールスライティングの実践

## 実績公開

私の実際の収益データ：

- 1ヶ月目：5万円
- 3ヶ月目：30万円
- 6ヶ月目：80万円
- 12ヶ月目：100万円達成

## 高度なマネタイズ戦略

### インフルエンサーマーケティング
- 企業案件の獲得方法
- 単価交渉のテクニック
- 長期契約を結ぶコツ

### コミュニティ運営
- 有料コミュニティの作り方
- 継続率を高める運営方法
- 月額課金システムの構築

## 失敗パターンと対策

多くの人が陥りがちな失敗パターンと、その対策方法を詳しく解説します。

### よくある失敗
- フォロワー数だけを追求する
- 商品紹介が露骨すぎる
- 継続性がない

### 成功のコツ
- 価値提供を最優先にする
- 長期的な関係構築を重視する
- データ分析に基づく改善を継続する

## 実践ロードマップ

この教材の内容を実践するための、具体的なロードマップをお示しします。

### 第1段階（1-3ヶ月）
- アカウント基盤の構築
- フォロワー1000人達成
- 初回収益化

### 第2段階（4-6ヶ月）
- コンテンツ品質の向上
- フォロワー5000人達成
- 月収10万円達成

### 第3段階（7-12ヶ月）
- 影響力の拡大
- フォロワー1万人達成
- 月収50万円以上達成
"""
    
    optimizer = PlatformOptimizer()
    
    # Brain向け最適化実行
    result = optimizer.optimize_for_platform(
        platform="brain",
        content=brain_content,
        title="Twitterで月100万円稼ぐ完全攻略法",
        price=2980
    )
    
    print(f"🎯 Brain最適化結果:")
    print(f"  最適化スコア: {result.optimization_score}/100")
    print(f"  適用された最適化: {len(result.applied_optimizations)}件")
    
    print(f"\n📝 最適化されたタイトル:")
    print(f"  {result.optimized_content.title}")
    
    print(f"\n🏷️ Brainタグ:")
    print(f"  {', '.join(result.optimized_content.tags)}")
    
    print(f"\n📊 Brain固有データ:")
    for key, value in result.optimized_content.platform_specific.items():
        print(f"  {key}: {value}")
    
    # 有料部分区切りの確認
    if "有料部分" in result.optimized_content.content:
        print(f"\n✅ 有料部分の区切りが追加されました")
    
    # 章立て構造の確認
    chapter_count = result.optimized_content.platform_specific.get("chapter_count", 0)
    if chapter_count > 0:
        print(f"✅ {chapter_count}章の構造に最適化されました")
    
    return result


def example_multi_platform_comparison():
    """複数プラットフォーム比較の実践例"""
    print("\n\n🌐 複数プラットフォーム比較の実践例")
    print("="*50)
    
    # 共通コンテンツ
    common_content = """
# 在宅ワークで月30万円稼ぐ実践ガイド

コロナ禍をきっかけに在宅ワークが普及し、多くの人が副業や独立を考えるようになりました。
本ガイドでは、実際に在宅ワークで月30万円を稼ぐための具体的な方法をお教えします。

## 在宅ワークの種類と特徴

### Webライティング
- 案件の豊富さ
- 初心者でも始めやすい
- スキルアップで単価向上が可能

### プログラミング
- 高単価案件が多い
- 継続案件を獲得しやすい
- 技術力に応じて収入アップ

### デザイン・動画編集
- クリエイティブな仕事
- ポートフォリオが重要
- トレンドに敏感である必要

## 収益化までのロードマップ

### ステップ1：スキル習得（1-3ヶ月）
- 基礎知識の学習
- 実践的な練習
- ポートフォリオ作成

### ステップ2：案件獲得（4-6ヶ月）
- プロフィール最適化
- 提案文の改善
- 実績作り

### ステップ3：収入拡大（7-12ヶ月）
- 単価交渉
- 継続案件の獲得
- 複数収入源の確立

## 実践事例

私が実際に指導したクライアントの成果：

- Aさん（主婦）：ライティングで月25万円達成
- Bさん（会社員）：プログラミング副業で月40万円
- Cさん（学生）：デザインで月15万円

## 成功のポイント

### マインドセット
- 継続的な学習姿勢
- 品質への妥協なし
- 長期的な視点

### 実践的なコツ
- 時間管理の徹底
- クライアントとの良好な関係構築
- 常に市場価値を意識した行動

## 注意点と対策

在宅ワークで失敗しがちなパターンと、その対策方法を解説します。

### よくある失敗
- 低単価案件ばかり受注する
- スキルアップを怠る
- 健康管理を疎かにする

### 成功への対策
- 段階的な単価アップ戦略
- 定期的なスキル向上
- ワークライフバランスの維持
"""
    
    common_title = "在宅ワークで月30万円稼ぐ実践ガイド"
    common_price = 800
    
    optimizer = PlatformOptimizer()
    
    # 全プラットフォーム向け最適化
    results = optimizer.optimize_for_all_platforms(
        content=common_content,
        title=common_title,
        price=common_price
    )
    
    print(f"📊 プラットフォーム比較結果:")
    
    # 最適化スコア比較
    print(f"\n🏆 最適化スコア:")
    for platform, result in sorted(results.items(), key=lambda x: x[1].optimization_score, reverse=True):
        print(f"  {platform.upper()}: {result.optimization_score}/100点")
    
    # タイトル比較
    print(f"\n📝 プラットフォーム別タイトル:")
    for platform, result in results.items():
        print(f"  {platform}: {result.optimized_content.title}")
    
    # 特徴的な最適化比較
    print(f"\n🔧 プラットフォーム別特徴:")
    for platform, result in results.items():
        features = []
        content = result.optimized_content.content
        
        if platform == "note":
            if "スキ" in content:
                features.append("エンゲージメント促進")
            if "フォロー" in content:
                features.append("フォロワー獲得")
        elif platform == "coconala":
            if "FAQ" in content:
                features.append("FAQ追加")
            if "特典" in content:
                features.append("特典・付加価値")
        elif platform == "brain":
            if "有料部分" in content:
                features.append("有料区切り")
            if "第" in content and "章" in content:
                features.append("章立て構造")
        
        if features:
            print(f"  {platform}: {', '.join(features)}")
    
    # 推奨事項の比較
    print(f"\n💡 プラットフォーム別推奨事項:")
    for platform, result in results.items():
        if result.recommendations:
            print(f"  {platform}: {len(result.recommendations)}件の推奨事項")
            for rec in result.recommendations[:2]:  # 上位2件のみ表示
                print(f"    • {rec}")
    
    # レポート出力
    output_dir = "examples/output"
    os.makedirs(output_dir, exist_ok=True)
    
    report_path = os.path.join(output_dir, f"platform_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    optimizer.export_optimization_report(results, report_path)
    
    print(f"\n📄 詳細比較レポート: {report_path}")
    
    return results


def example_optimization_workflow():
    """最適化ワークフローの実践例"""
    print("\n\n⚙️ 最適化ワークフローの実践例")
    print("="*50)
    
    # ワークフロー例：記事作成から各プラットフォーム配信まで
    base_content = """
# フリーランスエンジニアとして成功する5つの秘訣

フリーランスエンジニアとして独立を考えている方、または既に独立したけれど思うような成果が出ていない方へ。
10年以上のフリーランス経験を持つ私が、成功のための実践的な秘訣をお教えします。

## 秘訣1：専門分野の確立

### なぜ専門分野が重要なのか
- 高単価案件を獲得しやすい
- クライアントからの信頼を得やすい
- 継続的な案件受注につながる

### 専門分野の選び方
- 市場需要の高い技術を選ぶ
- 自分の興味・適性を考慮する
- 将来性のある分野を見極める

## 秘訣2：営業力の強化

### 効果的な営業方法
- ポートフォリオの充実
- 実績の見せ方
- 提案書の書き方

### 継続案件の獲得
- クライアントとの関係構築
- 期待値の管理
- 付加価値の提供

## 秘訣3：価格設定戦略

### 適正価格の設定方法
- 市場相場の調査
- 自分のスキルレベルの客観視
- 段階的な単価アップ戦略

### 価格交渉のテクニック
- 価値の明確化
- 交渉タイミングの見極め
- Win-Winの関係構築

## 秘訣4：時間管理とワークライフバランス

### 効率的な時間管理
- タスクの優先順位付け
- 集中時間の確保
- 無駄な作業の排除

### 健康管理の重要性
- 定期的な運動
- 適切な休息
- ストレス管理

## 秘訣5：継続的なスキルアップ

### 学習計画の立て方
- 市場トレンドの把握
- 体系的な学習アプローチ
- 実践を通じた習得

### ネットワーキング
- 同業者との交流
- 勉強会・セミナーへの参加
- オンラインコミュニティの活用

## まとめ

フリーランスエンジニアとして成功するためには、技術力だけでなく、ビジネススキルも重要です。
これらの秘訣を実践することで、安定した収入と充実したフリーランスライフを実現できるでしょう。
"""
    
    optimizer = PlatformOptimizer()
    
    print("📝 ステップ1: 基本コンテンツの準備")
    print(f"  文字数: {len(base_content)}文字")
    print(f"  基本タイトル: フリーランスエンジニアとして成功する5つの秘訣")
    
    print("\n🔧 ステップ2: 各プラットフォーム向け最適化")
    
    platforms = ["note", "coconala", "brain"]
    optimized_results = {}
    
    for platform in platforms:
        print(f"\n  {platform.upper()}向け最適化中...")
        
        result = optimizer.optimize_for_platform(
            platform=platform,
            content=base_content,
            title="フリーランスエンジニアとして成功する5つの秘訣",
            price=1200
        )
        
        optimized_results[platform] = result
        
        print(f"    ✅ 完了 - スコア: {result.optimization_score}/100")
        print(f"    📝 最適化タイトル: {result.optimized_content.title}")
        print(f"    🔧 適用最適化: {len(result.applied_optimizations)}件")
    
    print("\n📊 ステップ3: 最適化結果の比較")
    
    # 最も効果的なプラットフォームの特定
    best_platform = max(optimized_results.items(), key=lambda x: x[1].optimization_score)
    print(f"  🏆 最高スコア: {best_platform[0]} ({best_platform[1].optimization_score}/100)")
    
    # 各プラットフォームの特徴
    print(f"\n🎯 ステップ4: プラットフォーム別配信戦略")
    for platform, result in optimized_results.items():
        print(f"\n  {platform.upper()}:")
        print(f"    推奨価格: {result.optimized_content.price_display.split('円')[0].split(':')[-1].strip() if result.optimized_content.price_display else '設定なし'}円")
        print(f"    主要タグ: {', '.join(result.optimized_content.tags[:3])}")
        print(f"    CTA: {result.optimized_content.call_to_action[:50]}...")
    
    print(f"\n✅ ワークフロー完了！各プラットフォームに最適化されたコンテンツが準備できました。")
    
    return optimized_results


if __name__ == "__main__":
    print("🚀 プラットフォーム最適化機能の実践例")
    print("="*60)
    
    try:
        # 各プラットフォーム向け最適化例
        note_result = example_note_optimization()
        coconala_result = example_coconala_service_optimization()
        brain_result = example_brain_content_optimization()
        
        # 複数プラットフォーム比較
        comparison_results = example_multi_platform_comparison()
        
        # 最適化ワークフロー
        workflow_results = example_optimization_workflow()
        
        print("\n" + "="*60)
        print("✅ すべての実践例が正常に完了しました！")
        print("="*60)
        
        print("\n💡 プラットフォーム最適化機能の特徴:")
        print("• note: エンゲージメント重視のMarkdown最適化")
        print("• ココナラ: サービス販売に特化したFAQ・特典追加")
        print("• Brain: 有料コンテンツ向け章立て・区切り構造")
        
        print("\n🎯 実用的な活用シーン:")
        print("• 同一コンテンツの複数プラットフォーム展開")
        print("• プラットフォーム特性に合わせた収益最大化")
        print("• 効率的なコンテンツマーケティング戦略")
        
        print("\n📈 期待される効果:")
        print("• プラットフォーム別最適化による売上向上")
        print("• 読者エンゲージメントの改善")
        print("• コンテンツ制作効率の大幅向上")
        
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()