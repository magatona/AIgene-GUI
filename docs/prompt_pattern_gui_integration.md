# プロンプトパターンGUI統合ガイド

## 概要

GUIにプロンプトパターン選択機能を追加し、プリセット機能を削除しました。
これにより、記事生成時に9種類のプロンプトパターンから選択できるようになります。

## 変更内容

### 1. プリセット機能の削除

#### Before
```python
# プリセットトピック
preset_frame = ttk.Frame(control_frame)
preset_frame.grid(row=6, column=0, sticky="ew", pady=(0, 15))

ttk.Label(preset_frame, text="プリセット:").grid(row=0, column=0, sticky="w")

presets = [
    "AIで写真を魔法のように変身させる方法",
    "スマホで簡単！AIが作る面白い動画", 
    # ...
]

self.preset_var = tk.StringVar()
preset_combo = ttk.Combobox(preset_frame, textvariable=self.preset_var, values=presets, width=25)
preset_combo.bind('<<ComboboxSelected>>', self.on_preset_selected)
```

#### After
削除されました。

**理由**: 
- プリセットトピックは限定的で柔軟性に欠ける
- ユーザーが自由にトピックを入力する方が実用的
- プロンプトパターン選択の方が価値が高い

### 2. プロンプトパターン選択機能の追加

#### 新しいUI要素

```python
# プロンプトパターン選択
pattern_frame = ttk.LabelFrame(control_frame, text="🎯 プロンプトパターン", padding="5")
pattern_frame.grid(row=6, column=0, sticky="ew", pady=(0, 15))

ttk.Label(pattern_frame, text="記事生成スタイル:", font=('Arial', 9, 'bold')).grid(row=0, column=0, sticky="w", pady=(0, 3))

self.prompt_pattern_var = tk.StringVar(value="標準パターン")
pattern_options = [
    "標準パターン",
    "心理学活用パターン",
    "詳細解説パターン",
    "カジュアルパターン",
    "プロフェッショナルパターン",
    "ストーリーテリングパターン",
    "リスト形式パターン",
    "ハウツーパターン",
    "比較・レビューパターン"
]

pattern_combo = ttk.Combobox(pattern_frame, textvariable=self.prompt_pattern_var, 
                            values=pattern_options, width=32, state="readonly")
pattern_combo.grid(row=1, column=0, sticky="ew", pady=(0, 5))

# パターン説明ラベル
self.pattern_description = ttk.Label(pattern_frame, 
                                    text="バランスの取れた標準的な記事スタイル", 
                                    font=('Arial', 8), foreground='#666', wraplength=300)
self.pattern_description.grid(row=2, column=0, sticky="w", pady=(0, 5))

# パターン変更時に説明を更新
pattern_combo.bind('<<ComboboxSelected>>', self.on_pattern_selected)

# ヒントラベル
ttk.Label(pattern_frame, text="💡 心理学活用パターンはAI/ゲーム/note別に最適化されています", 
         font=('Arial', 7), foreground='#007bff', wraplength=300).grid(row=3, column=0, sticky="w")
```

### 3. パターン選択時の動作

```python
def on_pattern_selected(self, event):
    """プロンプトパターン選択時"""
    pattern_descriptions = {
        "標準パターン": "バランスの取れた標準的な記事スタイル",
        "心理学活用パターン": "心理学・認知科学のテクニックで読者を引き込む（AI/ゲーム/note別最適化）",
        "詳細解説パターン": "技術的な詳細まで踏み込んだ深い解説",
        "カジュアルパターン": "親しみやすく軽快な語り口",
        "プロフェッショナルパターン": "ビジネス・企業向けのフォーマルな記事",
        "ストーリーテリングパターン": "物語性のある引き込まれる記事",
        "リスト形式パターン": "「〇〇選」「〇〇のポイント」形式",
        "ハウツーパターン": "実践的な手順を詳しく解説",
        "比較・レビューパターン": "複数の選択肢を比較・評価"
    }
    
    selected = self.prompt_pattern_var.get()
    description = pattern_descriptions.get(selected, "")
    self.pattern_description.config(text=description)
```

### 4. 記事生成時のログ出力

```python
# プロンプトパターンを取得
selected_pattern = self.prompt_pattern_var.get()
self.root.after(0, lambda: self.log_message(f"🎯 プロンプトパターン: {selected_pattern}"))
```

## 利用可能なパターン

### 1. 標準パターン（デフォルト）
- **説明**: バランスの取れた標準的な記事スタイル
- **用途**: 汎用的な記事、初めて扱うトピック
- **特徴**: 正確性と読みやすさのバランス

### 2. 心理学活用パターン ⭐ おすすめ
- **説明**: 心理学・認知科学のテクニックで読者を引き込む
- **用途**: 読者を強く引き込みたい記事
- **特徴**: 
  - AIブログ: 新近性効果、権威性、社会的証明
  - ゲーミングブログ: 達成欲求、競争心、損失回避
  - note: 共感、信頼、自己開示

### 3. 詳細解説パターン
- **説明**: 技術的な詳細まで踏み込んだ深い解説
- **用途**: 技術解説、専門的なトピック
- **特徴**: 4000文字以上、論理的で体系的

### 4. カジュアルパターン
- **説明**: 親しみやすく軽快な語り口
- **用途**: SNS向け、初心者向け
- **特徴**: フランクで会話的、2500文字以上

### 5. プロフェッショナルパターン
- **説明**: ビジネス・企業向けのフォーマルな記事
- **用途**: 企業ブログ、ビジネス提案
- **特徴**: フォーマルで丁寧、客観的

### 6. ストーリーテリングパターン
- **説明**: 物語性のある引き込まれる記事
- **用途**: 体験談、ケーススタディ
- **特徴**: ドラマチックで感情的

### 7. リスト形式パターン
- **説明**: 「〇〇選」「〇〇のポイント」形式
- **用途**: まとめ記事、ランキング
- **特徴**: 簡潔で分かりやすい

### 8. ハウツーパターン
- **説明**: 実践的な手順を詳しく解説
- **用途**: チュートリアル、使い方ガイド
- **特徴**: ステップバイステップ

### 9. 比較・レビューパターン
- **説明**: 複数の選択肢を比較・評価
- **用途**: 製品比較、サービス比較
- **特徴**: 客観的で公平、3500文字以上

## 使い方

### 基本的な使い方

1. **トピックを入力**
   - 記事トピック欄に生成したい記事のテーマを入力

2. **プロンプトパターンを選択**
   - 「🎯 プロンプトパターン」セクションでパターンを選択
   - 説明を読んで適切なパターンを選ぶ

3. **その他の設定**
   - AIプロバイダー（Gemini/Claude 4）
   - 投稿先ブログ（AI/Gaming/note/楽天ルーム/有料コンテンツ）
   - 最適化機能（AI画像、図解、アフィリエイトなど）

4. **記事生成開始**
   - 「🚀 記事生成開始」ボタンをクリック

### パターン選択のガイドライン

#### トピック別の推奨パターン

| トピックの種類 | 推奨パターン | 理由 |
|--------------|------------|------|
| 技術解説 | 詳細解説 | 詳細な技術情報が必要 |
| 使い方ガイド | ハウツー | ステップバイステップが効果的 |
| 製品比較 | 比較・レビュー | 客観的な比較が求められる |
| トレンド紹介 | 標準 or 心理学活用 | バランスの取れた情報提供 |
| 体験談 | ストーリーテリング | 感情移入しやすい |
| まとめ記事 | リスト形式 | 要点を素早く伝えられる |
| ビジネス提案 | プロフェッショナル | 信頼性が重要 |
| 初心者向け | カジュアル or ハウツー | 親しみやすさが大切 |

#### ブログタイプ別の推奨パターン

| ブログタイプ | 推奨パターン | 理由 |
|------------|------------|------|
| AIブログ | 標準、心理学活用、詳細解説 | 技術と読みやすさのバランス |
| ゲーミングブログ | 心理学活用、比較・レビュー | ゲーマー心理を刺激 |
| note | 心理学活用、ストーリーテリング | 共感と信頼が重要 |
| 有料コンテンツ | 詳細解説、プロフェッショナル | 高品質な価値提供 |

## 今後の統合予定

### Phase 1: ログ出力（完了）
- ✅ 選択されたパターンをログに表示
- ✅ パターン説明の動的更新

### Phase 2: 記事生成器への統合（次のステップ）
```python
# GeminiArticleGeneratorにパターン引数を追加
from src.prompts import PromptManager, PromptPattern

# パターン名からPromptPatternへの変換
pattern_map = {
    "標準パターン": PromptPattern.STANDARD,
    "心理学活用パターン": PromptPattern.PSYCHOLOGY,
    "詳細解説パターン": PromptPattern.DETAILED,
    # ...
}

selected_pattern = pattern_map.get(self.prompt_pattern_var.get(), PromptPattern.STANDARD)

# 記事生成時にパターンを渡す
result = self.current_flow.article_generator.generate_article_with_pattern(
    topic=topic,
    pattern=selected_pattern
)
```

### Phase 3: プレビュー機能（将来）
- パターンごとのサンプルプロンプトをプレビュー表示
- パターン比較機能

## まとめ

プロンプトパターンGUI統合により、以下が実現されました：

✅ **プリセット削除**: 限定的なプリセットトピックを削除
✅ **パターン選択**: 9種類のプロンプトパターンから選択可能
✅ **動的説明**: パターン選択時に説明を表示
✅ **ログ出力**: 選択されたパターンをログに記録
✅ **ヒント表示**: 心理学活用パターンの特徴を強調

次のステップとして、記事生成器への統合を行い、実際にパターンに応じた記事が生成されるようにします。
