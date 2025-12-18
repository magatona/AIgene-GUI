# Gemini 3 Pro Preview アップデート

## 概要
Geminiの最新モデル **Gemini 3 Pro Preview** (`gemini-3-pro-preview`) への対応を完了しました。

## 変更内容

### 更新されたファイル

1. **src/generators/gemini/gemini_article_generator.py**
   - メインの記事生成器
   - モデル優先順位を更新

2. **src/generators/gemini/gemini_article_generator_delimiter.py**
   - 区切り文字形式対応版の記事生成器
   - モデル優先順位を更新

3. **src/generators/gemini_product_recommender.py**
   - 商品推薦システム
   - モデル優先順位を更新

### モデルフォールバック順序

すべてのGemini関連モジュールで、以下の優先順位でモデルを使用します：

```python
self.model_names = [
    "gemini-3-pro-preview",     # 🆕 最新のGemini 3 Pro Preview（第1優先）
    "gemini-2.5-pro",           # ✅ 安定版Gemini 2.5 Pro（フォールバック）
    "gemini-2.0-flash-exp",     # 実験版高速モデル
    "gemini-1.5-pro-latest",    # 安定版Pro（latest）
    "gemini-pro"                # 基本版
]
```

## 動作の仕組み

1. **第1優先**: `gemini-3-pro-preview` で記事生成を試行
2. **失敗時**: 自動的に `gemini-2.5-pro` にフォールバック
3. **さらに失敗時**: リスト内の次のモデルに順次フォールバック

## メリット

✅ **最新モデルの活用**: Gemini 3 Pro Previewの最新機能を利用可能  
✅ **安定性の確保**: Gemini 2.5 Proがフォールバックとして機能  
✅ **自動フォールバック**: APIエラーやレート制限時も自動的に次のモデルに切り替え  
✅ **透明性**: 使用されたモデル名がログとレスポンスに記録される  

## 使用方法

特別な設定変更は不要です。既存のコードがそのまま動作します：

```python
# 記事生成（自動的にgemini-3-pro-previewを使用）
generator = GeminiArticleGenerator(blog_type="ai")
result = generator.generate_article("AIの最新トレンド")

# 使用されたモデルを確認
print(f"使用モデル: {result.model_used}")
```

## ログ出力例

```
🤖 gemini-3-pro-previewで記事生成を試行中...
✅ gemini-3-pro-previewで記事生成完了: AIの最新トレンド2025
```

フォールバック時：
```
🤖 gemini-3-pro-previewで記事生成を試行中...
❌ gemini-3-pro-previewで記事生成失敗: API制限
🤖 gemini-2.5-proで記事生成を試行中...
✅ gemini-2.5-proで記事生成完了: AIの最新トレンド2025
```

## 注意事項

- Gemini 3 Pro Previewはプレビューモデルのため、APIの利用制限や動作が変更される可能性があります
- 本番環境では、フォールバックとしてGemini 2.5 Proが自動的に使用されるため、安定性は保証されます
- 使用されたモデルは `result.model_used` で確認できます

## 更新日
2025年11月20日
