#!/usr/bin/env python3
"""
図解生成機能のWordPress投稿テスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 図解生成を有効化
os.environ['ENABLE_DIAGRAM_GENERATION'] = 'true'

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from src.publishers.wordpress_publisher import WordPressMetadata

def test_diagram_wordpress_post():
    """図解付き記事をWordPressに投稿するテスト"""
    print("=== 図解生成 → WordPress投稿テスト ===\n")
    
    try:
        # テスト用記事
        test_title = "AIシステム開発の完全ガイド：企画から運用まで【図解テスト】"
        test_content = """# AIシステム開発の完全ガイド：企画から運用まで

## はじめに

AIシステムの開発は複雑なプロセスですが、適切な手順を踏むことで成功率を大幅に向上させることができます。本記事では、企画から運用までの全工程を詳しく解説します。

## 開発プロセスの概要

AIシステム開発は以下のステップで進行します：

1. **要件定義**: ビジネス課題の明確化
2. **データ収集**: 学習用データの準備
3. **前処理**: データクリーニングと変換
4. **モデル選択**: 適切なアルゴリズムの選定
5. **訓練**: モデルの学習実行
6. **評価**: 性能測定と検証
7. **デプロイ**: 本番環境への展開
8. **監視**: 継続的な性能モニタリング

各ステップは相互に関連しており、特にデプロイ後の監視から得られるフィードバックを次の要件定義に活かすことで、継続的な改善サイクル（MLOps）を実現できます。

## データ処理の流れ

データ処理は特に重要な工程で、以下の段階を経ます：

- **生データの収集**: 様々なソースからデータを集める
- **データ品質の確認**: 欠損値や異常値をチェック
- **欠損値の処理**: 補完または削除を判断
- **正規化・標準化**: スケールを統一
- **特徴量エンジニアリング**: モデルに適した形式に変換

この一連の処理により、生データが学習可能な高品質なデータセットに変換されます。

## モデルの選択基準

用途に応じて適切なモデルを選択することが重要です：

### 分類問題
- ロジスティック回帰
- 決定木
- ランダムフォレスト
- ニューラルネットワーク

### 回帰問題
- 線形回帰
- サポートベクター回帰
- 勾配ブースティング

## 実践的なヒント

実際の開発では、以下のポイントに注意しましょう：

- データの質が最も重要
- 小さく始めて段階的に拡大
- 継続的な監視と改善
- チーム間のコミュニケーション

## まとめ

AIシステム開発は体系的なアプローチが成功の鍵です。本記事で紹介した手順を参考に、効率的な開発を進めてください。
"""
        
        print("1. フローを初期化中...")
        flow = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
        
        print("\n2. 図解を生成中...")
        enhanced_content = flow._add_diagrams_if_enabled(test_title, test_content)
        
        if enhanced_content != test_content:
            print("✅ 図解が記事に追加されました")
            diagram_count = enhanced_content.count("```mermaid")
            print(f"   追加された図解数: {diagram_count}個")
        else:
            print("⚠️ 図解は追加されませんでした")
        
        print("\n3. WordPressに投稿中...")
        
        metadata = WordPressMetadata(
            title=test_title,
            slug="ai-system-development-guide-diagram-test",
            meta_description="AIシステム開発の企画から運用までを図解付きで詳しく解説。要件定義、データ処理、モデル選択など全工程を網羅した完全ガイド。",
            tags=["AI", "システム開発", "機械学習", "MLOps"],
            categories=["AI・テック"]
        )
        
        post_result = flow.wordpress_publisher.publish_with_metadata(
            content_markdown=enhanced_content,
            metadata=metadata,
            status='draft'
        )
        
        if post_result and 'id' in post_result:
            flow.last_post_id = post_result['id']
            print(f"\n✅ WordPress投稿成功！")
            print(f"   Post ID: {post_result['id']}")
            print(f"   タイトル: {test_title}")
            print(f"   ステータス: draft")
            
            # WordPress編集URLを表示
            wp_url = flow.wordpress_config.url.rstrip('/')
            edit_url = f"{wp_url}/wp-admin/post.php?post={post_result['id']}&action=edit"
            print(f"\n📝 WordPress編集画面:")
            print(f"   {edit_url}")
            
        else:
            print("\n❌ WordPress投稿に失敗しました")
            
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_diagram_wordpress_post()
