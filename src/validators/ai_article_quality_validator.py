import re
import logging
from typing import List, Dict, Any
from dataclasses import dataclass
from datetime import datetime

# ロギングの設定
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

@dataclass
class ValidationResult:
    """記事品質検証結果を格納するデータクラス"""
    is_valid: bool
    length_check: bool
    structure_check: bool
    content_relevance: bool
    quality_score: float
    issues: List[str]
    details: Dict[str, Any]

class AIArticleQualityValidator:
    """AI記事品質検証クラス"""
    
    def __init__(self):
        """初期化: AI記事品質検証の基準値を設定"""
        # 基準値の設定
        self.min_length = 1000  # 最小文字数
        self.min_paragraphs = 3  # 最小段落数
        self.min_headings = 1   # 最小見出し数
        
        # AI関連キーワード（大幅拡張）
        self.ai_keywords = [
            # 基本AI用語
            'AI', '人工知能', '機械学習', 'ML', 'ディープラーニング', '深層学習',
            '生成AI', 'ジェネレーティブAI', 'LLM', '大規模言語モデル',
            '自然言語処理', 'NLP', 'コンピュータビジョン', 'CV', 'ニューラルネットワーク',
            
            # 主要AI企業・サービス
            'OpenAI', 'ChatGPT', 'GPT', 'GPT-4', 'GPT-5', 'Claude', 'Anthropic',
            'Google AI', 'Gemini', 'Bard', 'Microsoft', 'Copilot', 'Azure AI',
            'Meta AI', 'Llama', 'Mistral', 'Cohere', 'AI21', 'Hugging Face',
            
            # AI技術・手法
            'Transformer', 'BERT', 'RAG', 'ファインチューニング', 'プロンプト',
            'エンジニアリング', 'Few-shot', 'Zero-shot', 'Chain-of-Thought',
            'アテンション', 'エンベディング', 'ベクトル', 'トークン',
            
            # AI応用分野
            '画像生成', 'テキスト生成', '音声合成', '翻訳', '要約', 'チャットボット',
            'コード生成', 'データ分析', '予測', '分類', '検索', '推薦',
            
            # AIツール・プラットフォーム
            'LangChain', 'Midjourney', 'Stable Diffusion', 'Runway', 'Perplexity',
            'Character.AI', 'Replicate', 'Jasper', 'Copy.ai', 'Notion AI',
            'GitHub Copilot', 'Cursor', 'Replit', 'v0', 'Bolt',
            
            # 技術用語
            'API', 'SDK', 'モデル', 'データセット', 'アルゴリズム', 'パラメータ',
            'トレーニング', '学習', '推論', 'インファレンス', 'デプロイ',
            '研究', '論文', 'ベンチマーク', '評価', '性能', 'アップデート',
            
            # 日本語AI用語
            'エーアイ', 'じんこうちのう', 'きかいがくしゅう', 'せいせいエーアイ'
        ]
        
        # 品質評価の重み
        self.weights = {
            'length': 0.3,      # 文字数
            'structure': 0.3,   # 構造
            'relevance': 0.4    # 関連性
        }
        
        logger.info("AIArticleQualityValidator initialized")

    def validate(self, article: str, query: str = "") -> ValidationResult:
        """
        AI記事の品質を総合的に検証
        
        Args:
            article (str): 検証対象の記事
            query (str): 元の検索クエリ（関連性チェック用）
            
        Returns:
            ValidationResult: 検証結果
        """
        logger.debug(f"AI記事品質検証開始: {len(article)}文字")
        
        issues = []
        details = {}
        
        # 1. 文字数チェック
        length_check = self._check_length(article)
        if not length_check:
            issues.append(f"文字数不足: {len(article)}文字 (最小: {self.min_length}文字)")
        details['length'] = len(article)
        
        # 2. 構造チェック
        structure_check, structure_details = self._check_structure(article)
        if not structure_check:
            issues.extend(structure_details.get('issues', []))
        details['structure'] = structure_details
        
        # 3. AI関連内容の関連性チェック
        relevance_check, relevance_score = self._check_ai_content_relevance(article, query)
        if not relevance_check:
            issues.append(f"AI関連性不足: スコア {relevance_score:.2f}")
        details['relevance_score'] = relevance_score
        
        # 4. 総合品質スコア計算
        quality_score = self._calculate_quality_score(
            length_check, structure_check, relevance_score
        )
        
        # 5. 総合判定
        is_valid = length_check and structure_check and relevance_check
        
        result = ValidationResult(
            is_valid=is_valid,
            length_check=length_check,
            structure_check=structure_check,
            content_relevance=relevance_check,
            quality_score=quality_score,
            issues=issues,
            details=details
        )
        
        logger.info(f"AI記事品質検証完了: 有効={is_valid}, スコア={quality_score:.2f}")
        return result

    def _check_length(self, article: str) -> bool:
        """文字数チェック"""
        return len(article) >= self.min_length

    def _check_structure(self, article: str) -> tuple[bool, Dict[str, Any]]:
        """記事構造チェック"""
        details = {
            'paragraphs': 0,
            'headings': 0,
            'heading_levels': [],
            'issues': []
        }
        
        # 段落数のカウント
        paragraphs = [p.strip() for p in article.split('\n\n') if p.strip()]
        details['paragraphs'] = len(paragraphs)
        
        # 見出しのチェック（Markdown形式）
        heading_pattern = r'^(#{1,6})\s+(.+)$'
        headings = re.findall(heading_pattern, article, re.MULTILINE)
        details['headings'] = len(headings)
        details['heading_levels'] = [len(h[0]) for h in headings]
        
        # 構造の問題をチェック
        issues = []
        
        if details['paragraphs'] < self.min_paragraphs:
            issues.append(f"段落数不足: {details['paragraphs']} (最小: {self.min_paragraphs})")
        
        if details['headings'] < self.min_headings:
            issues.append(f"見出し数不足: {details['headings']} (最小: {self.min_headings})")
        
        # 見出しレベルの一貫性チェック
        if headings and not self._check_heading_consistency(details['heading_levels']):
            issues.append("見出しレベルの構造に問題があります")
        
        details['issues'] = issues
        structure_ok = len(issues) == 0
        
        return structure_ok, details

    def _check_heading_consistency(self, heading_levels: List[int]) -> bool:
        """見出しレベルの一貫性をチェック"""
        if not heading_levels:
            return True
        
        # 最初の見出しがh1またはh2であることを確認
        if heading_levels[0] > 2:
            return False
        
        # 見出しレベルの飛び過ぎをチェック
        for i in range(1, len(heading_levels)):
            level_diff = heading_levels[i] - heading_levels[i-1]
            if level_diff > 1:  # レベルが2以上飛んでいる
                return False
        
        return True

    def _check_ai_content_relevance(self, article: str, query: str = "") -> tuple[bool, float]:
        """
        AI関連内容の関連性チェック
        
        Args:
            article (str): 記事内容
            query (str): 検索クエリ
            
        Returns:
            tuple: (関連性チェック結果, 関連性スコア)
        """
        article_lower = article.lower()
        
        # AI関連キーワードの出現回数をカウント
        keyword_matches = 0
        total_keywords = len(self.ai_keywords)
        matched_keywords = []
        
        for keyword in self.ai_keywords:
            if keyword.lower() in article_lower:
                keyword_matches += 1
                matched_keywords.append(keyword)
        
        # 基本関連性スコア（キーワードマッチ率）
        base_score = keyword_matches / total_keywords
        
        # クエリとの関連性（クエリが提供されている場合）
        query_score = 0.0
        if query:
            query_words = query.lower().split()
            query_matches = sum(1 for word in query_words if word in article_lower)
            query_score = query_matches / len(query_words) if query_words else 0.0
        
        # 総合関連性スコア
        relevance_score = (base_score * 0.7) + (query_score * 0.3)
        
        # AI記事の関連性閾値（25%以上に設定）
        relevance_threshold = 0.25
        relevance_ok = relevance_score >= relevance_threshold
        
        logger.debug(f"AI関連キーワードマッチ: {keyword_matches}/{total_keywords}")
        logger.debug(f"マッチしたキーワード: {matched_keywords[:10]}")  # 最初の10個を表示
        
        return relevance_ok, relevance_score

    def _calculate_quality_score(self, length_ok: bool, structure_ok: bool, relevance_score: float) -> float:
        """総合品質スコアを計算"""
        length_score = 1.0 if length_ok else 0.0
        structure_score = 1.0 if structure_ok else 0.0
        
        total_score = (
            length_score * self.weights['length'] +
            structure_score * self.weights['structure'] +
            relevance_score * self.weights['relevance']
        )
        
        return min(total_score, 1.0)

    def get_improvement_suggestions(self, result: ValidationResult) -> List[str]:
        """品質改善の提案を生成"""
        suggestions = []
        
        if not result.length_check:
            suggestions.append(f"記事をより詳細に書いて、{self.min_length}文字以上にしてください")
        
        if not result.structure_check:
            if result.details['structure']['headings'] < self.min_headings:
                suggestions.append("適切な見出しを追加して記事の構造を改善してください")
            if result.details['structure']['paragraphs'] < self.min_paragraphs:
                suggestions.append("内容をより多くの段落に分けて読みやすくしてください")
        
        if not result.content_relevance:
            suggestions.append("AI技術、ツール、企業に関連するキーワードや情報を増やしてください")
        
        if result.quality_score < 0.8:
            suggestions.append("全体的な記事の品質向上のため、より詳細で有用なAI情報を追加してください")
        
        return suggestions

# 後方互換性のため既存クラス名も提供
class ArticleQualityValidator(AIArticleQualityValidator):
    """既存システムとの互換性のためのクラス"""
    pass

if __name__ == "__main__":
    # テスト用のサンプルAI記事
    test_ai_article = """
# ChatGPT最新アップデート完全ガイド

## はじめに

OpenAIが開発したChatGPTは、大規模言語モデル（LLM）を活用した革新的なAIチャットボットです。
最新のGPT-4モデルを搭載し、自然言語処理の分野で画期的な進歩を遂げています。

## 主な新機能

### 1. 高度な推論能力
最新のアップデートにより、ChatGPTの推論能力が大幅に向上しました。
複雑な問題解決や論理的思考において、より人間に近い応答が可能になっています。

### 2. マルチモーダル対応
テキストだけでなく、画像の理解と生成にも対応。
コンピュータビジョン技術との統合により、視覚的な情報処理が可能です。

### 3. API機能の拡張
開発者向けのAPI機能が強化され、様々なアプリケーションへの統合が容易になりました。
RAG（Retrieval-Augmented Generation）やファインチューニングもサポートしています。

## 技術仕様

- モデル: GPT-4 Turbo
- パラメータ数: 非公開（推定1.7兆）
- トークン制限: 128,000トークン
- 対応言語: 100以上の言語
- API レスポンス時間: 平均2-3秒

## 活用事例

ChatGPTは機械学習の知識がなくても利用でき、以下のような用途で活用されています：
- コンテンツ生成とライティング支援
- プログラミングとコード生成
- データ分析と要約
- 翻訳と多言語対応
- 教育とトレーニング

## 競合との比較

Anthropic社のClaude、Google社のGemini、Microsoft社のCopilotなどと比較して、
ChatGPTは特に創造的なタスクと対話性において優れた性能を示しています。

## まとめ

ChatGPTの最新アップデートは、生成AIの可能性を大きく広げるものです。
ディープラーニング技術の進歩により、より実用的で信頼性の高いAIアシスタントとして
様々な分野での活用が期待されます。今後のAI技術の発展にも注目していきましょう。
"""
    
    # テスト実行
    print("🤖 AI記事品質検証テスト")
    validator = AIArticleQualityValidator()
    result = validator.validate(test_ai_article, "ChatGPT 最新アップデート")
    
    print("=== AI記事品質検証結果 ===")
    print(f"総合判定: {'✅ 合格' if result.is_valid else '❌ 不合格'}")
    print(f"品質スコア: {result.quality_score:.2f}")
    print(f"文字数チェック: {'✅ OK' if result.length_check else '❌ NG'}")
    print(f"構造チェック: {'✅ OK' if result.structure_check else '❌ NG'}")
    print(f"AI関連性チェック: {'✅ OK' if result.content_relevance else '❌ NG'}")
    
    if result.issues:
        print("\n=== 問題点 ===")
        for issue in result.issues:
            print(f"⚠️ {issue}")
    
    suggestions = validator.get_improvement_suggestions(result)
    if suggestions:
        print("\n=== 改善提案 ===")
        for suggestion in suggestions:
            print(f"💡 {suggestion}")
    
    print(f"\n=== 詳細情報 ===")
    print(f"📝 文字数: {result.details['length']}")
    print(f"📄 段落数: {result.details['structure']['paragraphs']}")
    print(f"📋 見出し数: {result.details['structure']['headings']}")
    print(f"🎯 AI関連性スコア: {result.details['relevance_score']:.2f}")