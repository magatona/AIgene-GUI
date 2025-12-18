#!/usr/bin/env python3
"""
Base Quality Validator
品質検証の基盤クラス
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class QualityValidationResult:
    """品質検証結果"""
    
    # 基本情報
    success: bool
    overall_score: float  # 0.0-1.0
    provider: str
    content_type: str  # article, metadata, diagram, trend
    
    # 詳細スコア
    scores: Dict[str, float] = field(default_factory=dict)
    
    # 品質指標
    quality_indicators: Dict[str, Any] = field(default_factory=dict)
    
    # 検証詳細
    validation_details: Dict[str, Any] = field(default_factory=dict)
    
    # 改善提案
    improvement_suggestions: List[str] = field(default_factory=list)
    
    # 警告とエラー
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    # メタデータ
    validation_timestamp: datetime = field(default_factory=datetime.now)
    validator_version: str = "1.0.0"
    processing_time: float = 0.0
    
    # エラー情報
    error: Optional[str] = None

    def add_score(self, metric: str, score: float, weight: float = 1.0):
        """スコアを追加"""
        self.scores[metric] = score
        self.quality_indicators[f"{metric}_weight"] = weight
    
    def add_warning(self, message: str):
        """警告を追加"""
        self.warnings.append(message)
        logger.warning(f"Quality validation warning: {message}")
    
    def add_error(self, message: str):
        """エラーを追加"""
        self.errors.append(message)
        logger.error(f"Quality validation error: {message}")
    
    def add_suggestion(self, suggestion: str):
        """改善提案を追加"""
        self.improvement_suggestions.append(suggestion)
    
    def calculate_weighted_score(self) -> float:
        """重み付きスコアを計算"""
        if not self.scores:
            return 0.0
        
        total_weighted_score = 0.0
        total_weight = 0.0
        
        for metric, score in self.scores.items():
            weight = self.quality_indicators.get(f"{metric}_weight", 1.0)
            total_weighted_score += score * weight
            total_weight += weight
        
        return total_weighted_score / total_weight if total_weight > 0 else 0.0
    
    def get_quality_grade(self) -> str:
        """品質グレードを取得"""
        score = self.overall_score
        if score >= 0.9:
            return "A+"
        elif score >= 0.8:
            return "A"
        elif score >= 0.7:
            return "B"
        elif score >= 0.6:
            return "C"
        elif score >= 0.5:
            return "D"
        else:
            return "F"
    
    def is_acceptable_quality(self, threshold: float = 0.7) -> bool:
        """品質が許容レベルかどうか"""
        return self.overall_score >= threshold and len(self.errors) == 0
    
    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'success': self.success,
            'overall_score': self.overall_score,
            'quality_grade': self.get_quality_grade(),
            'provider': self.provider,
            'content_type': self.content_type,
            'scores': self.scores,
            'quality_indicators': self.quality_indicators,
            'validation_details': self.validation_details,
            'improvement_suggestions': self.improvement_suggestions,
            'warnings': self.warnings,
            'errors': self.errors,
            'validation_timestamp': self.validation_timestamp.isoformat(),
            'validator_version': self.validator_version,
            'processing_time': self.processing_time,
            'acceptable_quality': self.is_acceptable_quality()
        }


class BaseQualityValidator(ABC):
    """品質検証の基盤クラス"""
    
    def __init__(self, 
                 quality_threshold: float = 0.7,
                 enable_detailed_analysis: bool = True):
        """
        初期化
        
        Args:
            quality_threshold: 品質閾値
            enable_detailed_analysis: 詳細分析を有効にするか
        """
        self.quality_threshold = quality_threshold
        self.enable_detailed_analysis = enable_detailed_analysis
        self.validator_name = self.__class__.__name__
        
        logger.info(f"🔍 {self.validator_name} を初期化しました")
    
    @abstractmethod
    async def validate(self, content: Any, **kwargs) -> QualityValidationResult:
        """
        品質検証を実行（抽象メソッド）
        
        Args:
            content: 検証対象のコンテンツ
            **kwargs: 追加パラメータ
            
        Returns:
            QualityValidationResult: 検証結果
        """
        pass
    
    def _create_base_result(self, 
                           provider: str, 
                           content_type: str) -> QualityValidationResult:
        """基本的な検証結果オブジェクトを作成"""
        return QualityValidationResult(
            success=True,
            overall_score=0.0,
            provider=provider,
            content_type=content_type,
            validator_version=getattr(self, 'version', '1.0.0')
        )
    
    def _validate_basic_requirements(self, 
                                   content: Any, 
                                   result: QualityValidationResult) -> bool:
        """基本要件の検証"""
        if not content:
            result.add_error("コンテンツが空です")
            return False
        
        if isinstance(content, str) and len(content.strip()) == 0:
            result.add_error("コンテンツが空の文字列です")
            return False
        
        return True
    
    def _calculate_length_score(self, 
                              content: str, 
                              min_length: int, 
                              optimal_length: int) -> float:
        """長さベースのスコア計算"""
        length = len(content)
        
        if length < min_length:
            return max(0.0, length / min_length * 0.5)
        elif length >= optimal_length:
            return 1.0
        else:
            # min_length から optimal_length の間は線形補間
            return 0.5 + (length - min_length) / (optimal_length - min_length) * 0.5
    
    def _analyze_structure(self, content: str) -> Dict[str, Any]:
        """コンテンツ構造の分析"""
        lines = content.split('\n')
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        
        # 見出しの検出
        headings = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                level = len(stripped) - len(stripped.lstrip('#'))
                heading_text = stripped.lstrip('#').strip()
                headings.append({
                    'level': level,
                    'text': heading_text
                })
        
        return {
            'total_lines': len(lines),
            'non_empty_lines': len([l for l in lines if l.strip()]),
            'paragraph_count': len(paragraphs),
            'heading_count': len(headings),
            'headings': headings,
            'average_paragraph_length': sum(len(p) for p in paragraphs) / len(paragraphs) if paragraphs else 0
        }
    
    def _detect_language_quality(self, content: str) -> Dict[str, float]:
        """言語品質の検出"""
        # 簡易的な品質指標
        sentences = content.split('。')
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 平均文長
        avg_sentence_length = sum(len(s) for s in sentences) / len(sentences) if sentences else 0
        
        # 語彙の多様性（簡易版）
        words = content.split()
        unique_words = set(words)
        vocabulary_diversity = len(unique_words) / len(words) if words else 0
        
        # 読みやすさスコア（簡易版）
        readability_score = min(1.0, max(0.0, 1.0 - abs(avg_sentence_length - 50) / 100))
        
        return {
            'sentence_count': len(sentences),
            'average_sentence_length': avg_sentence_length,
            'vocabulary_diversity': vocabulary_diversity,
            'readability_score': readability_score
        }
    
    def _check_technical_accuracy(self, content: str) -> Dict[str, Any]:
        """技術的正確性のチェック"""
        # 技術用語の検出
        technical_terms = [
            'AI', '人工知能', '機械学習', 'ML', 'ディープラーニング', '深層学習',
            'ニューラルネットワーク', 'アルゴリズム', 'データサイエンス', 'API',
            'クラウド', 'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes',
            'Python', 'JavaScript', 'TypeScript', 'React', 'Node.js'
        ]
        
        found_terms = []
        for term in technical_terms:
            if term in content:
                found_terms.append(term)
        
        technical_density = len(found_terms) / len(technical_terms)
        
        # 専門性スコア
        expertise_score = min(1.0, technical_density * 2)
        
        return {
            'technical_terms_found': found_terms,
            'technical_density': technical_density,
            'expertise_score': expertise_score,
            'technical_term_count': len(found_terms)
        }
    
    async def batch_validate(self, 
                           contents: List[Any], 
                           **kwargs) -> List[QualityValidationResult]:
        """バッチ検証"""
        results = []
        
        for i, content in enumerate(contents):
            try:
                logger.info(f"バッチ検証 {i+1}/{len(contents)} 実行中...")
                result = await self.validate(content, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"バッチ検証 {i+1} でエラー: {e}")
                error_result = self._create_base_result("unknown", "unknown")
                error_result.success = False
                error_result.add_error(f"検証エラー: {str(e)}")
                results.append(error_result)
        
        return results
    
    def compare_results(self, 
                       results: List[QualityValidationResult]) -> Dict[str, Any]:
        """検証結果の比較分析"""
        if not results:
            return {}
        
        # 基本統計
        scores = [r.overall_score for r in results if r.success]
        
        if not scores:
            return {'error': '有効な結果がありません'}
        
        comparison = {
            'total_results': len(results),
            'successful_results': len(scores),
            'average_score': sum(scores) / len(scores),
            'max_score': max(scores),
            'min_score': min(scores),
            'score_range': max(scores) - min(scores),
            'acceptable_quality_count': len([r for r in results if r.is_acceptable_quality()]),
            'providers': list(set([r.provider for r in results])),
            'content_types': list(set([r.content_type for r in results]))
        }
        
        # プロバイダー別統計
        provider_stats = {}
        for result in results:
            if result.success:
                provider = result.provider
                if provider not in provider_stats:
                    provider_stats[provider] = []
                provider_stats[provider].append(result.overall_score)
        
        for provider, provider_scores in provider_stats.items():
            provider_stats[provider] = {
                'count': len(provider_scores),
                'average_score': sum(provider_scores) / len(provider_scores),
                'max_score': max(provider_scores),
                'min_score': min(provider_scores)
            }
        
        comparison['provider_statistics'] = provider_stats
        
        return comparison


# ユーティリティ関数
def create_quality_report(results: List[QualityValidationResult]) -> Dict[str, Any]:
    """品質レポートの作成"""
    if not results:
        return {'error': 'レポート作成用の結果がありません'}
    
    report = {
        'report_timestamp': datetime.now().isoformat(),
        'total_validations': len(results),
        'successful_validations': len([r for r in results if r.success]),
        'failed_validations': len([r for r in results if not r.success]),
        'overall_statistics': {},
        'provider_breakdown': {},
        'quality_distribution': {},
        'common_issues': [],
        'recommendations': []
    }
    
    successful_results = [r for r in results if r.success]
    
    if successful_results:
        scores = [r.overall_score for r in successful_results]
        
        report['overall_statistics'] = {
            'average_quality_score': sum(scores) / len(scores),
            'median_quality_score': sorted(scores)[len(scores) // 2],
            'highest_quality_score': max(scores),
            'lowest_quality_score': min(scores),
            'quality_variance': sum((s - sum(scores) / len(scores)) ** 2 for s in scores) / len(scores)
        }
        
        # 品質分布
        grade_counts = {}
        for result in successful_results:
            grade = result.get_quality_grade()
            grade_counts[grade] = grade_counts.get(grade, 0) + 1
        
        report['quality_distribution'] = grade_counts
        
        # プロバイダー別分析
        provider_analysis = {}
        for result in successful_results:
            provider = result.provider
            if provider not in provider_analysis:
                provider_analysis[provider] = {
                    'count': 0,
                    'scores': [],
                    'warnings': [],
                    'errors': []
                }
            
            provider_analysis[provider]['count'] += 1
            provider_analysis[provider]['scores'].append(result.overall_score)
            provider_analysis[provider]['warnings'].extend(result.warnings)
            provider_analysis[provider]['errors'].extend(result.errors)
        
        for provider, data in provider_analysis.items():
            scores = data['scores']
            provider_analysis[provider]['average_score'] = sum(scores) / len(scores)
            provider_analysis[provider]['score_consistency'] = 1.0 - (max(scores) - min(scores))
        
        report['provider_breakdown'] = provider_analysis
        
        # 共通問題の特定
        all_warnings = []
        all_errors = []
        for result in successful_results:
            all_warnings.extend(result.warnings)
            all_errors.extend(result.errors)
        
        # 頻出する警告・エラーを特定
        warning_counts = {}
        for warning in all_warnings:
            warning_counts[warning] = warning_counts.get(warning, 0) + 1
        
        error_counts = {}
        for error in all_errors:
            error_counts[error] = error_counts.get(error, 0) + 1
        
        # 上位の問題を報告
        common_warnings = sorted(warning_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        common_errors = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        report['common_issues'] = {
            'warnings': common_warnings,
            'errors': common_errors
        }
        
        # 推奨事項
        recommendations = []
        avg_score = report['overall_statistics']['average_quality_score']
        
        if avg_score < 0.7:
            recommendations.append("全体的な品質向上が必要です。コンテンツの構造と内容を見直してください。")
        
        if len(common_errors) > 0:
            recommendations.append(f"頻出エラー '{common_errors[0][0]}' の対策を優先してください。")
        
        if len(provider_analysis) > 1:
            best_provider = max(provider_analysis.items(), key=lambda x: x[1]['average_score'])
            recommendations.append(f"プロバイダー '{best_provider[0]}' が最も高い品質を示しています。")
        
        report['recommendations'] = recommendations
    
    return report