# AIgene GUI - AIプロンプト一覧

このプログラムで使用されているすべてのAIプロンプトの場所と概要です。

## 📍 プロンプトの場所

### 1. **記事生成プロンプト**
**ファイル**: `src/generators/gemini/gemini_article_generator.py`

#### 1.1 AIブログ用プロンプト (`_build_ai_prompt`)
- **行数**: 約200行
- **対象**: AI技術、商品レビュー、ライフハック、健康情報
- **文字数**: 3000文字以上
- **特徴**: フレンドリーで親しみやすい、客観的な表現重視

#### 1.2 ゲーミングブログ用プロンプト (`_build_gaming_prompt`)
- **行数**: 約250行
- **対象**: ゲーム紹介、攻略、デバイスレビュー
- **文字数**: 3000文字以上
- **特徴**: ゲーマー目線、実用性重視、FPS/レイテンシなど具体的指標

#### 1.3 note用プロンプト (`_build_note_prompt`)
- **行数**: 約150行
- **対象**: 汎用的な記事、悩み解決
- **文字数**: 2000文字以上
- **特徴**: 親しみやすく読みやすい、初心者向け

#### 1.4 生活お得情報ブログ用プロンプト (`_build_lifestyle_prompt`)
- **行数**: 約200行
- **対象**: 節約、お得情報、生活の知恵
- **文字数**: 2000〜3000文字
- **特徴**: 中学生でも理解できる語彙、具体的な数字

---

### 2. **プロンプトパターン管理システム**
**ファイル**: `src/prompts/prompt_manager.py`

#### 2.1 標準パターン (`PromptPattern.STANDARD`)
- バランスの取れた標準的な記事スタイル
- 導入 → 概要 → 詳細 → メリット・デメリット → まとめ

#### 2.2 心理学活用パターン (`PromptPattern.PSYCHOLOGY`)
- 心理学・認知科学のテクニックで読者を引き込む
- フック → 共感 → 好奇心喚起 → 価値提示 → 行動促進

#### 2.3 詳細解説パターン (`PromptPattern.DETAILED`)
- 技術的な詳細まで踏み込んだ深い解説
- 4000文字以上

#### 2.4 カジュアルパターン (`PromptPattern.CASUAL`)
- 親しみやすく軽快な語り口
- 絵文字や口語表現を適度に使用

#### 2.5 プロフェッショナルパターン (`PromptPattern.PROFESSIONAL`)
- ビジネス・企業向けのフォーマルな記事
- データと事実に基づく客観的な分析

#### 2.6 ストーリーテリングパターン (`PromptPattern.STORYTELLING`)
- 物語性のある引き込まれる記事
- 導入 → 展開 → 転機 → 解決 → 教訓

#### 2.7 リスト形式パターン (`PromptPattern.LISTICLE`)
- 「〇〇選」「〇〇のポイント」形式
- 簡潔で分かりやすい

#### 2.8 ハウツーパターン (`PromptPattern.HOWTO`)
- 実践的な手順を詳しく解説
- ステップバイステップ

#### 2.9 比較・レビューパターン (`PromptPattern.COMPARISON`)
- 複数の選択肢を比較・評価
- 公平な比較、具体的な数値

---

### 3. **インライン商品リンク検出プロンプト**
**ファイル**: `src/utils/inline_product_linker.py`
**メソッド**: `_build_detection_prompt`

- **目的**: 記事本文から購入可能な具体的な商品名を抽出
- **出力**: JSON形式（商品名、位置、信頼度、検索クエリ）
- **特徴**: 
  - 完全な商品名（ブランド + モデル名）のみ抽出
  - 一般的なカテゴリー名は除外
  - 最大50個まで抽出

---

### 4. **アフィリエイト商品推薦プロンプト**
**ファイル**: `src/utils/affiliate_helper.py`
**関数**: `_build_diverse_product_prompt`

- **目的**: 記事に合う多様な商品を5つ提案
- **特徴**:
  - 多様性の確保（人気商品、中堅商品、ニッチ商品）
  - 重複回避（履歴管理）
  - ブランドの分散
  - 実在性の確認

---

### 5. **独自性強化プロンプト**
**ファイル**: `src/quality/originality_enhancer.py`
**メソッド**: `_generate_angles_with_ai`

- **目的**: 競合にない独自の視点・切り口を生成
- **出力**: 5つの独自視点（JSON形式）
- **視点の種類**:
  1. 異なる対象読者層からのアプローチ
  2. 新しい問題解決の切り口
  3. 独自の専門知識・経験の活用
  4. 実践的な応用例の提示
  5. 業界の裏側・インサイダー情報

---

## 🔧 プロンプトの使用方法

### 記事生成プロンプトの使用
```python
from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator

generator = GeminiArticleGenerator(blog_type="ai")
result = generator.generate_article("AIの最新トレンド")
```

### プロンプトパターンの使用
```python
from src.prompts.prompt_manager import PromptManager, PromptPattern

manager = PromptManager(blog_type="ai")
prompt = manager.build_prompt(
    topic="ChatGPTの活用法",
    pattern=PromptPattern.PSYCHOLOGY
)
```

### インライン商品リンクの使用
```python
from src.utils.inline_product_linker import InlineProductLinker

linker = InlineProductLinker(api_key="YOUR_API_KEY")
linked_content, count = linker.apply_inline_links(article_content)
```

---

## 📊 プロンプトの統計

| カテゴリ | プロンプト数 | 総行数（推定） |
|---------|------------|--------------|
| 記事生成 | 4 | 約800行 |
| パターン管理 | 9 | 約600行 |
| 商品検出 | 1 | 約150行 |
| 商品推薦 | 1 | 約100行 |
| 独自性強化 | 1 | 約80行 |
| **合計** | **16** | **約1,730行** |

---

## 🎯 プロンプトの特徴

### 共通の特徴
1. **JSON出力形式**: すべてのプロンプトがJSON形式で出力
2. **誠実性重視**: 架空の体験談や測定データを禁止
3. **客観的表現**: 公開情報とスペックに基づく
4. **バランス**: メリット・デメリット両方を記載
5. **SEO最適化**: タイトル、スラッグ、メタディスクリプション

### ブログタイプ別の違い
- **AI**: 技術的な正確性と親しみやすさのバランス
- **Gaming**: ゲーマー目線、具体的な指標（FPS、レイテンシ）
- **note**: 汎用的、初心者向け、親しみやすい
- **Lifestyle**: 節約・お得重視、中学生でも理解できる語彙

---

## 📝 プロンプトの完全版を取得する方法

各プロンプトの完全版は、以下のファイルから直接確認できます：

1. `src/generators/gemini/gemini_article_generator.py` (180行目〜900行目)
2. `src/prompts/prompt_manager.py` (全体)
3. `src/utils/inline_product_linker.py` (150行目〜300行目)
4. `src/utils/affiliate_helper.py` (800行目〜900行目)
5. `src/quality/originality_enhancer.py` (全体)

---

## 🚀 最新の変更

**2025年11月20日**
- Gemini 3 Pro Preview (`gemini-3-pro-preview`) を第1優先モデルに設定
- Gemini 2.5 Pro をフォールバックモデルとして追加
- すべてのGemini関連モジュールで最新モデルを使用

---

生成日時: 2025年11月20日
