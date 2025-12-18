# 図解生成機能

## 概要

記事生成後に別のAIが記事を分析し、適切な位置にMermaid図解を挿入する機能です。

## 特徴

- ✅ **記事生成とは独立**: メイン記事生成AIとは別のAIが図解を担当
- ✅ **適切な判定**: 図解が必要な記事のみに図解を追加
- ✅ **正確な挿入**: 記事の構造を分析して最適な位置に挿入
- ✅ **品質保証**: Mermaidコードの構文検証を実施

## 設定方法

### 環境変数

```bash
# 図解生成を有効にする
ENABLE_DIAGRAM_GENERATION=true

# 無効にする場合（デフォルト）
ENABLE_DIAGRAM_GENERATION=false
```

### 対象記事の判定基準

以下のキーワードが含まれる記事に図解を追加：
- 手順、ステップ、プロセス、フロー、流れ
- 比較、違い、関係、構造、アーキテクチャ
- 仕組み、メカニズム、システム、モデル
- 分類、種類、タイプ、カテゴリ

## 生成される図解の種類

1. **フローチャート**: プロセスや手順を表現
2. **マインドマップ**: 概念の関係性を表現
3. **シーケンス図**: 時系列の処理を表現

## 使用方法

### 自動実行（推奨）

```bash
# 図解生成を有効にして記事生成
ENABLE_DIAGRAM_GENERATION=true python run_multi_source_wordpress_flow.py
```

### 手動テスト

```python
from src.generators.diagram_generator import DiagramGenerator

generator = DiagramGenerator()
diagrams = generator.generate_diagrams_for_article(
    "AIシステムの構築手順", 
    article_content
)
```

## 出力例

```markdown
### AIシステム開発フロー

この図は、AIシステム開発の基本的な流れを示しています。

```mermaid
flowchart TD
    A[要件定義] --> B[データ収集]
    B --> C[前処理]
    C --> D[モデル訓練]
    D --> E[評価]
    E --> F[デプロイ]
```
```

## トラブルシューティング

### 図解が生成されない場合

1. `ENABLE_DIAGRAM_GENERATION=true` が設定されているか確認
2. `GEMINI_API_KEY` が正しく設定されているか確認
3. 記事内容に図解対象キーワードが含まれているか確認

### 図解の品質が低い場合

- 記事の内容をより具体的で構造化された内容にする
- 手順やプロセスを明確に記述する

## ログ出力例

```
INFO - 🎨 記事に適した図解を生成中...
INFO - 🎨 gemini-2.5-proで図解を生成中...
INFO - ✅ 2個の図解を生成しました
INFO - ✅ 2個の図解を記事に追加しました
```