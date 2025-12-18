"""
価格推奨システム

コンテンツの価値分析に基づいて適切な販売価格を推奨するシステム。
文字数・品質・独自性・専門性を総合的に評価し、100円〜1000円の範囲で価格を提案する。
"""

import json
import re
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

from .quality_assessor import QualityScore, QualityAssessor


@dataclass
class MarketPrice:
    """市場価格情報"""
    platform: str           # プラットフォーム名
    content_type: str       # コンテンツタイプ
    price_range: Tuple[int, int]  # 価格帯 (最小, 最大)
    average_price: int      # 平均価格
    word_count_range: Tuple[int, int]  # 文字数範囲
    quality_level: str      # 品質レベル


@dataclass
class PriceFactors:
    """価格決定要因"""
    word_count_score: int       # 文字数スコア (0-25点)
    quality_score: int          # 品質スコア (0-25点)
    originality_score: int      # 独自性スコア (0-25点)
    expertise_score: int        # 専門性スコア (0-25点)
    total_score: int           # 総合スコア (0-100点)
    base_price: int            # 基準価格
    adjustments: Dict[str, int]  # 調整要因


@dataclass
class PriceRecommendation:
    """価格推奨結果"""
    recommended_price: int                    # 推奨価格
    price_range: Tuple[int, int]             # 推奨価格帯
    confidence_level: str                     # 信頼度 (high, medium, low)
    reasoning: str                           # 価格設定理由
    market_comparison: List[MarketPrice]     # 市場価格比較
    value_justification: str                 # 価値正当化
    price_factors: PriceFactors             # 価格決定要因
    alternative_prices: Dict[str, int]       # 代替価格提案
    recommendation_timestamp: datetime       # 推奨日時


class PriceRecommender:
    """価格推奨システム"""
    
    def __init__(self):
        """初期化"""
        self.quality_assessor = QualityAssessor(use_ai_evaluation=True)
        
        # 価格設定基準
        self.price_range = (100, 1000)  # 100円〜1000円
        self.base_price = 300           # 基準価格
        
        # 価格決定要因の重み
        self.price_weights = {
            "word_count": 0.25,    # 文字数
            "quality": 0.30,       # 品質
            "originality": 0.25,   # 独自性
            "expertise": 0.20      # 専門性
        }
        
        # 市場価格データベース
        self.market_prices = self._initialize_market_prices()
        
        # 価格調整要因
        self.price_adjustments = {
            "premium_topic": 100,      # プレミアムトピック
            "high_demand": 50,         # 高需要
            "seasonal_bonus": 30,      # 季節ボーナス
            "beginner_friendly": -50,  # 初心者向け
            "oversaturated": -100,     # 市場飽和
            "niche_topic": 150        # ニッチトピック
        }
    
    def recommend_price(self, content: str, topic: str = "", 
                       platform: str = "note", 
                       quality_score: Optional[QualityScore] = None) -> PriceRecommendation:
        """
        コンテンツの価格推奨
        
        Args:
            content: 評価対象のコンテンツ
            topic: コンテンツのトピック
            platform: 販売プラットフォーム
            quality_score: 既存の品質スコア（省略時は自動評価）
            
        Returns:
            PriceRecommendation: 価格推奨結果
        """
        print("💰 価格推奨分析を開始...")
        
        # 品質評価（未提供の場合）
        if quality_score is None:
            assessment_result = self.quality_assessor.assess_content_quality(content, topic)
            quality_score = assessment_result.quality_score
        
        # 価格決定要因の分析
        price_factors = self._analyze_price_factors(content, topic, quality_score)
        
        # 基準価格の計算
        base_price = self._calculate_base_price(price_factors)
        
        # 市場調整
        market_adjusted_price = self._apply_market_adjustments(
            base_price, topic, platform, len(content)
        )
        
        # 最終価格の決定
        final_price = self._finalize_price(market_adjusted_price)
        
        # 価格帯の設定
        price_range = self._calculate_price_range(final_price)
        
        # 信頼度の評価
        confidence_level = self._assess_confidence(price_factors, quality_score)
        
        # 市場比較データの取得
        market_comparison = self._get_market_comparison(platform, topic, len(content))
        
        # 推奨理由の生成
        reasoning = self._generate_pricing_reasoning(price_factors, quality_score, final_price)
        
        # 価値正当化の生成
        value_justification = self._generate_value_justification(content, quality_score, final_price)
        
        # 代替価格の提案
        alternative_prices = self._generate_alternative_prices(final_price, price_factors)
        
        recommendation = PriceRecommendation(
            recommended_price=final_price,
            price_range=price_range,
            confidence_level=confidence_level,
            reasoning=reasoning,
            market_comparison=market_comparison,
            value_justification=value_justification,
            price_factors=price_factors,
            alternative_prices=alternative_prices,
            recommendation_timestamp=datetime.now()
        )
        
        print(f"✅ 価格推奨完了 - 推奨価格: {final_price}円 (信頼度: {confidence_level})")
        return recommendation
    
    def _analyze_price_factors(self, content: str, topic: str, 
                              quality_score: QualityScore) -> PriceFactors:
        """価格決定要因の分析"""
        print("📊 価格決定要因を分析中...")
        
        # 文字数スコア (0-25点)
        word_count = len(content)
        word_count_score = self._calculate_word_count_score(word_count)
        
        # 品質スコア (0-25点) - 総合品質スコアを25点満点に変換
        quality_score_normalized = int(quality_score.total * 0.25)
        
        # 独自性スコア (0-25点)
        originality_score_normalized = int(quality_score.originality * 0.25)
        
        # 専門性スコア (0-25点)
        expertise_score = self._calculate_expertise_score(content, topic)
        
        # 総合スコア
        total_score = (
            word_count_score * self.price_weights["word_count"] +
            quality_score_normalized * self.price_weights["quality"] +
            originality_score_normalized * self.price_weights["originality"] +
            expertise_score * self.price_weights["expertise"]
        ) * 4  # 100点満点に変換
        
        # 調整要因の分析
        adjustments = self._analyze_adjustments(content, topic)
        
        return PriceFactors(
            word_count_score=word_count_score,
            quality_score=quality_score_normalized,
            originality_score=originality_score_normalized,
            expertise_score=expertise_score,
            total_score=int(total_score),
            base_price=self.base_price,
            adjustments=adjustments
        )
    
    def _calculate_word_count_score(self, word_count: int) -> int:
        """文字数スコア計算 (0-25点)"""
        if word_count >= 5000:
            return 25
        elif word_count >= 4000:
            return 22
        elif word_count >= 3000:
            return 20
        elif word_count >= 2000:
            return 15
        elif word_count >= 1000:
            return 10
        else:
            return 5
    
    def _calculate_expertise_score(self, content: str, topic: str) -> int:
        """専門性スコア計算 (0-25点)"""
        score = 10  # ベーススコア
        
        # 専門用語の使用頻度
        technical_terms = len(re.findall(
            r'AI|機械学習|ディープラーニング|API|システム|アルゴリズム|データベース|'
            r'フレームワーク|ライブラリ|プログラミング|開発|設計|アーキテクチャ',
            content, re.IGNORECASE
        ))
        score += min(8, technical_terms)
        
        # 具体的な数値・データの使用
        data_usage = len(re.findall(r'\d+%|\d+円|\d+年|\d+月|\d+日|\d+時間', content))
        score += min(4, data_usage)
        
        # 専門的な説明・解説
        explanation_keywords = len(re.findall(
            r'仕組み|原理|理論|メカニズム|構造|プロセス|手法|技術',
            content
        ))
        score += min(3, explanation_keywords)
        
        return min(25, score)
    
    def _analyze_adjustments(self, content: str, topic: str) -> Dict[str, int]:
        """価格調整要因の分析"""
        adjustments = {}
        
        # プレミアムトピックの判定
        premium_keywords = ['AI', '機械学習', '投資', 'ビジネス', 'マーケティング', '副業']
        if any(keyword in topic for keyword in premium_keywords):
            adjustments['premium_topic'] = self.price_adjustments['premium_topic']
        
        # ニッチトピックの判定
        niche_keywords = ['専門', '上級', 'プロ', 'エキスパート', '高度']
        if any(keyword in topic for keyword in niche_keywords):
            adjustments['niche_topic'] = self.price_adjustments['niche_topic']
        
        # 初心者向けの判定
        beginner_keywords = ['初心者', '入門', '基礎', '簡単', 'はじめて']
        if any(keyword in topic or keyword in content[:500] for keyword in beginner_keywords):
            adjustments['beginner_friendly'] = self.price_adjustments['beginner_friendly']
        
        return adjustments
    
    def _calculate_base_price(self, price_factors: PriceFactors) -> int:
        """基準価格の計算"""
        # スコアベースの価格計算
        score_multiplier = price_factors.total_score / 100
        base_price = int(self.base_price * (0.5 + score_multiplier))
        
        return max(self.price_range[0], min(self.price_range[1], base_price))
    
    def _apply_market_adjustments(self, base_price: int, topic: str, 
                                platform: str, word_count: int) -> int:
        """市場調整の適用"""
        adjusted_price = base_price
        
        # プラットフォーム別調整
        platform_adjustments = {
            "note": 1.0,      # 基準
            "coconala": 1.2,  # 20%アップ
            "brain": 1.1      # 10%アップ
        }
        
        adjusted_price = int(adjusted_price * platform_adjustments.get(platform, 1.0))
        
        # 市場価格との比較調整
        market_prices = self._get_market_comparison(platform, topic, word_count)
        if market_prices:
            avg_market_price = sum(mp.average_price for mp in market_prices) / len(market_prices)
            # 市場価格の±20%以内に調整
            if adjusted_price > avg_market_price * 1.2:
                adjusted_price = int(avg_market_price * 1.2)
            elif adjusted_price < avg_market_price * 0.8:
                adjusted_price = int(avg_market_price * 0.8)
        
        return adjusted_price
    
    def _finalize_price(self, price: int) -> int:
        """最終価格の決定（100円単位に丸める）"""
        # 100円単位に丸める
        rounded_price = round(price / 100) * 100
        
        # 範囲内に収める
        return max(self.price_range[0], min(self.price_range[1], rounded_price))
    
    def _calculate_price_range(self, recommended_price: int) -> Tuple[int, int]:
        """推奨価格帯の計算"""
        lower_bound = max(self.price_range[0], int(recommended_price * 0.8))
        upper_bound = min(self.price_range[1], int(recommended_price * 1.2))
        
        # 100円単位に丸める
        lower_bound = round(lower_bound / 100) * 100
        upper_bound = round(upper_bound / 100) * 100
        
        return (lower_bound, upper_bound)
    
    def _assess_confidence(self, price_factors: PriceFactors, 
                          quality_score: QualityScore) -> str:
        """信頼度の評価"""
        # 品質スコアが高く、各要因が均等に高い場合は高信頼度
        if (quality_score.total >= 80 and 
            price_factors.word_count_score >= 20 and
            price_factors.expertise_score >= 15):
            return "high"
        elif (quality_score.total >= 70 and 
              price_factors.total_score >= 60):
            return "medium"
        else:
            return "low"
    
    def _get_market_comparison(self, platform: str, topic: str, 
                              word_count: int) -> List[MarketPrice]:
        """市場価格比較データの取得"""
        relevant_prices = []
        
        for market_price in self.market_prices:
            # プラットフォームマッチ
            if market_price.platform == platform:
                # 文字数範囲マッチ
                if (market_price.word_count_range[0] <= word_count <= 
                    market_price.word_count_range[1]):
                    relevant_prices.append(market_price)
        
        return relevant_prices[:3]  # 上位3件を返す
    
    def _generate_pricing_reasoning(self, price_factors: PriceFactors, 
                                   quality_score: QualityScore, 
                                   final_price: int) -> str:
        """価格設定理由の生成"""
        reasoning_parts = []
        
        # 品質スコアに基づく理由
        if quality_score.total >= 85:
            reasoning_parts.append("非常に高い品質スコア（85点以上）")
        elif quality_score.total >= 75:
            reasoning_parts.append("高い品質スコア（75点以上）")
        
        # 文字数に基づく理由
        if price_factors.word_count_score >= 22:
            reasoning_parts.append("十分な文字数（4000文字以上）")
        elif price_factors.word_count_score >= 20:
            reasoning_parts.append("適切な文字数（3000文字以上）")
        
        # 専門性に基づく理由
        if price_factors.expertise_score >= 20:
            reasoning_parts.append("高い専門性")
        
        # 独自性に基づく理由
        if price_factors.originality_score >= 20:
            reasoning_parts.append("優れた独自性")
        
        # 調整要因
        for adjustment, value in price_factors.adjustments.items():
            if value > 0:
                reasoning_parts.append(f"{adjustment}による価格上昇")
            elif value < 0:
                reasoning_parts.append(f"{adjustment}による価格調整")
        
        if reasoning_parts:
            return f"{final_price}円の価格設定理由: " + "、".join(reasoning_parts)
        else:
            return f"基準価格{self.base_price}円をベースに、コンテンツの総合評価により{final_price}円を推奨"
    
    def _generate_value_justification(self, content: str, quality_score: QualityScore, 
                                    price: int) -> str:
        """価値正当化の生成"""
        justifications = []
        
        # 実用性の価値
        if quality_score.practicality >= 80:
            justifications.append("即座に実践可能な具体的手順を提供")
        
        # 独自性の価値
        if quality_score.originality >= 75:
            justifications.append("他では得られない独自の洞察・視点を提供")
        
        # 専門性の価値
        expertise_keywords = len(re.findall(
            r'専門|エキスパート|プロ|上級|高度', content
        ))
        if expertise_keywords >= 3:
            justifications.append("専門的な知識・スキルを体系的に学習可能")
        
        # 問題解決の価値
        problem_solving = len(re.findall(
            r'解決|改善|効果|成果|結果|メリット', content
        ))
        if problem_solving >= 5:
            justifications.append("具体的な問題解決策を提供")
        
        # 時間節約の価値
        time_saving = len(re.findall(
            r'時短|効率|簡単|便利|すぐに|即座に', content
        ))
        if time_saving >= 3:
            justifications.append("時間とコストの大幅な節約を実現")
        
        if justifications:
            return f"{price}円の価値: " + "、".join(justifications)
        else:
            return f"高品質なコンテンツとして{price}円の価値を提供"
    
    def _generate_alternative_prices(self, recommended_price: int, 
                                   price_factors: PriceFactors) -> Dict[str, int]:
        """代替価格の提案"""
        alternatives = {}
        
        # 保守的価格（20%減）
        alternatives["conservative"] = max(
            self.price_range[0], 
            round((recommended_price * 0.8) / 100) * 100
        )
        
        # 積極的価格（20%増）
        alternatives["aggressive"] = min(
            self.price_range[1], 
            round((recommended_price * 1.2) / 100) * 100
        )
        
        # 品質重視価格
        if price_factors.quality_score >= 20:
            alternatives["quality_focused"] = min(
                self.price_range[1], 
                round((recommended_price * 1.15) / 100) * 100
            )
        
        # ボリューム重視価格
        if price_factors.word_count_score >= 22:
            alternatives["volume_focused"] = min(
                self.price_range[1], 
                round((recommended_price * 1.1) / 100) * 100
            )
        
        return alternatives
    
    def _initialize_market_prices(self) -> List[MarketPrice]:
        """市場価格データベースの初期化"""
        return [
            # note プラットフォーム
            MarketPrice(
                platform="note",
                content_type="how_to",
                price_range=(200, 500),
                average_price=350,
                word_count_range=(2000, 4000),
                quality_level="standard"
            ),
            MarketPrice(
                platform="note",
                content_type="comprehensive_guide",
                price_range=(400, 800),
                average_price=600,
                word_count_range=(3000, 6000),
                quality_level="high"
            ),
            MarketPrice(
                platform="note",
                content_type="case_study",
                price_range=(300, 600),
                average_price=450,
                word_count_range=(2500, 5000),
                quality_level="standard"
            ),
            
            # ココナラ プラットフォーム
            MarketPrice(
                platform="coconala",
                content_type="how_to",
                price_range=(300, 700),
                average_price=500,
                word_count_range=(2000, 4000),
                quality_level="standard"
            ),
            MarketPrice(
                platform="coconala",
                content_type="comprehensive_guide",
                price_range=(500, 1000),
                average_price=750,
                word_count_range=(3000, 6000),
                quality_level="high"
            ),
            
            # Brain プラットフォーム
            MarketPrice(
                platform="brain",
                content_type="how_to",
                price_range=(250, 600),
                average_price=425,
                word_count_range=(2000, 4000),
                quality_level="standard"
            ),
            MarketPrice(
                platform="brain",
                content_type="comprehensive_guide",
                price_range=(450, 900),
                average_price=675,
                word_count_range=(3000, 6000),
                quality_level="high"
            )
        ]
    
    def analyze_market_trends(self, topic: str, platform: str = "note") -> Dict[str, Any]:
        """市場トレンド分析"""
        print("📈 市場トレンドを分析中...")
        
        # 関連する市場価格データを取得
        relevant_prices = [
            mp for mp in self.market_prices 
            if mp.platform == platform
        ]
        
        if not relevant_prices:
            return {"error": "市場データが不足しています"}
        
        # 平均価格の計算
        avg_price = sum(mp.average_price for mp in relevant_prices) / len(relevant_prices)
        
        # 価格帯の分析
        min_price = min(mp.price_range[0] for mp in relevant_prices)
        max_price = max(mp.price_range[1] for mp in relevant_prices)
        
        # トレンド分析結果
        trend_analysis = {
            "platform": platform,
            "average_market_price": int(avg_price),
            "price_range": (min_price, max_price),
            "market_segments": len(relevant_prices),
            "recommendations": {
                "entry_level": int(avg_price * 0.7),
                "standard": int(avg_price),
                "premium": int(avg_price * 1.3)
            },
            "market_insights": self._generate_market_insights(relevant_prices, topic)
        }
        
        return trend_analysis
    
    def _generate_market_insights(self, market_prices: List[MarketPrice], 
                                 topic: str) -> List[str]:
        """市場インサイトの生成"""
        insights = []
        
        # 価格帯の分析
        high_end_count = sum(1 for mp in market_prices if mp.average_price >= 600)
        if high_end_count > len(market_prices) * 0.5:
            insights.append("高価格帯のコンテンツが市場の主流となっています")
        
        # 文字数と価格の相関
        long_content_prices = [
            mp.average_price for mp in market_prices 
            if mp.word_count_range[1] >= 4000
        ]
        if long_content_prices:
            avg_long_price = sum(long_content_prices) / len(long_content_prices)
            insights.append(f"長文コンテンツ（4000文字以上）の平均価格は{int(avg_long_price)}円です")
        
        # 品質レベル別の価格差
        high_quality_prices = [
            mp.average_price for mp in market_prices 
            if mp.quality_level == "high"
        ]
        standard_quality_prices = [
            mp.average_price for mp in market_prices 
            if mp.quality_level == "standard"
        ]
        
        if high_quality_prices and standard_quality_prices:
            price_diff = (sum(high_quality_prices) / len(high_quality_prices) - 
                         sum(standard_quality_prices) / len(standard_quality_prices))
            insights.append(f"高品質コンテンツは標準品質より平均{int(price_diff)}円高く設定されています")
        
        return insights
    
    def export_price_analysis(self, recommendation: PriceRecommendation, 
                            output_path: str) -> None:
        """価格分析レポートのエクスポート"""
        report = {
            "price_recommendation": {
                "recommended_price": recommendation.recommended_price,
                "price_range": recommendation.price_range,
                "confidence_level": recommendation.confidence_level,
                "recommendation_date": recommendation.recommendation_timestamp.isoformat()
            },
            "price_factors": {
                "word_count_score": recommendation.price_factors.word_count_score,
                "quality_score": recommendation.price_factors.quality_score,
                "originality_score": recommendation.price_factors.originality_score,
                "expertise_score": recommendation.price_factors.expertise_score,
                "total_score": recommendation.price_factors.total_score,
                "adjustments": recommendation.price_factors.adjustments
            },
            "market_analysis": {
                "market_comparison": [
                    {
                        "platform": mp.platform,
                        "content_type": mp.content_type,
                        "average_price": mp.average_price,
                        "price_range": mp.price_range
                    }
                    for mp in recommendation.market_comparison
                ],
                "alternative_prices": recommendation.alternative_prices
            },
            "justification": {
                "reasoning": recommendation.reasoning,
                "value_justification": recommendation.value_justification
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"💰 価格分析レポートを保存: {output_path}")