# AIgene GUI アフィリエイト拡張ガイド

## 概要
- 対象: `run_multi_source_wordpress_flow.py` と `src/gui/aigene_complete_gui.py`
- 目的: 生成記事に Amazon アフィリエイト CTA と対応する AI 画像を自動挿入し、GUI での確認フローを改善

## 背景
1. 収集フェーズでジャンル（AI / Gaming）に最適化したトピックやキーワードを抽出。
2. 生成フェーズで記事本文と併せて関連性の高い商品を推論し、CTA ブロックを組み立て。
3. 画像生成フェーズで記事用とは別に、推奨商品のビジュアルを追加生成。
4. WordPress 投稿直前に Markdown をアフィリエイトリンク付き HTML に変換し、GUI 側で結果を可視化。

## 主な改修
- `src/utils/affiliate_helper.py`
  - ジャンル別の商品候補リストとキーワードマッチングを実装。
  - 記事タイトル・本文・コンテキストを分析し、Amazon製品候補から最大5件をスコア順に抽出。AIコピーを生成するための素材を返す。
  - Amazon 商品ページへの検索リンク生成や CTA Markdown を提供。
  - 画像プロンプト（タイトル、説明）を商品ごとに定義し、生成フローへ追加可能に。
  - **新機能**: AIによる動的アフィリエイト商品推薦機能を追加（`_generate_dynamic_affiliate_products`関数）

- `src/generators/affiliate_content_generator.py`
  - Gemini 2.5 を使って5件まとめてのCTAセクションをMarkdownで生成。失敗時はフォールバック文言を返す。
- `run_multi_source_wordpress_flow.py`
  - `MultiSourceWordPressFlow._enrich_with_affiliate` で記事本文に CTA ブロックを挿入。
  - 増強トピック（調査内容＆指示）を渡して商品マッチ度を強化。
  - アフィリエイト推薦結果 (`affiliate_recommendation`) と商品向け画像プロンプトを GUI／CLI に共有。
  - WordPress 投稿時は CTA を埋め込んだ本文を送信し、ログにも推奨商品を出力。

- `src/gui/aigene_complete_gui.py`
  - ブログ種別（AI / Gaming）と推奨商品名を生成結果に表示。
  - ログに推奨プロダクトを追記。
  - 生成完了モーダルの概要欄にもアフィリエイト情報を追加。
  - **新機能**: アフィリエイト商品推薦生成ボタンを追加し、GUIから直接商品推薦を生成可能に

## 環境変数
`.env` で以下が必須:
- `AMAZON_PARTNER_TAG` : Amazon アソシエイトのトラッキング ID
- `GEMINI_API_KEY` : AIによる商品推薦機能を使用する場合に必要
- ブログ種別ごとの WordPress 設定例:
  - `WORDPRESS_URL_AI_NEWS`, `WORDPRESS_USERNAME_AI_NEWS`, `WORDPRESS_APP_PASSWORD_AI_NEWS`
  - `WORDPRESS_URL_GAMING_DEVICES`, `WORDPRESS_USERNAME_GAMING_DEVICES`, `WORDPRESS_APP_PASSWORD_GAMING_DEVICES`

## GUI の起動方法
```powershell
# 既存バッチ経由（推奨）
./start_aigene_gui.bat

# または Python 直接起動
python src/gui/aigene_complete_gui.py
```

## GUI での確認ポイント
1. 「Blog destination」で AI / Gaming を選択。
2. 記事生成後、ログに `推奨プロダクト: ...` が出力される。
3. 完了パネルに CTA 情報が追加表示され、WordPress 下書きにも反映。
4. WordPress 管理画面リンクから実際の投稿を確認（挿入されたリンク/CTA/商品画像をチェック）。
5. **新機能**: 右側の「商品推薦生成」ボタンを使用して、記事のトピックに基づいたアフィリエイト商品を生成可能

## CLI / バッチフローでの注意
- `run_multi_source_wordpress_flow.py` に `--blog-type {ai,gaming}` を指定することで同様のアフィリエイト挿入が有効。
- 画像生成に必要な API キー（`GEMINI_API_KEY` など）がない場合、推奨商品 CTA は挿入されるが、商品画像の追加はスキップされる。

## 詳細ドキュメント
詳細なアフィリエイト機能の仕様については、[アフィリエイト商品推薦機能のドキュメント](features/affiliate-recommendations.md)を参照してください。

---
最終確認時は `.env` の Amazon タグと WordPress クレデンシャルをセットし、GUI から記事を生成→下書きを確認することでエンドツーエンドの動作を検証できます。