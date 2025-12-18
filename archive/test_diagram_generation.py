#!/usr/bin/env python3
"""
図解生成機能のテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_diagram_generation():
    """図解生成機能のテスト"""
    print("=== 図解生成機能テスト ===\n")
    
    # テスト用記事
    test_article_title = "AIシステム開発の完全ガイド：企画から運用まで"
    test_article_content = """
# AIシステム開発の完全ガイド：企画から運用まで

## はじめに

AIシステムの開発は複雑なプロセスですが、適切な手順を踏むことで成功率を大幅に向上させることができます。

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

## データ処理の流れ

データ処理は特に重要な工程で、以下の段階を経ます：

- 生データの収集
- データ品質の確認
- 欠損値の処理
- 正規化・標準化
- 特徴量エンジニアリング

## モデルの種類と選択基準

用途に応じて異なるモデルを選択する必要があります：

- **分類問題**: ロジスティック回帰、決定木、ランダムフォレスト
- **回帰問題**: 線形回帰、サポートベクター回帰
- **深層学習**: CNN、RNN、Transformer

## まとめ

適切な手順とツールを使用することで、効率的なAIシステム開発が可能になります。
"""
    
    try:
        from src.generators.diagram_generator import DiagramGenerator
        
        print("図解生成器を初期化中...")
        generator = DiagramGenerator()
        
        print("記事を分析して図解を生成中...")
        diagrams = generator.generate_diagrams_for_article(
            test_article_title, 
            test_article_content, 
            max_diagrams=2
        )
        
        if diagrams:
            print(f"\n✅ {len(diagrams)}個の図解が生成されました：\n")
            
            for i, diagram in enumerate(diagrams, 1):
                print(f"【図解 {i}】")
                print(f"タイトル: {diagram.title}")
                print(f"タイプ: {diagram.diagram_type}")
                print(f"説明: {diagram.description}")
                print(f"挿入位置: {diagram.insert_position}行目")
                print(f"Mermaidコード:")
                print(diagram.mermaid_code)
                print("-" * 50)
            
            # 記事に図解を挿入
            print("\n記事に図解を挿入中...")
            enhanced_article = generator.insert_diagrams_into_article(test_article_content, diagrams)
            
            print("\n✅ 図解挿入完了！")
            print("\n【拡張された記事の一部】")
            print(enhanced_article[:1000] + "..." if len(enhanced_article) > 1000 else enhanced_article)
            
        else:
            print("❌ 図解が生成されませんでした")
            
    except ImportError as e:
        print(f"❌ インポートエラー: {e}")
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")

if __name__ == "__main__":
    test_diagram_generation()