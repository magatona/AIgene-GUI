#!/usr/bin/env python3
"""
GenSparkスタイル情報品質評価システム
AI関連情報の品質を多角的に評価し、高品質コンテンツの自動選別を実現

評価基準:
1. 信頼性 (Credibility) - ソースの信頼度、情報の正確性
2. 関連性 (Relevance) - クエリとの関連度、トピック適合性
3. 新鮮度 (Freshness) - 情報の最新性、時系列的価値
4. 詳細度 (Depth) - 情報の深さ、技術的詳細度
5. 実用性 (Utility) - 実際の利用価値、実装可能性
"""

import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import math

logger = logging.getLogger(__name__)

class QualityLevel(Enum):
    """品質レベル定義"""
    EXCEPTIONAL = "exceptional"  # 0.9-1.0
    HIGH = "high"               # 0.8-0.89
    GOOD = "good"               # 0.7-0.79
    MODERATE = "moderate"       # 0.6-0.69
    LOW = "low"                # 0.5-0.59
    POOR = "poor"              # 0.0-0.49

@dataclass
class QualityMetrics:
    """品質評価メトリクス"""
    credibility_score: float    # 信頼性スコア (0-1)
    relevance_score: float      # 関連性スコア (0-1)
    freshness_score: float      # 新鮮度スコア (0-1)
    depth_score: float          # 詳細度スコア (0-1)
    utility_score: float        # 実用性スコア (0-1)
    overall_score: float        # 総合スコア (0-1)
    quality_level: QualityLevel # 品質レベル
    strengths: List[str]        # 強み
    weaknesses: List[str]       # 弱み
    recommendations: List[str]  # 改善提案

@dataclass
class SourceAnalysis:
    """情報源分析結果"""
    source_type: str           # "official", "news", "blog", "forum", "unknown"
    authority_score: float     # 権威性スコア (0-1)
    bias_indicators: List[str] # バイアス指標
    fact_check_score: float    # 事実確認スコア (0-1)

class GenSparkQualityEvaluator:
    """GenSparkスタイル品質評価システム"""
    
    def __init__(self):
        """初期化"""
        
        # 信頼できるソースの定義
        self.trusted_sources = {
            "tier_1": {  # 最高品質ソース
                "domains": [
                    "openai.com", "anthropic.com", "google.com", "microsoft.com",
                    "github.com", "arxiv.org", "papers.nips.cc", "acl-anthology.org"
                ],
                "authority_score": 0.95
            },
            "tier_2": {  # 高品質技術ソース
                "domains": [
                    "techcrunch.com", "venturebeat.com", "wired.com", "arstechnica.com",
                    "theverge.com", "engadget.com", "zdnet.com", "computerworld.com"
                ],
                "authority_score": 0.85
            },
            "tier_3": {  # 良質な技術ブログ
                "domains": [
                    "medium.com", "dev.to", "towards-data-science.medium.com",
                    "blog.google", "engineering.fb.com", "ai.googleblog.com"
                ],
                "authority_score": 0.75
            }
        }
        
        # AI関連技術キーワード（重要度順）
        self.ai_technical_keywords = {
            "high_value": [
                "api", "sdk", "integration", "benchmark", "performance",
                "architecture", "implementation", "deployment", "scalability"
            ],
            "medium_value": [
                "features", "capabilities", "comparison", "review", "tutorial",
                "guide", "documentation", "pricing", "availability"
            ],
            "basic_value": [
                "news", "announcement", "release", "update", "overview"
            ]
        }
        
        # 品質指標パターン
        self.quality_patterns = {
            "technical_depth": [
                r"code example", r"implementation detail", r"technical specification",
                r"api documentation", r"configuration", r"parameter", r"method"
            ],
            "practical_utility": [
                r"how to", r"step-by-step", r"tutorial", r"guide", r"best practice",
                r"use case", r"example", r"demo", r"workflow"
            ],
            "credible_sources": [
                r"according to", r"research shows", r"study indicates",
                r"official documentation", r"citation", r"reference"
            ],
            "current_information": [
                r"2025", r"latest", r"recent", r"current", r"new", r"updated",
                r"just released", r"announced today"
            ]
        }
        
        logger.info("🔍 GenSpark品質評価システム初期化完了")

    def evaluate_content_quality(self, 
                                content: str, 
                                source_url: str = "", 
                                query: str = "",
                                metadata: Optional[Dict] = None) -> QualityMetrics:
        """
        コンテンツの品質を多角的に評価
        
        Args:
            content: 評価対象コンテンツ
            source_url: 情報源URL
            query: 検索クエリ
            metadata: 追加メタデータ
            
        Returns:
            QualityMetrics: 品質評価結果
        """
        logger.info(f"📊 品質評価開始: コンテンツ長 {len(content)} 文字")
        
        try:
            # 各評価指標を計算
            credibility_score = self._evaluate_credibility(content, source_url, metadata)
            relevance_score = self._evaluate_relevance(content, query)
            freshness_score = self._evaluate_freshness(content, metadata)
            depth_score = self._evaluate_depth(content)
            utility_score = self._evaluate_utility(content)
            
            # 重み付き総合スコア計算
            weights = {
                "credibility": 0.25,
                "relevance": 0.25, 
                "freshness": 0.20,
                "depth": 0.15,
                "utility": 0.15
            }
            
            overall_score = (
                credibility_score * weights["credibility"] +
                relevance_score * weights["relevance"] +
                freshness_score * weights["freshness"] +
                depth_score * weights["depth"] +
                utility_score * weights["utility"]
            )
            
            # 品質レベル判定
            quality_level = self._determine_quality_level(overall_score)
            
            # 強み・弱み・改善提案の生成
            strengths, weaknesses, recommendations = self._analyze_quality_factors(
                credibility_score, relevance_score, freshness_score, 
                depth_score, utility_score
            )
            
            metrics = QualityMetrics(
                credibility_score=credibility_score,
                relevance_score=relevance_score,
                freshness_score=freshness_score,
                depth_score=depth_score,
                utility_score=utility_score,
                overall_score=overall_score,
                quality_level=quality_level,
                strengths=strengths,
                weaknesses=weaknesses,
                recommendations=recommendations
            )
            
            logger.info(f"✅ 品質評価完了: 総合スコア {overall_score:.3f} ({quality_level.value})")
            
            return metrics
            
        except Exception as e:
            logger.error(f"❌ 品質評価エラー: {e}", exc_info=True)
            # デフォルト品質メトリクスを返す
            return self._create_default_metrics()

    def _evaluate_credibility(self, content: str, source_url: str, metadata: Optional[Dict]) -> float:
        """信頼性評価"""
        
        score = 0.5  # ベーススコア
        
        # ソース分析
        source_analysis = self._analyze_source(source_url)
        score += source_analysis.authority_score * 0.4
        
        # 事実確認指標
        fact_patterns = [
            r"according to.*study", r"research.*shows", r"data.*indicates",
            r"official.*documentation", r"verified.*information"
        ]
        
        content_lower = content.lower()
        fact_indicators = sum(1 for pattern in fact_patterns 
                            if re.search(pattern, content_lower))
        score += min(fact_indicators * 0.05, 0.2)
        
        # バイアス検出（負の要因）
        bias_patterns = [
            r"definitely the best", r"absolutely perfect", r"without question",
            r"obviously superior", r"clearly the winner"
        ]
        
        bias_indicators = sum(1 for pattern in bias_patterns 
                            if re.search(pattern, content_lower))
        score -= min(bias_indicators * 0.1, 0.3)
        
        # 具体性チェック
        specific_patterns = [
            r"\d+%", r"\d+x faster", r"version \d+\.\d+", 
            r"\$\d+", r"\d+ users", r"\d+ companies"
        ]
        
        specificity = sum(1 for pattern in specific_patterns 
                         if re.search(pattern, content))
        score += min(specificity * 0.02, 0.1)
        
        return max(0.0, min(score, 1.0))

    def _evaluate_relevance(self, content: str, query: str) -> float:
        """関連性評価"""
        
        if not query:
            return 0.7  # クエリがない場合のデフォルト
        
        score = 0.3  # ベーススコア
        
        content_lower = content.lower()
        query_lower = query.lower()
        
        # クエリキーワードマッチング
        query_terms = [term.strip() for term in query_lower.split() if len(term) > 2]
        
        for term in query_terms:
            if term in content_lower:
                score += 0.15
        
        # AI技術キーワード関連性
        for category, keywords in self.ai_technical_keywords.items():
            matches = sum(1 for kw in keywords if kw in content_lower)
            
            if category == "high_value":
                score += matches * 0.05
            elif category == "medium_value":
                score += matches * 0.03
            else:  # basic_value
                score += matches * 0.01
        
        # セマンティック関連性（簡易版）
        semantic_bonus = self._calculate_semantic_relevance(content, query)
        score += semantic_bonus
        
        return max(0.0, min(score, 1.0))

    def _evaluate_freshness(self, content: str, metadata: Optional[Dict]) -> float:
        """新鮮度評価"""
        
        score = 0.5  # ベーススコア
        
        content_lower = content.lower()
        current_year = datetime.now().year
        
        # 時間関連キーワード
        current_indicators = [
            "2025", "latest", "recent", "current", "new", "updated",
            "just released", "announced", "this week", "this month"
        ]
        
        for indicator in current_indicators:
            if indicator in content_lower:
                if indicator == "2025":
                    score += 0.2
                elif indicator in ["latest", "recent", "current"]:
                    score += 0.15
                else:
                    score += 0.1
        
        # 過去の日付の検出（ペナルティ）
        old_years = ["2023", "2022", "2021", "2020"]
        for year in old_years:
            if year in content_lower:
                age_penalty = (current_year - int(year)) * 0.1
                score -= min(age_penalty, 0.3)
        
        # メタデータから公開日チェック
        if metadata and "published_date" in metadata:
            try:
                pub_date = metadata["published_date"]
                if isinstance(pub_date, datetime):
                    days_old = (datetime.now() - pub_date).days
                    if days_old <= 7:
                        score += 0.2
                    elif days_old <= 30:
                        score += 0.1
                    elif days_old > 365:
                        score -= 0.2
            except Exception:
                pass
        
        return max(0.0, min(score, 1.0))

    def _evaluate_depth(self, content: str) -> float:
        """詳細度評価"""
        
        score = 0.3  # ベーススコア
        
        # コンテンツ長による評価
        content_length = len(content)
        if content_length > 2000:
            score += 0.2
        elif content_length > 1000:
            score += 0.1
        elif content_length < 300:
            score -= 0.1
        
        # 技術的詳細度
        for category, patterns in self.quality_patterns.items():
            matches = sum(1 for pattern in patterns 
                         if re.search(pattern, content.lower()))
            
            if category == "technical_depth":
                score += matches * 0.08
            elif category == "practical_utility":
                score += matches * 0.06
        
        # 構造化されたコンテンツの検出
        structure_indicators = [
            r"##?\s+", r"\d+\.\s+", r"[-•*]\s+",  # 見出しやリスト
            r"```", r"`[^`]+`",  # コードブロック
            r"\[.*\]\(.*\)"  # リンク
        ]
        
        structure_score = sum(1 for pattern in structure_indicators 
                            if re.search(pattern, content))
        score += min(structure_score * 0.02, 0.15)
        
        return max(0.0, min(score, 1.0))

    def _evaluate_utility(self, content: str) -> float:
        """実用性評価"""
        
        score = 0.4  # ベーススコア
        
        content_lower = content.lower()
        
        # 実用的なキーワード
        utility_keywords = [
            "how to", "step-by-step", "tutorial", "guide", "example",
            "demo", "implementation", "setup", "installation", "configuration"
        ]
        
        utility_matches = sum(1 for kw in utility_keywords if kw in content_lower)
        score += min(utility_matches * 0.1, 0.3)
        
        # 実装可能性指標
        implementation_patterns = [
            r"npm install", r"pip install", r"git clone",
            r"api_key", r"import.*from", r"const.*=",
            r"function.*\(", r"class.*:"
        ]
        
        impl_matches = sum(1 for pattern in implementation_patterns 
                          if re.search(pattern, content))
        score += min(impl_matches * 0.05, 0.2)
        
        # 価格・利用可能性情報
        business_info = [
            r"\$\d+", r"free", r"subscription", r"pricing", 
            r"available", r"download", r"signup"
        ]
        
        business_matches = sum(1 for pattern in business_info 
                             if re.search(pattern, content_lower))
        score += min(business_matches * 0.03, 0.1)
        
        return max(0.0, min(score, 1.0))

    def _analyze_source(self, source_url: str) -> SourceAnalysis:
        """情報源分析"""
        
        if not source_url:
            return SourceAnalysis(
                source_type="unknown",
                authority_score=0.5,
                bias_indicators=[],
                fact_check_score=0.5
            )
        
        url_lower = source_url.lower()
        
        # ソースタイプ判定
        source_type = "unknown"
        authority_score = 0.5
        
        for tier, config in self.trusted_sources.items():
            for domain in config["domains"]:
                if domain in url_lower:
                    if "github" in domain or "arxiv" in domain:
                        source_type = "official"
                    elif any(news in domain for news in ["techcrunch", "wired", "verge"]):
                        source_type = "news"
                    else:
                        source_type = "blog"
                    
                    authority_score = config["authority_score"]
                    break
        
        return SourceAnalysis(
            source_type=source_type,
            authority_score=authority_score,
            bias_indicators=[],
            fact_check_score=authority_score
        )

    def _calculate_semantic_relevance(self, content: str, query: str) -> float:
        """セマンティック関連性計算（簡易版）"""
        
        # AI関連専門用語の共起分析
        ai_terms = [
            "machine learning", "deep learning", "neural network", "llm",
            "api", "sdk", "model", "training", "inference", "deployment"
        ]
        
        content_lower = content.lower()
        query_lower = query.lower()
        
        # クエリとコンテンツでの専門用語共起
        query_ai_terms = [term for term in ai_terms if term in query_lower]
        content_ai_terms = [term for term in ai_terms if term in content_lower]
        
        if not query_ai_terms:
            return 0.0
        
        # 共通する専門用語の割合
        common_terms = set(query_ai_terms) & set(content_ai_terms)
        semantic_score = len(common_terms) / len(query_ai_terms)
        
        return min(semantic_score * 0.2, 0.2)

    def _determine_quality_level(self, overall_score: float) -> QualityLevel:
        """品質レベル判定"""
        
        if overall_score >= 0.9:
            return QualityLevel.EXCEPTIONAL
        elif overall_score >= 0.8:
            return QualityLevel.HIGH
        elif overall_score >= 0.7:
            return QualityLevel.GOOD
        elif overall_score >= 0.6:
            return QualityLevel.MODERATE
        elif overall_score >= 0.5:
            return QualityLevel.LOW
        else:
            return QualityLevel.POOR

    def _analyze_quality_factors(self, credibility: float, relevance: float, 
                                freshness: float, depth: float, utility: float) -> Tuple[List[str], List[str], List[str]]:
        """品質要因分析"""
        
        strengths = []
        weaknesses = []
        recommendations = []
        
        scores = {
            "信頼性": credibility,
            "関連性": relevance, 
            "新鮮度": freshness,
            "詳細度": depth,
            "実用性": utility
        }
        
        for factor, score in scores.items():
            if score >= 0.8:
                strengths.append(f"高い{factor} (スコア: {score:.2f})")
            elif score < 0.6:
                weaknesses.append(f"低い{factor} (スコア: {score:.2f})")
                
                # 改善提案
                if factor == "信頼性":
                    recommendations.append("より信頼できるソースからの情報収集を推奨")
                elif factor == "関連性":
                    recommendations.append("検索クエリにより特化した情報の収集を推奨")
                elif factor == "新鮮度":
                    recommendations.append("より最新の情報ソースの活用を推奨")
                elif factor == "詳細度":
                    recommendations.append("技術的詳細や実装例の追加を推奨")
                elif factor == "実用性":
                    recommendations.append("実践的なガイドやサンプルの追加を推奨")
        
        return strengths, weaknesses, recommendations

    def _create_default_metrics(self) -> QualityMetrics:
        """デフォルト品質メトリクス作成"""
        
        return QualityMetrics(
            credibility_score=0.5,
            relevance_score=0.5,
            freshness_score=0.5,
            depth_score=0.5,
            utility_score=0.5,
            overall_score=0.5,
            quality_level=QualityLevel.MODERATE,
            strengths=[],
            weaknesses=["評価エラーが発生しました"],
            recommendations=["品質評価システムの確認が必要です"]
        )

    def filter_high_quality_content(self, 
                                  content_list: List[Dict], 
                                  quality_threshold: float = 0.7) -> List[Dict]:
        """高品質コンテンツのフィルタリング"""
        
        logger.info(f"🔍 品質フィルタリング開始: {len(content_list)} 件 (閾値: {quality_threshold})")
        
        high_quality_content = []
        
        for item in content_list:
            try:
                # 品質評価実行
                metrics = self.evaluate_content_quality(
                    content=item.get("content", ""),
                    source_url=item.get("url", ""),
                    query=item.get("query", ""),
                    metadata=item.get("metadata", {})
                )
                
                # 閾値チェック
                if metrics.overall_score >= quality_threshold:
                    item["quality_metrics"] = metrics
                    high_quality_content.append(item)
                    
            except Exception as e:
                logger.warning(f"品質評価スキップ: {e}")
                continue
        
        # 品質スコア順にソート
        high_quality_content.sort(
            key=lambda x: x.get("quality_metrics", self._create_default_metrics()).overall_score,
            reverse=True
        )
        
        logger.info(f"✅ 高品質コンテンツ選別完了: {len(high_quality_content)} 件")
        
        return high_quality_content

# 使用例とテスト関数
def test_quality_evaluator():
    """品質評価システムのテスト"""
    print("📊 GenSpark品質評価システム テスト")
    print("=" * 60)
    
    evaluator = GenSparkQualityEvaluator()
    
    # テストコンテンツ
    test_contents = [
        {
            "title": "Claude API 最新機能解説",
            "content": """
# Claude API 最新アップデート 2025年8月

## 新機能概要
Anthropic Claude APIに以下の新機能が追加されました：

### 1. Computer Use機能
- 画面操作の自動化が可能
- API経由でのブラウザ操作
- 料金: $15 per 1M tokens

### 2. 実装例
```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1000,
    messages=[{"role": "user", "content": "Hello, Claude!"}]
)
```

### 3. ベンチマーク結果
- コード生成: 35%向上
- 推論速度: 2倍高速化
- 正確性: 90%達成

公式ドキュメント: https://docs.anthropic.com
            """,
            "url": "https://anthropic.com/news/claude-api-update",
            "query": "Claude API 最新機能 2025"
        },
        {
            "title": "AI情報まとめ",
            "content": """
AIは最近すごく良くなった。ChatGPTとかClaudeとか色々ある。
使ってみるといいかも。詳しくは公式サイトを見て。
            """,
            "url": "https://example-blog.com/ai-summary",
            "query": "AI最新情報"
        }
    ]
    
    for i, content in enumerate(test_contents, 1):
        print(f"\n🧪 テスト {i}: {content['title']}")
        print("-" * 40)
        
        metrics = evaluator.evaluate_content_quality(
            content=content["content"],
            source_url=content["url"],
            query=content["query"]
        )
        
        print(f"📊 総合スコア: {metrics.overall_score:.3f}")
        print(f"🏆 品質レベル: {metrics.quality_level.value}")
        print(f"📈 信頼性: {metrics.credibility_score:.3f}")
        print(f"🎯 関連性: {metrics.relevance_score:.3f}")
        print(f"🔥 新鮮度: {metrics.freshness_score:.3f}")
        print(f"🔬 詳細度: {metrics.depth_score:.3f}")
        print(f"⚡ 実用性: {metrics.utility_score:.3f}")
        
        if metrics.strengths:
            print(f"✅ 強み: {', '.join(metrics.strengths[:2])}")
        if metrics.weaknesses:
            print(f"⚠️ 弱み: {', '.join(metrics.weaknesses[:2])}")

if __name__ == "__main__":
    test_quality_evaluator()