#!/usr/bin/env python3
"""Enhanced information collector for premium content generation.

Extends MultiSourceCollector with enhanced Google search, competitor analysis,
and trend analysis capabilities for high-quality premium content creation.
"""

import os
import logging
import requests
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from collections import Counter

from .multi_source_collector import MultiSourceCollector
from .google_search_enhancer import GoogleSearchEnhancer

logger = logging.getLogger(__name__)

@dataclass
class CompetitorContent:
    """競合コンテンツの情報"""
    title: str
    url: str
    snippet: str
    domain: str
    estimated_quality: int  # 0-100
    content_type: str  # "article", "tutorial", "guide", etc.
    word_count_estimate: int
    
@dataclass
class ContentGap:
    """コンテンツギャップの情報"""
    topic: str
    gap_type: str  # "missing_angle", "shallow_coverage", "outdated_info"
    opportunity_score: int  # 0-100
    suggested_approach: str
    
@dataclass
class TrendAnalysis:
    """トレンド分析結果"""
    keyword: str
    search_volume_trend: str  # "rising", "stable", "declining"
    related_keywords: List[str]
    seasonal_pattern: Optional[str]
    competition_level: str  # "low", "medium", "high"

@dataclass
class PremiumResearchData:
    """有料コンテンツ向け研究データ"""
    basic_sources: Dict[str, Any]  # 基本的な情報源
    enhanced_google_results: List[Dict[str, Any]]  # 強化されたGoogle検索結果
    competitor_analysis: List[CompetitorContent]  # 競合分析
    trend_analysis: List[TrendAnalysis]  # トレンド分析
    content_gaps: List[ContentGap]  # コンテンツギャップ
    research_depth_score: int  # 0-100
    uniqueness_opportunities: List[str]  # 独自性の機会


class EnhancedInfoCollector(MultiSourceCollector):
    """有料コンテンツ向け強化情報収集クラス"""
    
    def __init__(self, focus: str = "premium"):
        super().__init__(focus)
        self.search_depth_multiplier = 3  # 通常の3倍の深度
        self.competitor_analysis_enabled = True
        self.trend_analysis_enabled = True
        self.google_enhancer = GoogleSearchEnhancer()
        
        # 有料コンテンツ向け設定
        self.premium_search_queries = [
            "how to", "guide", "tutorial", "step by step", "complete guide",
            "advanced", "professional", "expert", "master", "ultimate"
        ]
        
        # 競合分析対象ドメイン
        self.competitor_domains = [
            "note.com", "coconala.com", "brain-market.com", "qiita.com",
            "zenn.dev", "medium.com", "dev.to", "hatena.ne.jp"
        ]
        
    def collect_premium_sources(self, topic: str, max_items_per_source: int = 15) -> PremiumResearchData:
        """有料コンテンツ向け深度情報収集"""
        logger.info(f"Starting premium research collection for topic: {topic}")
        
        # 基本的な情報収集（通常の3倍の量）
        enhanced_max_items = max_items_per_source * self.search_depth_multiplier
        basic_sources = self.collect_all_sources(enhanced_max_items)
        
        # 強化されたGoogle検索
        enhanced_google_results = self._perform_enhanced_google_search(topic)
        
        # 競合コンテンツ分析
        competitor_analysis = self._analyze_competitors(topic) if self.competitor_analysis_enabled else []
        
        # トレンド分析
        trend_analysis = self._analyze_trends(topic) if self.trend_analysis_enabled else []
        
        # コンテンツギャップ分析
        content_gaps = self._extract_content_gaps(competitor_analysis, enhanced_google_results)
        
        # 独自性の機会を特定
        uniqueness_opportunities = self._identify_uniqueness_opportunities(
            competitor_analysis, content_gaps, trend_analysis
        )
        
        # 研究深度スコア算出
        research_depth_score = self._calculate_research_depth_score(
            basic_sources, enhanced_google_results, competitor_analysis, trend_analysis
        )
        
        return PremiumResearchData(
            basic_sources=basic_sources,
            enhanced_google_results=enhanced_google_results,
            competitor_analysis=competitor_analysis,
            trend_analysis=trend_analysis,
            content_gaps=content_gaps,
            research_depth_score=research_depth_score,
            uniqueness_opportunities=uniqueness_opportunities
        )
    
    def _perform_enhanced_google_search(self, topic: str) -> List[Dict[str, Any]]:
        """強化されたGoogle検索（3倍の深度）"""
        logger.info("Performing enhanced Google search with 3x depth")
        
        if not self.google_enhancer.enabled:
            logger.warning("Google search enhancer not available")
            return []
        
        all_results = []
        
        # 1. 基本トピック検索
        basic_queries = [
            f"{topic}",
            f"{topic} 2025",
            f"{topic} 最新",
            f"{topic} 完全ガイド"
        ]
        
        # 2. 有料コンテンツ向けクエリ
        premium_queries = []
        for modifier in self.premium_search_queries:
            premium_queries.append(f"{modifier} {topic}")
            premium_queries.append(f"{topic} {modifier}")
        
        # 3. 競合プラットフォーム特化検索
        platform_queries = []
        for domain in self.competitor_domains:
            platform_queries.append(f"site:{domain} {topic}")
        
        # 全クエリを実行
        all_queries = basic_queries + premium_queries[:10] + platform_queries[:5]
        
        for query in all_queries:
            try:
                results = self.google_enhancer._search_google(query, num_results=5)
                for result in results:
                    result['search_query'] = query
                    result['search_type'] = self._classify_search_type(query)
                all_results.extend(results)
                
                # API制限を考慮した待機
                time.sleep(0.1)
                
            except Exception as e:
                logger.warning(f"Enhanced Google search failed for query '{query}': {e}")
                continue
        
        # 重複除去とスコアリング
        unique_results = self._deduplicate_and_score_results(all_results)
        
        logger.info(f"Enhanced Google search completed: {len(unique_results)} unique results")
        return unique_results[:50]  # 上位50件を返す
    
    def _analyze_competitors(self, topic: str) -> List[CompetitorContent]:
        """競合コンテンツ分析"""
        logger.info("Analyzing competitor content")
        
        competitors = []
        
        # 競合プラットフォームでの検索
        for domain in self.competitor_domains:
            try:
                query = f"site:{domain} {topic}"
                results = self.google_enhancer._search_google(query, num_results=3)
                
                for result in results:
                    competitor = CompetitorContent(
                        title=result.get('title', ''),
                        url=result.get('link', ''),
                        snippet=result.get('snippet', ''),
                        domain=domain,
                        estimated_quality=self._estimate_content_quality(result),
                        content_type=self._classify_content_type(result.get('title', '')),
                        word_count_estimate=self._estimate_word_count(result.get('snippet', ''))
                    )
                    competitors.append(competitor)
                
                time.sleep(0.1)  # API制限対応
                
            except Exception as e:
                logger.warning(f"Competitor analysis failed for domain {domain}: {e}")
                continue
        
        # 品質スコアでソート
        competitors.sort(key=lambda x: x.estimated_quality, reverse=True)
        
        logger.info(f"Competitor analysis completed: {len(competitors)} competitors found")
        return competitors[:20]  # 上位20件を返す
    
    def _analyze_trends(self, topic: str) -> List[TrendAnalysis]:
        """トレンド分析（検索ボリューム・関連キーワード分析）"""
        logger.info("Analyzing trends and related keywords")
        
        trends = []
        
        # 基本キーワードの分析
        base_keywords = [topic] + self._extract_related_keywords(topic)
        
        for keyword in base_keywords[:10]:  # 上位10キーワードを分析
            try:
                # Google検索結果から関連キーワードを抽出
                search_results = self.google_enhancer._search_google(f"{keyword} 関連", num_results=5)
                related_keywords = self._extract_keywords_from_results(search_results)
                
                # トレンド情報を推定
                trend = TrendAnalysis(
                    keyword=keyword,
                    search_volume_trend=self._estimate_search_trend(keyword, search_results),
                    related_keywords=related_keywords,
                    seasonal_pattern=self._detect_seasonal_pattern(keyword),
                    competition_level=self._estimate_competition_level(keyword, search_results)
                )
                trends.append(trend)
                
                time.sleep(0.1)  # API制限対応
                
            except Exception as e:
                logger.warning(f"Trend analysis failed for keyword '{keyword}': {e}")
                continue
        
        logger.info(f"Trend analysis completed: {len(trends)} trends analyzed")
        return trends
    
    def _extract_content_gaps(self, competitors: List[CompetitorContent], 
                            google_results: List[Dict[str, Any]]) -> List[ContentGap]:
        """コンテンツギャップ分析"""
        logger.info("Extracting content gaps")
        
        gaps = []
        
        # 競合コンテンツの分析
        competitor_topics = [comp.title.lower() for comp in competitors]
        competitor_types = [comp.content_type for comp in competitors]
        
        # 不足しているコンテンツタイプを特定
        all_content_types = ["tutorial", "guide", "case_study", "comparison", "review", "tips"]
        missing_types = [ct for ct in all_content_types if ct not in competitor_types]
        
        for missing_type in missing_types:
            gap = ContentGap(
                topic=f"{missing_type} content for the topic",
                gap_type="missing_angle",
                opportunity_score=80,
                suggested_approach=f"Create comprehensive {missing_type} content"
            )
            gaps.append(gap)
        
        # 浅い内容のコンテンツを特定
        shallow_competitors = [comp for comp in competitors if comp.word_count_estimate < 1000]
        if len(shallow_competitors) > len(competitors) * 0.7:  # 70%以上が浅い内容
            gap = ContentGap(
                topic="in-depth comprehensive content",
                gap_type="shallow_coverage",
                opportunity_score=90,
                suggested_approach="Create detailed, comprehensive content with practical examples"
            )
            gaps.append(gap)
        
        # 古い情報のコンテンツを特定
        current_year = datetime.now().year
        outdated_indicators = ["2023", "2022", "2021", str(current_year - 1)]
        
        outdated_count = 0
        for result in google_results:
            snippet = result.get('snippet', '').lower()
            if any(indicator in snippet for indicator in outdated_indicators):
                outdated_count += 1
        
        if outdated_count > len(google_results) * 0.5:  # 50%以上が古い情報
            gap = ContentGap(
                topic="updated current information",
                gap_type="outdated_info",
                opportunity_score=85,
                suggested_approach="Focus on 2025 updates and latest developments"
            )
            gaps.append(gap)
        
        logger.info(f"Content gap analysis completed: {len(gaps)} gaps identified")
        return gaps
    
    def _identify_uniqueness_opportunities(self, competitors: List[CompetitorContent],
                                         gaps: List[ContentGap],
                                         trends: List[TrendAnalysis]) -> List[str]:
        """独自性の機会を特定"""
        opportunities = []
        
        # ギャップベースの機会
        for gap in gaps:
            if gap.opportunity_score > 75:
                opportunities.append(f"Address {gap.topic} - {gap.suggested_approach}")
        
        # トレンドベースの機会
        rising_trends = [t for t in trends if t.search_volume_trend == "rising"]
        for trend in rising_trends[:3]:
            opportunities.append(f"Capitalize on rising trend: {trend.keyword}")
        
        # 競合分析ベースの機会
        low_quality_competitors = [c for c in competitors if c.estimated_quality < 60]
        if len(low_quality_competitors) > len(competitors) * 0.5:
            opportunities.append("Create higher quality content than existing competitors")
        
        # 独自の視点の提案
        unique_angles = [
            "Provide insider industry perspective",
            "Include real-world case studies and examples",
            "Offer step-by-step implementation guides",
            "Add personal experience and lessons learned",
            "Include tools and resources recommendations"
        ]
        
        opportunities.extend(unique_angles[:3])
        
        return opportunities[:10]  # 上位10の機会を返す
    
    def _calculate_research_depth_score(self, basic_sources: Dict[str, Any],
                                      google_results: List[Dict[str, Any]],
                                      competitors: List[CompetitorContent],
                                      trends: List[TrendAnalysis]) -> int:
        """研究深度スコア算出"""
        score = 0
        
        # 基本情報源のスコア (30点満点)
        basic_count = sum(len(source) if isinstance(source, list) else 0 
                         for source in basic_sources.values() if isinstance(source, list))
        score += min(30, basic_count * 2)
        
        # Google検索結果のスコア (25点満点)
        score += min(25, len(google_results))
        
        # 競合分析のスコア (25点満点)
        score += min(25, len(competitors) * 2)
        
        # トレンド分析のスコア (20点満点)
        score += min(20, len(trends) * 3)
        
        return min(100, score)
    
    # ヘルパーメソッド
    def _classify_search_type(self, query: str) -> str:
        """検索クエリのタイプを分類"""
        if "site:" in query:
            return "platform_specific"
        elif any(modifier in query for modifier in self.premium_search_queries):
            return "premium_content"
        elif "2025" in query or "最新" in query:
            return "current_info"
        else:
            return "basic"
    
    def _deduplicate_and_score_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """結果の重複除去とスコアリング"""
        seen_urls = set()
        unique_results = []
        
        for result in results:
            url = result.get('link', '')
            if url in seen_urls:
                continue
            seen_urls.add(url)
            
            # スコアを追加
            result['relevance_score'] = self._calculate_relevance_score(result)
            unique_results.append(result)
        
        # スコアでソート
        unique_results.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
        return unique_results
    
    def _calculate_relevance_score(self, result: Dict[str, Any]) -> int:
        """関連性スコアを計算"""
        score = 50  # ベーススコア
        
        title = result.get('title', '').lower()
        snippet = result.get('snippet', '').lower()
        
        # 有料コンテンツ向けキーワードのボーナス
        for keyword in self.premium_search_queries:
            if keyword in title:
                score += 10
            if keyword in snippet:
                score += 5
        
        # 競合プラットフォームのボーナス
        url = result.get('link', '')
        for domain in self.competitor_domains:
            if domain in url:
                score += 15
                break
        
        # 最新情報のボーナス
        if "2025" in title or "2025" in snippet:
            score += 20
        
        return min(100, score)
    
    def _estimate_content_quality(self, result: Dict[str, Any]) -> int:
        """コンテンツ品質を推定"""
        score = 50  # ベーススコア
        
        title = result.get('title', '')
        snippet = result.get('snippet', '')
        
        # タイトルの長さと詳細度
        if len(title) > 30:
            score += 10
        if len(title) > 50:
            score += 10
        
        # スニペットの情報量
        if len(snippet) > 100:
            score += 10
        if len(snippet) > 150:
            score += 10
        
        # 品質指標キーワード
        quality_indicators = ["完全", "詳細", "徹底", "実践", "具体的", "step", "guide"]
        for indicator in quality_indicators:
            if indicator in title.lower() or indicator in snippet.lower():
                score += 5
        
        return min(100, score)
    
    def _classify_content_type(self, title: str) -> str:
        """コンテンツタイプを分類"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ["how to", "方法", "やり方"]):
            return "tutorial"
        elif any(word in title_lower for word in ["guide", "ガイド", "完全"]):
            return "guide"
        elif any(word in title_lower for word in ["比較", "comparison", "vs"]):
            return "comparison"
        elif any(word in title_lower for word in ["レビュー", "review", "評価"]):
            return "review"
        elif any(word in title_lower for word in ["tips", "コツ", "ポイント"]):
            return "tips"
        elif any(word in title_lower for word in ["事例", "case", "例"]):
            return "case_study"
        else:
            return "article"
    
    def _estimate_word_count(self, snippet: str) -> int:
        """スニペットから記事の文字数を推定"""
        snippet_length = len(snippet)
        
        # スニペットの長さから推定（経験的な値）
        if snippet_length < 50:
            return 500
        elif snippet_length < 100:
            return 1000
        elif snippet_length < 150:
            return 2000
        else:
            return 3000
    
    def _extract_related_keywords(self, topic: str) -> List[str]:
        """トピックから関連キーワードを抽出"""
        # 基本的な関連キーワード生成
        related = []
        
        # 修飾語を追加
        modifiers = ["最新", "2025", "完全", "詳細", "実践", "初心者", "上級者"]
        for modifier in modifiers:
            related.append(f"{modifier} {topic}")
        
        # 関連語を追加
        suffixes = ["方法", "やり方", "コツ", "ポイント", "ガイド", "入門"]
        for suffix in suffixes:
            related.append(f"{topic} {suffix}")
        
        return related[:10]
    
    def _extract_keywords_from_results(self, results: List[Dict[str, Any]]) -> List[str]:
        """検索結果からキーワードを抽出"""
        all_text = ""
        for result in results:
            all_text += f" {result.get('title', '')} {result.get('snippet', '')}"
        
        # 簡単なキーワード抽出（実際にはより高度な処理が必要）
        words = all_text.lower().split()
        word_counts = Counter(words)
        
        # 一般的な単語を除外
        stop_words = {"の", "に", "は", "を", "が", "で", "と", "から", "まで", "について", 
                     "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"}
        
        keywords = []
        for word, count in word_counts.most_common(20):
            if len(word) > 2 and word not in stop_words and count > 1:
                keywords.append(word)
        
        return keywords[:10]
    
    def _estimate_search_trend(self, keyword: str, results: List[Dict[str, Any]]) -> str:
        """検索トレンドを推定"""
        # 結果の数と新しさから推定
        recent_count = 0
        total_count = len(results)
        
        for result in results:
            snippet = result.get('snippet', '')
            if "2025" in snippet or "最新" in snippet or "新しい" in snippet:
                recent_count += 1
        
        if recent_count > total_count * 0.7:
            return "rising"
        elif recent_count > total_count * 0.3:
            return "stable"
        else:
            return "declining"
    
    def _detect_seasonal_pattern(self, keyword: str) -> Optional[str]:
        """季節パターンを検出"""
        seasonal_keywords = {
            "春": ["新年度", "入学", "就職", "新生活"],
            "夏": ["夏休み", "旅行", "海", "祭り"],
            "秋": ["紅葉", "読書", "スポーツ", "食欲"],
            "冬": ["年末", "クリスマス", "正月", "忘年会"]
        }
        
        keyword_lower = keyword.lower()
        for season, patterns in seasonal_keywords.items():
            if any(pattern in keyword_lower for pattern in patterns):
                return season
        
        return None
    
    def _estimate_competition_level(self, keyword: str, results: List[Dict[str, Any]]) -> str:
        """競合レベルを推定"""
        # 結果の質と量から推定
        high_quality_count = 0
        
        for result in results:
            title = result.get('title', '')
            if any(domain in result.get('link', '') for domain in self.competitor_domains):
                high_quality_count += 1
        
        competition_ratio = high_quality_count / max(1, len(results))
        
        if competition_ratio > 0.7:
            return "high"
        elif competition_ratio > 0.3:
            return "medium"
        else:
            return "low"