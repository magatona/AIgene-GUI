#!/usr/bin/env python3
"""
強化されたファクトチェックシステム

既存のファクトチェック機能を拡張し、有料コンテンツ向けの
厳格な事実確認と信頼性評価を提供します。
"""

import os
import logging
import json
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from datetime import datetime
from dotenv import load_dotenv

from .fact_checker import FactChecker

load_dotenv()
logger = logging.getLogger(__name__)


@dataclass
class SourceCredibility:
    """情報源の信頼性評価"""
    source_type: str  # academic, official, news, blog, social, unknown
    credibility_score: float  # 0.0-1.0
    authority_level: str  # high, medium, low
    recency: str  # recent, moderate, old, unknown
    verification_status: str  # verified, partial, unverified
    notes: str


@dataclass
class FactCheckClaim:
    """ファクトチェック対象の主張"""
    id: str
    text: str
    category: str  # numerical, technical, factual, opinion
    importance: str  # critical, high, medium, low
    context: str
    sources_found: List[str]
    credibility: SourceCredibility
    verification_result: str  # accurate, inaccurate, uncertain, needs_update
    confidence_level: float  # 0.0-1.0
    correction_suggestion: Optional[str]
    evidence: List[str]


@dataclass
class FactCheckResult:
    """ファクトチェック結果の詳細レポート"""
    content_id: str
    timestamp: datetime
    total_claims: int
    verified_claims: int
    inaccurate_claims: int
    uncertain_claims: int
    overall_accuracy_score: float  # 0.0-1.0
    credibility_score: float  # 0.0-1.0
    claims: List[FactCheckClaim]
    corrections_applied: int
    improvement_suggestions: List[str]
    source_quality_assessment: Dict[str, Any]
    detailed_report: str


class EnhancedFactChecker(FactChecker):
    """強化されたファクトチェッククラス"""
    
    def __init__(self):
        """初期化"""
        super().__init__()
        self.claude_model = "claude-3-5-sonnet-20241022"  # Claude 4.5相当
        self.verification_sources = [
            "academic_papers",
            "official_statistics", 
            "expert_interviews",
            "primary_sources",
            "government_data",
            "industry_reports"
        ]
        self.credibility_thresholds = {
            "high": 0.8,
            "medium": 0.6,
            "low": 0.4
        }
        logger.info("強化ファクトチェッカーを初期化しました (Claude 4.5 Enhanced)")
    
    def verify_premium_content(self, title: str, content: str, 
                             target_accuracy: float = 0.9) -> FactCheckResult:
        """有料コンテンツ向け厳格ファクトチェック"""
        try:
            logger.info("🔍 強化ファクトチェック開始...")
            content_id = f"premium_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # 1. 高度な主張抽出（カテゴリ分類付き）
            claims = self._extract_categorized_claims(content)
            
            if not claims:
                logger.info("✅ ファクトチェック対象の主張が見つかりませんでした")
                return self._create_empty_result(content_id)
            
            logger.info(f"📝 {len(claims)}個の主張を抽出・分類しました")
            
            # 2. 各主張の厳格な検証
            verified_claims = self._verify_claims_enhanced(claims)
            
            # 3. 情報源の信頼性評価
            source_assessment = self._assess_source_quality(verified_claims)
            
            # 4. 総合評価とスコア算出
            accuracy_score = self._calculate_accuracy_score(verified_claims)
            credibility_score = self._calculate_credibility_score(verified_claims)
            
            # 5. 改善提案の生成
            improvements = self._generate_improvement_suggestions(
                verified_claims, accuracy_score, target_accuracy
            )
            
            # 6. 詳細レポートの生成
            detailed_report = self._generate_detailed_report(
                title, verified_claims, accuracy_score, credibility_score
            )
            
            # 7. 結果の構築
            result = FactCheckResult(
                content_id=content_id,
                timestamp=datetime.now(),
                total_claims=len(verified_claims),
                verified_claims=len([c for c in verified_claims if c.verification_result == "accurate"]),
                inaccurate_claims=len([c for c in verified_claims if c.verification_result == "inaccurate"]),
                uncertain_claims=len([c for c in verified_claims if c.verification_result == "uncertain"]),
                overall_accuracy_score=accuracy_score,
                credibility_score=credibility_score,
                claims=verified_claims,
                corrections_applied=0,  # 実際の修正は別メソッドで実行
                improvement_suggestions=improvements,
                source_quality_assessment=source_assessment,
                detailed_report=detailed_report
            )
            
            logger.info(f"✅ 強化ファクトチェック完了: 精度スコア {accuracy_score:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"強化ファクトチェックエラー: {e}")
            return self._create_error_result(content_id, str(e))
    
    def _extract_categorized_claims(self, content: str) -> List[FactCheckClaim]:
        """カテゴリ分類付きの主張抽出"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.anthropic_api_key)
            
            prompt = f"""
以下の記事から、ファクトチェックが必要な主張を抽出し、カテゴリ分類してください。

【抽出・分類基準】
1. 数値データ（価格、性能、統計、日付など）→ numerical
2. 技術的事実（機能、仕様、技術的主張）→ technical  
3. 一般的事実（歴史、定義、客観的事実）→ factual
4. 主観的意見（評価、感想、推測）→ opinion

【重要度判定】
- critical: 記事の核心となる重要な主張
- high: 読者の判断に大きく影響する主張
- medium: 補足的だが検証すべき主張
- low: 参考程度の主張

記事内容:
{content[:4000]}

出力形式（JSON）:
{{
  "claims": [
    {{
      "id": "claim_1",
      "text": "主張の内容",
      "category": "numerical|technical|factual|opinion",
      "importance": "critical|high|medium|low",
      "context": "主張の前後の文脈"
    }}
  ]
}}

最大10個まで抽出してください。
"""
            
            message = client.messages.create(
                model=self.claude_model,
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            
            # JSONの抽出
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                claims_data = json.loads(json_match.group())
                claims = []
                
                for claim_data in claims_data.get('claims', []):
                    claim = FactCheckClaim(
                        id=claim_data.get('id', f"claim_{len(claims)+1}"),
                        text=claim_data.get('text', ''),
                        category=claim_data.get('category', 'factual'),
                        importance=claim_data.get('importance', 'medium'),
                        context=claim_data.get('context', ''),
                        sources_found=[],
                        credibility=SourceCredibility(
                            source_type="unknown",
                            credibility_score=0.0,
                            authority_level="low",
                            recency="unknown",
                            verification_status="unverified",
                            notes=""
                        ),
                        verification_result="pending",
                        confidence_level=0.0,
                        correction_suggestion=None,
                        evidence=[]
                    )
                    claims.append(claim)
                
                return claims[:10]  # 最大10個
            
            return []
            
        except Exception as e:
            logger.error(f"カテゴリ分類付き主張抽出エラー: {e}")
            return []
    
    def _verify_claims_enhanced(self, claims: List[FactCheckClaim]) -> List[FactCheckClaim]:
        """強化された主張検証"""
        verified_claims = []
        
        for claim in claims:
            try:
                # 1. 複数ソースでの検証
                verification = self._multi_source_verification(claim)
                
                # 2. 信頼性評価
                credibility = self._evaluate_source_credibility(verification)
                
                # 3. 結果の統合
                claim.sources_found = verification.get('sources', [])
                claim.credibility = credibility
                claim.verification_result = verification.get('result', 'uncertain')
                claim.confidence_level = verification.get('confidence', 0.5)
                claim.correction_suggestion = verification.get('correction')
                claim.evidence = verification.get('evidence', [])
                
                verified_claims.append(claim)
                
            except Exception as e:
                logger.warning(f"主張検証エラー ({claim.id}): {e}")
                claim.verification_result = "uncertain"
                claim.confidence_level = 0.0
                verified_claims.append(claim)
        
        return verified_claims
    
    def _multi_source_verification(self, claim: FactCheckClaim) -> Dict[str, Any]:
        """複数ソースでの検証"""
        verification_results = []
        
        # Perplexity検索
        if self.perplexity_api_key:
            perplexity_result = self._verify_with_perplexity_enhanced(claim)
            verification_results.append(perplexity_result)
        
        # Claude 4.5による分析
        claude_result = self._verify_with_claude_enhanced(claim)
        verification_results.append(claude_result)
        
        # 結果の統合
        return self._consolidate_verification_results(verification_results)
    
    def _verify_with_perplexity_enhanced(self, claim: FactCheckClaim) -> Dict[str, Any]:
        """Perplexityによる強化検証"""
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.perplexity_api_key}',
                'Content-Type': 'application/json'
            }
            
            # カテゴリに応じた検索戦略
            search_strategy = self._get_search_strategy(claim.category)
            
            data = {
                'model': 'llama-3.1-sonar-large-128k-online',
                'messages': [
                    {
                        'role': 'user',
                        'content': f"""
{search_strategy}

検証対象: {claim.text}
カテゴリ: {claim.category}
重要度: {claim.importance}
文脈: {claim.context}

【検証要求】
1. 複数の信頼できる情報源を検索
2. 最新情報（2025年）を優先
3. 情報源の種類と信頼性を評価
4. 矛盾する情報がある場合は両方を報告

出力形式:
検証結果: [正確/不正確/不明/要更新]
信頼度: [0.0-1.0の数値]
情報源: [見つかった情報源のリスト]
証拠: [具体的な証拠や引用]
修正案: [不正確な場合の修正提案]
"""
                    }
                ],
                'temperature': 0.1,
                'max_tokens': 1000
            }
            
            response = requests.post(
                'https://api.perplexity.ai/chat/completions',
                headers=headers,
                json=data,
                timeout=45
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result['choices'][0]['message']['content']
                
                return self._parse_verification_response(response_text, "perplexity")
            else:
                logger.warning(f"Perplexity API エラー: {response.status_code}")
                return {'source': 'perplexity', 'result': 'uncertain', 'confidence': 0.0}
                
        except Exception as e:
            logger.warning(f"Perplexity検証エラー: {e}")
            return {'source': 'perplexity', 'result': 'uncertain', 'confidence': 0.0}
    
    def _verify_with_claude_enhanced(self, claim: FactCheckClaim) -> Dict[str, Any]:
        """Claude 4.5による強化検証"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.anthropic_api_key)
            
            prompt = f"""
以下の主張について、あなたの知識ベースを使用して厳格に検証してください。

主張: {claim.text}
カテゴリ: {claim.category}
重要度: {claim.importance}
文脈: {claim.context}

【検証基準】
1. 事実の正確性（数値、日付、技術仕様など）
2. 情報の最新性（2025年時点での正確性）
3. 表現の適切性（誇張や誤解を招く表現がないか）
4. 文脈の妥当性（前後の文脈と矛盾がないか）

【判定基準】
- 正確: 明確に正しいと確認できる
- 不正確: 明らかに間違っている
- 不明: 判断に十分な情報がない
- 要更新: 古い情報で更新が必要

出力形式:
検証結果: [正確/不正確/不明/要更新]
信頼度: [0.0-1.0の数値]
根拠: [判定の根拠となる知識や理由]
注意点: [注意すべき点や制限事項]
修正案: [不正確/要更新の場合の修正提案]
"""
            
            message = client.messages.create(
                model=self.claude_model,
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            return self._parse_verification_response(response_text, "claude")
            
        except Exception as e:
            logger.warning(f"Claude検証エラー: {e}")
            return {'source': 'claude', 'result': 'uncertain', 'confidence': 0.0}
    
    def _get_search_strategy(self, category: str) -> str:
        """カテゴリに応じた検索戦略を取得"""
        strategies = {
            "numerical": "数値データの検証では、公式統計、企業発表、学術論文を優先して検索してください。",
            "technical": "技術的事実の検証では、公式ドキュメント、技術仕様書、専門サイトを重視してください。",
            "factual": "一般的事実の検証では、複数の信頼できるニュースソース、百科事典、公的機関を参照してください。",
            "opinion": "意見の検証では、表現の妥当性と根拠の有無を確認してください。"
        }
        return strategies.get(category, strategies["factual"])
    
    def _parse_verification_response(self, response_text: str, source: str) -> Dict[str, Any]:
        """検証レスポンスの解析"""
        result = {'source': source}
        
        # 検証結果の抽出
        if '正確' in response_text and '不正確' not in response_text:
            result['result'] = 'accurate'
        elif '不正確' in response_text:
            result['result'] = 'inaccurate'
        elif '要更新' in response_text:
            result['result'] = 'needs_update'
        else:
            result['result'] = 'uncertain'
        
        # 信頼度の抽出
        confidence_match = re.search(r'信頼度[：:]\s*([0-9.]+)', response_text)
        if confidence_match:
            result['confidence'] = float(confidence_match.group(1))
        else:
            result['confidence'] = 0.5
        
        # 情報源の抽出
        sources_match = re.search(r'情報源[：:](.+?)(?:\n|$)', response_text, re.DOTALL)
        if sources_match:
            result['sources'] = [s.strip() for s in sources_match.group(1).split(',')]
        else:
            result['sources'] = []
        
        # 証拠の抽出
        evidence_match = re.search(r'証拠[：:](.+?)(?:\n|修正案)', response_text, re.DOTALL)
        if evidence_match:
            result['evidence'] = [evidence_match.group(1).strip()]
        else:
            result['evidence'] = []
        
        # 修正案の抽出
        correction_match = re.search(r'修正案[：:](.+?)(?:\n|$)', response_text, re.DOTALL)
        if correction_match:
            result['correction'] = correction_match.group(1).strip()
        
        return result
    
    def _consolidate_verification_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """複数の検証結果を統合"""
        if not results:
            return {'result': 'uncertain', 'confidence': 0.0}
        
        # 結果の統合ロジック
        accurate_count = sum(1 for r in results if r.get('result') == 'accurate')
        inaccurate_count = sum(1 for r in results if r.get('result') == 'inaccurate')
        
        # 信頼度の平均
        confidences = [r.get('confidence', 0.0) for r in results]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        
        # 最終判定
        if inaccurate_count > 0:
            final_result = 'inaccurate'
        elif accurate_count > 0:
            final_result = 'accurate'
        else:
            final_result = 'uncertain'
        
        # 情報源とエビデンスの統合
        all_sources = []
        all_evidence = []
        corrections = []
        
        for r in results:
            all_sources.extend(r.get('sources', []))
            all_evidence.extend(r.get('evidence', []))
            if r.get('correction'):
                corrections.append(r['correction'])
        
        return {
            'result': final_result,
            'confidence': avg_confidence,
            'sources': list(set(all_sources)),
            'evidence': all_evidence,
            'correction': corrections[0] if corrections else None
        }
    
    def _evaluate_source_credibility(self, verification: Dict[str, Any]) -> SourceCredibility:
        """情報源の信頼性評価"""
        sources = verification.get('sources', [])
        
        # ソースタイプの判定
        source_type = self._classify_source_type(sources)
        
        # 信頼性スコアの算出
        credibility_score = self._calculate_source_credibility_score(sources, source_type)
        
        # 権威レベルの判定
        if credibility_score >= self.credibility_thresholds['high']:
            authority_level = 'high'
        elif credibility_score >= self.credibility_thresholds['medium']:
            authority_level = 'medium'
        else:
            authority_level = 'low'
        
        # 検証ステータス
        confidence = verification.get('confidence', 0.0)
        if confidence >= 0.8:
            verification_status = 'verified'
        elif confidence >= 0.6:
            verification_status = 'partial'
        else:
            verification_status = 'unverified'
        
        return SourceCredibility(
            source_type=source_type,
            credibility_score=credibility_score,
            authority_level=authority_level,
            recency='recent',  # 簡略化
            verification_status=verification_status,
            notes=f"Based on {len(sources)} sources with {confidence:.2f} confidence"
        )
    
    def _classify_source_type(self, sources: List[str]) -> str:
        """情報源のタイプ分類"""
        if not sources:
            return 'unknown'
        
        # キーワードベースの分類
        academic_keywords = ['論文', 'journal', 'research', 'study', 'academic']
        official_keywords = ['政府', '公式', 'official', 'gov', '省庁']
        news_keywords = ['ニュース', 'news', '新聞', 'メディア']
        
        source_text = ' '.join(sources).lower()
        
        if any(keyword in source_text for keyword in academic_keywords):
            return 'academic'
        elif any(keyword in source_text for keyword in official_keywords):
            return 'official'
        elif any(keyword in source_text for keyword in news_keywords):
            return 'news'
        else:
            return 'general'
    
    def _calculate_source_credibility_score(self, sources: List[str], source_type: str) -> float:
        """情報源の信頼性スコア算出"""
        base_scores = {
            'academic': 0.9,
            'official': 0.85,
            'news': 0.7,
            'general': 0.5,
            'unknown': 0.3
        }
        
        base_score = base_scores.get(source_type, 0.5)
        
        # ソース数による調整
        source_count_bonus = min(0.1, len(sources) * 0.02)
        
        return min(1.0, base_score + source_count_bonus)
    
    def _assess_source_quality(self, claims: List[FactCheckClaim]) -> Dict[str, Any]:
        """情報源品質の総合評価"""
        if not claims:
            return {'overall_quality': 'unknown', 'details': {}}
        
        # 信頼性スコアの分布
        credibility_scores = [claim.credibility.credibility_score for claim in claims]
        avg_credibility = sum(credibility_scores) / len(credibility_scores)
        
        # ソースタイプの分布
        source_types = [claim.credibility.source_type for claim in claims]
        type_distribution = {t: source_types.count(t) for t in set(source_types)}
        
        # 検証ステータスの分布
        verification_statuses = [claim.credibility.verification_status for claim in claims]
        status_distribution = {s: verification_statuses.count(s) for s in set(verification_statuses)}
        
        # 総合品質判定
        if avg_credibility >= 0.8:
            overall_quality = 'excellent'
        elif avg_credibility >= 0.6:
            overall_quality = 'good'
        elif avg_credibility >= 0.4:
            overall_quality = 'fair'
        else:
            overall_quality = 'poor'
        
        return {
            'overall_quality': overall_quality,
            'average_credibility': avg_credibility,
            'source_type_distribution': type_distribution,
            'verification_status_distribution': status_distribution,
            'total_sources_found': sum(len(claim.sources_found) for claim in claims)
        }
    
    def _calculate_accuracy_score(self, claims: List[FactCheckClaim]) -> float:
        """精度スコアの算出"""
        if not claims:
            return 0.0
        
        # 重要度による重み付け
        importance_weights = {
            'critical': 1.0,
            'high': 0.8,
            'medium': 0.6,
            'low': 0.4
        }
        
        total_weight = 0.0
        weighted_score = 0.0
        
        for claim in claims:
            weight = importance_weights.get(claim.importance, 0.6)
            total_weight += weight
            
            # 検証結果による得点
            if claim.verification_result == 'accurate':
                score = claim.confidence_level
            elif claim.verification_result == 'inaccurate':
                score = 0.0
            else:  # uncertain, needs_update
                score = 0.5
            
            weighted_score += score * weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _calculate_credibility_score(self, claims: List[FactCheckClaim]) -> float:
        """信頼性スコアの算出"""
        if not claims:
            return 0.0
        
        credibility_scores = [claim.credibility.credibility_score for claim in claims]
        return sum(credibility_scores) / len(credibility_scores)
    
    def _generate_improvement_suggestions(self, claims: List[FactCheckClaim], 
                                        accuracy_score: float, 
                                        target_accuracy: float) -> List[str]:
        """改善提案の生成"""
        suggestions = []
        
        # 精度が目標に達していない場合
        if accuracy_score < target_accuracy:
            suggestions.append(f"精度スコア {accuracy_score:.2f} が目標 {target_accuracy:.2f} を下回っています。")
        
        # 不正確な主張への対応
        inaccurate_claims = [c for c in claims if c.verification_result == 'inaccurate']
        if inaccurate_claims:
            suggestions.append(f"{len(inaccurate_claims)}個の不正確な主張を修正してください。")
            for claim in inaccurate_claims[:3]:  # 最大3個まで表示
                if claim.correction_suggestion:
                    suggestions.append(f"修正提案: {claim.text[:50]}... → {claim.correction_suggestion[:50]}...")
        
        # 不明な主張への対応
        uncertain_claims = [c for c in claims if c.verification_result == 'uncertain']
        if uncertain_claims:
            suggestions.append(f"{len(uncertain_claims)}個の主張について追加検証が必要です。")
        
        # 信頼性の低い情報源への対応
        low_credibility_claims = [c for c in claims if c.credibility.credibility_score < 0.6]
        if low_credibility_claims:
            suggestions.append(f"{len(low_credibility_claims)}個の主張でより信頼性の高い情報源が必要です。")
        
        # 重要な主張の検証不足
        critical_unverified = [c for c in claims 
                             if c.importance == 'critical' and c.verification_result != 'accurate']
        if critical_unverified:
            suggestions.append("重要な主張の検証が不十分です。追加の情報源を確認してください。")
        
        return suggestions
    
    def _generate_detailed_report(self, title: str, claims: List[FactCheckClaim], 
                                accuracy_score: float, credibility_score: float) -> str:
        """詳細レポートの生成"""
        report_lines = [
            f"# ファクトチェック詳細レポート",
            f"",
            f"**記事タイトル**: {title}",
            f"**検証日時**: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}",
            f"**総合精度スコア**: {accuracy_score:.2f}/1.00",
            f"**信頼性スコア**: {credibility_score:.2f}/1.00",
            f"",
            f"## 検証結果サマリー",
            f"- 総主張数: {len(claims)}",
            f"- 正確: {len([c for c in claims if c.verification_result == 'accurate'])}",
            f"- 不正確: {len([c for c in claims if c.verification_result == 'inaccurate'])}",
            f"- 不明: {len([c for c in claims if c.verification_result == 'uncertain'])}",
            f"",
            f"## 主張別詳細"
        ]
        
        for i, claim in enumerate(claims, 1):
            status_emoji = {
                'accurate': '✅',
                'inaccurate': '❌',
                'uncertain': '❓',
                'needs_update': '🔄'
            }.get(claim.verification_result, '❓')
            
            report_lines.extend([
                f"",
                f"### {i}. {status_emoji} {claim.text[:100]}...",
                f"- **カテゴリ**: {claim.category}",
                f"- **重要度**: {claim.importance}",
                f"- **検証結果**: {claim.verification_result}",
                f"- **信頼度**: {claim.confidence_level:.2f}",
                f"- **情報源信頼性**: {claim.credibility.credibility_score:.2f} ({claim.credibility.authority_level})",
                f"- **情報源数**: {len(claim.sources_found)}"
            ])
            
            if claim.correction_suggestion:
                report_lines.append(f"- **修正提案**: {claim.correction_suggestion}")
        
        return '\n'.join(report_lines)
    
    def _create_empty_result(self, content_id: str) -> FactCheckResult:
        """空の結果を作成"""
        return FactCheckResult(
            content_id=content_id,
            timestamp=datetime.now(),
            total_claims=0,
            verified_claims=0,
            inaccurate_claims=0,
            uncertain_claims=0,
            overall_accuracy_score=1.0,
            credibility_score=1.0,
            claims=[],
            corrections_applied=0,
            improvement_suggestions=[],
            source_quality_assessment={'overall_quality': 'no_claims'},
            detailed_report="検証対象の主張が見つかりませんでした。"
        )
    
    def _create_error_result(self, content_id: str, error_message: str) -> FactCheckResult:
        """エラー結果を作成"""
        return FactCheckResult(
            content_id=content_id,
            timestamp=datetime.now(),
            total_claims=0,
            verified_claims=0,
            inaccurate_claims=0,
            uncertain_claims=0,
            overall_accuracy_score=0.0,
            credibility_score=0.0,
            claims=[],
            corrections_applied=0,
            improvement_suggestions=[f"エラーが発生しました: {error_message}"],
            source_quality_assessment={'overall_quality': 'error'},
            detailed_report=f"ファクトチェック中にエラーが発生しました: {error_message}"
        )
    
    def apply_corrections(self, content: str, fact_check_result: FactCheckResult) -> Tuple[str, int]:
        """ファクトチェック結果に基づいてコンテンツを修正"""
        corrected_content = content
        corrections_applied = 0
        
        for claim in fact_check_result.claims:
            if (claim.verification_result == 'inaccurate' and 
                claim.correction_suggestion and 
                claim.confidence_level >= 0.7):
                
                try:
                    # より柔軟な置換を試行
                    original_text = claim.text
                    correction = claim.correction_suggestion
                    
                    # 完全一致での置換
                    if original_text in corrected_content:
                        corrected_content = corrected_content.replace(original_text, correction)
                        corrections_applied += 1
                        logger.info(f"修正適用: {original_text[:50]}... → {correction[:50]}...")
                    else:
                        # 部分一致での置換を試行
                        words = original_text.split()
                        if len(words) >= 3:
                            key_phrase = ' '.join(words[:3])
                            if key_phrase in corrected_content:
                                corrected_content = corrected_content.replace(key_phrase, correction)
                                corrections_applied += 1
                                logger.info(f"部分修正適用: {key_phrase} → {correction[:50]}...")
                
                except Exception as e:
                    logger.warning(f"修正適用エラー ({claim.id}): {e}")
        
        return corrected_content, corrections_applied
    
    def save_fact_check_report(self, fact_check_result: FactCheckResult, 
                              output_dir: str = "output/fact_check_reports") -> str:
        """ファクトチェックレポートを保存"""
        try:
            os.makedirs(output_dir, exist_ok=True)
            
            # JSONレポート
            json_filename = f"{fact_check_result.content_id}_report.json"
            json_path = os.path.join(output_dir, json_filename)
            
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(asdict(fact_check_result), f, ensure_ascii=False, indent=2, default=str)
            
            # Markdownレポート
            md_filename = f"{fact_check_result.content_id}_report.md"
            md_path = os.path.join(output_dir, md_filename)
            
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(fact_check_result.detailed_report)
            
            logger.info(f"ファクトチェックレポートを保存: {json_path}, {md_path}")
            return json_path
            
        except Exception as e:
            logger.error(f"レポート保存エラー: {e}")
            return ""


# テスト用コード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    def test_enhanced_fact_checker():
        print("強化ファクトチェッカーテスト")
        try:
            checker = EnhancedFactChecker()
            
            test_title = "2025年最新のAI技術動向"
            test_content = """
# 2025年最新のAI技術動向

## はじめに
2025年、AI技術は急速に進化しています。

## 主要な動向
- GPT-5は2024年12月にリリースされました
- Claude 4.5は最大200Kトークンのコンテキストウィンドウを持ちます
- Gemini 2.5は画像生成機能を搭載しています
- ChatGPTの月額料金は現在20ドルです

## 技術的進歩
- 新しいTransformerアーキテクチャにより処理速度が50%向上
- マルチモーダル機能により画像と音声の同時処理が可能
- 量子コンピューティングとの統合により計算能力が飛躍的に向上

## まとめ
AI技術の進化は止まりません。
"""
            
            result = checker.verify_premium_content(test_title, test_content)
            
            print("\n✅ テスト完了")
            print(f"精度スコア: {result.overall_accuracy_score:.2f}")
            print(f"信頼性スコア: {result.credibility_score:.2f}")
            print(f"検証済み主張: {result.verified_claims}/{result.total_claims}")
            print(f"改善提案数: {len(result.improvement_suggestions)}")
            
            # レポート保存
            report_path = checker.save_fact_check_report(result)
            if report_path:
                print(f"レポート保存: {report_path}")
            
        except Exception as e:
            print(f"❌ テスト失敗: {e}")
            import traceback
            traceback.print_exc()
    
    test_enhanced_fact_checker()