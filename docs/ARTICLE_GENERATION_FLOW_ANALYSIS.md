# 記事生成フロー分析

## プログラムの全体フロー

```
ユーザー入力（トピック）
    ↓
[1] run_multi_source_wordpress_flow.py
    ├─ 情報収集（RSS、Google検索等）
    ├─ コンテキスト構築
    └─ 記事生成器を呼び出し
        ↓
[2] src/generators/gemini/gemini_article_generator.py
    ├─ ブログタイプに応じたプロンプト選択
    │   ├─ _build_ai_prompt()
    │   ├─ _build_gaming_prompt()
    │   ├─ _build_lifestyle_prompt()
    │   └─ _build_note_prompt()
    ├─ Gemini APIに送信
    └─ 記事コンテンツ生成（JSON形式）
        ↓
[3] run_multi_source_wordpress_flow.py（続き）
    ├─ 記事コンテンツの後処理
    │   ├─ タイトル除去
    │   ├─ 図解生成（オプション）
    │   ├─ AI画像生成（オプション）
    │   ├─ アフィリエイト挿入
    │   │   ├─ 途中アフィリエイト（_insert_mid_article_affiliate）
    │   │   └─ 末尾アフィリエイト（_enrich_with_affiliate）
    │   ├─ ゲームサーバーテンプレート挿入
    │   ├─ 免責事項リンク追加
    │   └─ ファクトチェック（オプション）
    ├─ WordPress投稿
    └─ 完了
```

## 問題が発生しているセグメント

### 問題1: 架空の人物設定（「プロゲーミングブロガーの[あなたの名前]です」）
**発生箇所:** [2] `src/generators/gemini/gemini_article_generator.py`
- `_build_gaming_prompt()` 内のプロンプト
- `_build_ai_prompt()` 内のプロンプト
- AIがプロンプトに従って生成

**原因:** プロンプトに「親しみやすい」「語りかける」という指示があるが、架空の人物を演じないという明示的な禁止がない

**修正箇所:** 各プロンプトメソッド

---

### 問題2: 長い段落（10行以上）
**発生箇所:** [2] `src/generators/gemini/gemini_article_generator.py`
- 各プロンプトメソッド

**原因:** 「読みやすさ」の指示はあるが、具体的な段落の長さ制限がない

**修正箇所:** 各プロンプトメソッドに段落長の制限を追加

---

### 問題3: 唐突な「💡 おすすめの関連ツール・商品」セクション
**発生箇所:** [2] `src/generators/gemini/gemini_article_generator.py`
- 各プロンプトメソッド

**原因:** アフィリエイト商品の紹介方法について、「自然に統合」という指示が不十分

**修正箇所:** 各プロンプトメソッドに具体的な統合方法の例を追加

---

### 問題4: トピックと無関係な商品（RingConn、PLAUD NOTE等）
**発生箇所:** 
1. [2] `src/generators/gemini/gemini_article_generator.py` - AIが記事本文で商品を生成
2. [3] `src/utils/affiliate_helper.py` - 後処理で特別オファーを挿入

**原因:** 
1. **AIが記事本文で商品を生成する場合:**
   - プロンプトに「紹介してはいけない商品」のリストがない
   - AIが「おすすめ商品」を生成する際の判断基準が曖昧

2. **affiliate_helper.pyが特別オファーを挿入する場合:**
   - `BLOG_TYPE_DEFAULT_OFFERS`に無関係な商品が登録されている
   ```python
   BLOG_TYPE_DEFAULT_OFFERS = {
       "gaming": [
           "PLAUD NOTE AIボイスレコーダー",  # ← ゲームと無関係！
           "RingConn AIスマートリング",      # ← ゲームと無関係！
       ],
   }
   ```
   - `_select_special_offers()`がスコアリングに失敗すると、フォールバックでこれらを挿入

**修正箇所:** 
1. 各プロンプトメソッドに禁止商品リストを追加
2. `BLOG_TYPE_DEFAULT_OFFERS`から無関係な商品を削除
3. 特別オファーのスコアリング基準を厳格化

---

### 問題5: 画像説明文が本文に混ざる
**発生箇所:** [2] `src/generators/gemini/gemini_article_generator.py`
- 各プロンプトメソッド

**原因:** プロンプトに画像の扱い方の指示がない

**修正箇所:** 各プロンプトメソッドに画像の正しい記述方法を追加

---

## アフィリエイト挿入の詳細フロー

```
[3-1] _insert_mid_article_affiliate()
    ├─ 記事の中間地点を特定
    ├─ affiliate_helper.py を使用
    └─ アフィリエイトコンテンツを挿入

[3-2] _enrich_with_affiliate()
    ├─ 記事の末尾にアフィリエイトを追加
    ├─ affiliate_helper.py を使用
    └─ アフィリエイトコンテンツを挿入
```

**確認が必要:** `src/utils/affiliate_helper.py` が無関係な商品を提案している可能性

---

## 修正の優先順位

### 優先度：高
1. **問題4（無関係な商品）** - ユーザー体験に直接影響
   - 修正箇所: プロンプト + affiliate_helper.py の確認

2. **問題1（架空の人物）** - 信頼性に影響
   - 修正箇所: プロンプト

### 優先度：中
3. **問題3（唐突なセクション）** - 読みやすさに影響
   - 修正箇所: プロンプト

4. **問題2（長い段落）** - 読みやすさに影響
   - 修正箇所: プロンプト

### 優先度：低
5. **問題5（画像説明文）** - 見た目の問題
   - 修正箇所: プロンプト

---

## 次のステップ

1. `src/utils/affiliate_helper.py` を確認
2. 各プロンプトメソッドを修正
3. テスト記事を生成して検証
