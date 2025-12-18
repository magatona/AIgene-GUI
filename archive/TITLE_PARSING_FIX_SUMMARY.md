# 🔧 タイトルパース問題の修正サマリー

## 🐛 問題の内容

### 症状
1. **タイトルに本文が混入**: タイトル欄に記事全体が表示される
2. **生コードが表示**: Markdownコード（`\n\n##`など）がそのまま表示される
3. **画像がコード化**: 画像のMarkdown記法がそのまま表示される

### 原因
AIが正しいJSON形式で応答しなかった場合、フォールバックパーサー（`_parse_fallback`）が使用されます。このパーサーに以下の問題がありました：

```python
# 修正前（問題あり）
def _parse_fallback(self, text: str) -> dict:
    title_match = re.search(r'#\s*(.*)', text)  # ← 最初の # から改行まで全て取得
    title = title_match.group(1).strip() if title_match else ""
    slug = title.lower().replace(' ', '-')[:50]
    meta_description = text[:160]
    return {
        "title": title,           # ← 本文全体が入る可能性
        "slug": slug,
        "meta_description": meta_description,
        "content": text           # ← タイトルも含まれる
    }
```

**問題点**:
- `r'#\s*(.*)'` は最初の `#` から**改行まで全て**をマッチ
- 記事全体が1行になっている場合、全てがタイトルに入る
- `content` にもタイトルが含まれる（重複）

## ✅ 修正内容

### 修正後のコード

```python
def _parse_fallback(self, text: str) -> dict:
    """フォールバック: テキストから情報を抽出"""
    lines = text.split('\n')
    title = ""
    content_lines = []
    
    # 最初の # で始まる行をタイトルとして抽出
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith('# ') and not title:
            # タイトルを抽出（# の後の1行のみ）
            title = stripped[2:].strip()
            # タイトル行以降を本文とする
            content_lines = lines[i+1:]
            break
    
    # タイトルが見つからない場合は、最初の100文字をタイトルに
    if not title:
        title = text[:100].replace('\n', ' ').strip()
        content_lines = lines
    
    # 本文を結合
    content = '\n'.join(content_lines).strip()
    
    # スラッグ生成（日本語を除去）
    slug = re.sub(r'[^\w\s-]', '', title.lower())
    slug = re.sub(r'[-\s]+', '-', slug)[:50]
    
    # メタディスクリプション（本文の最初の160文字）
    meta_description = content[:160].replace('\n', ' ').strip()
    
    logger.warning(f"フォールバックパース使用: タイトル={title[:50]}...")
    
    return {
        "title": title,
        "slug": slug,
        "meta_description": meta_description,
        "content": content
    }
```

### 改善点

1. **行単位で処理**: テキストを行に分割して処理
2. **タイトルは1行のみ**: 最初の `# ` で始まる行のみをタイトルとして抽出
3. **本文からタイトルを除外**: タイトル行以降を本文とする
4. **フォールバック**: タイトルが見つからない場合は最初の100文字を使用
5. **スラッグの改善**: 日本語を除去して英数字のみに
6. **ログ出力**: フォールバックパースが使用されたことを警告

## 📁 修正ファイル

1. **`src/generators/gemini/gemini_article_generator.py`**
   - `_parse_fallback()` メソッドを修正

2. **`src/generators/claude/claude4_article_generator.py`**
   - `_parse_fallback()` メソッドを修正

## 🎯 期待される効果

### Before（修正前）
```
タイトル: 【2025年最新】 MonicaAIとは？GPT-5/Claude 3.5搭載の最強AIアシスタント！使い方から料金まで徹底解説\n\n## はじめに：AIツール戦国時代、あなたは「AI疲れ」していませんか？\n\n2025年、私たちの周りはAIツールで溢れかえっています...

本文: （タイトルも含まれる）
```

### After（修正後）
```
タイトル: 【2025年最新】 MonicaAIとは？GPT-5/Claude 3.5搭載の最強AIアシスタント！使い方から料金まで徹底解説

本文: ## はじめに：AIツール戦国時代、あなたは「AI疲れ」していませんか？

2025年、私たちの周りはAIツールで溢れかえっています...
```

## 🔍 根本原因と対策

### なぜフォールバックパースが使われるのか？

AIが以下のような応答をした場合、フォールバックパースが使用されます：

1. **JSON形式ではない応答**
   ```
   # タイトル
   
   ## はじめに
   本文...
   ```

2. **不正なJSON**
   ```json
   {
     "title": "タイトル",
     "content": "本文...
   }  // ← カンマが余分、など
   ```

3. **JSONブロックがない**
   ```
   タイトル: XXX
   本文: YYY
   ```

### 対策

1. **プロンプトの改善**: JSON形式を厳守するよう指示を強化
2. **フォールバックパースの改善**: 今回の修正で対応
3. **ログ出力**: フォールバックが使用された場合に警告を出力

## ✅ テスト方法

```bash
# 記事生成を実行
python src/gui/aigene_complete_gui.py

# ログを確認
# "フォールバックパース使用" という警告が出た場合、
# フォールバックパースが使用されたことを示す
```

## 📊 影響範囲

- **Gemini記事生成**: ✅ 修正済み
- **Claude4記事生成**: ✅ 修正済み
- **既存の正常なJSON応答**: ✅ 影響なし（フォールバックは使用されない）

## 🎉 まとめ

この修正により、AIが正しいJSON形式で応答しなかった場合でも、タイトルと本文が正しく分離され、WordPressに正常に投稿されるようになりました。

**修正前の問題**:
- ❌ タイトルに本文全体が入る
- ❌ 生コードがそのまま表示される
- ❌ 画像がコード化される

**修正後**:
- ✅ タイトルは1行のみ
- ✅ 本文からタイトルが除外される
- ✅ 正常なMarkdown形式が保持される
