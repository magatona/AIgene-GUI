# プロンプトパターンシステム ガイド

## 概要

記事生成プロンプトを複数のパターンから選択できるシステムを構築しました。
これにより、同じトピックでも異なるスタイルや構成の記事を生成できます。

## 利用可能なパターン

### 1. 標準パターン (STANDARD)
**説明**: バランスの取れた標準的な記事スタイル

- **トーン**: フレンドリーで親しみやすい、専門用語は分かりやすく説明
- **構成**: 導入 → 概要 → 詳細 → メリット・デメリット → まとめ
- **対象読者**: 一般読者、最新トレンドに興味がある人
- **最小文字数**: 3000文字
- **適用シーン**: 汎用的な記事、初めて扱うトピック

### 2. 詳細解説パターン (DETAILED)
**説明**: 技術的な詳細まで踏み込んだ深い解説

- **トーン**: 専門的だが分かりやすい、論理的で体系的
- **構成**: 背景 → 技術詳細 → 仕組み → 応用例 → 技術的考察 → まとめ
- **対象読者**: 技術に詳しい読者、深く理解したい人
- **最小文字数**: 4000文字
- **適用シーン**: 技術解説、専門的なトピック、エンジニア向け記事

### 3. カジュアルパターン (CASUAL)
**説明**: 親しみやすく軽快な語り口

- **トーン**: フランクで会話的、絵文字や口語表現を適度に使用
- **構成**: つかみ → 本題 → 体験談 → おすすめポイント → まとめ
- **対象読者**: 気軽に読みたい人、初心者
- **最小文字数**: 2500文字
- **適用シーン**: SNS向け、初心者向け、エンタメ要素が強い記事

### 4. プロフェッショナルパターン (PROFESSIONAL)
**説明**: ビジネス・企業向けのフォーマルな記事

- **トーン**: フォーマルで丁寧、客観的で信頼性重視
- **構成**: エグゼクティブサマリー → 背景 → 分析 → 提言 → 結論
- **対象読者**: ビジネスパーソン、意思決定者
- **最小文字数**: 3500文字
- **適用シーン**: 企業ブログ、ホワイトペーパー、ビジネス提案

### 5. ストーリーテリングパターン (STORYTELLING)
**説明**: 物語性のある引き込まれる記事

- **トーン**: ドラマチックで感情的、読者を引き込む
- **構成**: 導入（問題提起） → 展開（試行錯誤） → 転機 → 解決 → 教訓
- **対象読者**: ストーリーを楽しみたい人、共感を求める人
- **最小文字数**: 3000文字
- **適用シーン**: 体験談、ケーススタディ、感動的な記事

### 6. リスト形式パターン (LISTICLE)
**説明**: 「〇〇選」「〇〇のポイント」形式

- **トーン**: 簡潔で分かりやすい、要点を明確に
- **構成**: 導入 → リスト項目1 → リスト項目2 → ... → まとめ
- **対象読者**: 要点を素早く知りたい人、比較検討したい人
- **最小文字数**: 2500文字
- **適用シーン**: まとめ記事、ランキング、おすすめリスト

### 7. ハウツーパターン (HOWTO)
**説明**: 実践的な手順を詳しく解説

- **トーン**: 指導的で親切、ステップバイステップ
- **構成**: 準備 → 手順1 → 手順2 → ... → 確認 → トラブルシューティング → まとめ
- **対象読者**: 実際に試したい人、初心者
- **最小文字数**: 3000文字
- **適用シーン**: チュートリアル、使い方ガイド、設定手順

### 8. 比較・レビューパターン (COMPARISON)
**説明**: 複数の選択肢を比較・評価

- **トーン**: 客観的で公平、メリット・デメリットを明確に
- **構成**: 比較対象の紹介 → 比較軸の設定 → 詳細比較 → 総合評価 → 推奨
- **対象読者**: 購入・導入を検討している人、選択に迷っている人
- **最小文字数**: 3500文字
- **適用シーン**: 製品比較、サービス比較、選び方ガイド

## 使い方

### 基本的な使い方

```python
from src.prompts import PromptManager, PromptPattern

# PromptManagerを初期化
manager = PromptManager(blog_type="ai")

# プロンプトを構築
prompt = manager.build_prompt(
    topic="ChatGPTの最新機能と活用法",
    pattern=PromptPattern.HOWTO,
    context="2025年10月時点の最新情報",
    custom_instructions="初心者向けに分かりやすく"
)

# 生成されたプロンプトを記事生成器に渡す
# article = generator.generate_article(prompt)
```

### パターン一覧の取得

```python
manager = PromptManager(blog_type="ai")

# 利用可能なパターン一覧を取得
patterns = manager.list_patterns()

for config in patterns:
    print(f"{config.name}: {config.description}")
```

### ブログタイプ別の使用

```python
# AIブログ用
ai_manager = PromptManager(blog_type="ai")

# ゲーミングブログ用
gaming_manager = PromptManager(blog_type="gaming")

# note用
note_manager = PromptManager(blog_type="note")

# 有料コンテンツ用
premium_manager = PromptManager(blog_type="premium")
```

## 既存システムへの統合

### GeminiArticleGeneratorへの統合例

```python
from src.prompts import PromptManager, PromptPattern

class GeminiArticleGenerator:
    def __init__(self, blog_type: str = "ai"):
        # ... 既存の初期化コード ...
        self.prompt_manager = PromptManager(blog_type=blog_type)
    
    def generate_article(self, topic: str, pattern: PromptPattern = PromptPattern.STANDARD):
        """パターンを指定して記事生成"""
        # プロンプトマネージャーでプロンプトを構築
        prompt = self.prompt_manager.build_prompt(
            topic=topic,
            pattern=pattern
        )
        
        # 既存の生成ロジックを使用
        # ...
```

### GUIへの統合例

```python
# プロンプトパターン選択用のコンボボックスを追加
self.prompt_pattern_var = tk.StringVar(value="standard")
pattern_options = [
    "標準パターン",
    "詳細解説パターン",
    "カジュアルパターン",
    "ハウツーパターン",
    "比較・レビューパターン"
]

pattern_combo = ttk.Combobox(
    control_frame,
    textvariable=self.prompt_pattern_var,
    values=pattern_options,
    state="readonly"
)
```

## パターンのカスタマイズ

新しいパターンを追加する場合は、`src/prompts/prompt_manager.py`の`_initialize_patterns`メソッドに追加します：

```python
def _initialize_patterns(self):
    # ... 既存のパターン ...
    
    # 新しいパターンを追加
    self.patterns[PromptPattern.CUSTOM] = PromptConfig(
        pattern=PromptPattern.CUSTOM,
        name="カスタムパターン",
        description="独自のスタイル",
        tone="あなたの好みのトーン",
        structure="あなたの好みの構成",
        target_audience="ターゲット読者",
        word_count_min=3000,
        special_instructions="特別な指示"
    )
```

## パターン選択のガイドライン

### トピック別の推奨パターン

| トピックの種類 | 推奨パターン | 理由 |
|--------------|------------|------|
| 技術解説 | DETAILED | 詳細な技術情報が必要 |
| 使い方ガイド | HOWTO | ステップバイステップが効果的 |
| 製品比較 | COMPARISON | 客観的な比較が求められる |
| トレンド紹介 | STANDARD | バランスの取れた情報提供 |
| 体験談 | STORYTELLING | 感情移入しやすい |
| まとめ記事 | LISTICLE | 要点を素早く伝えられる |
| ビジネス提案 | PROFESSIONAL | 信頼性が重要 |
| 初心者向け | CASUAL | 親しみやすさが大切 |

### 読者層別の推奨パターン

| 読者層 | 推奨パターン |
|--------|------------|
| 一般読者 | STANDARD, CASUAL |
| 技術者 | DETAILED, PROFESSIONAL |
| 初心者 | CASUAL, HOWTO |
| ビジネスパーソン | PROFESSIONAL, COMPARISON |
| エンタメ志向 | STORYTELLING, LISTICLE |

## テスト

プロンプトパターンシステムのテストを実行：

```bash
python test_prompt_patterns.py
```

## まとめ

プロンプトパターンシステムにより、以下が可能になりました：

✅ **柔軟性**: 同じトピックでも異なるスタイルの記事を生成
✅ **拡張性**: 新しいパターンを簡単に追加可能
✅ **一貫性**: パターンごとに一貫した品質を保証
✅ **最適化**: ブログタイプ別に最適化されたプロンプト
✅ **保守性**: プロンプトを一元管理、メンテナンスが容易

今後は、このシステムを既存の記事生成フローに統合し、GUIからパターンを選択できるようにすることで、より多様な記事生成が可能になります。
