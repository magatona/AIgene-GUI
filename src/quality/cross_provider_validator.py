#!/usr/bin/env python3
"""
Cross-Provider Quality Validator
クロスプロバイダー品質検証器
"""

import asyncio
import time
import statistics
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from datetime import datetime
import logging

from .base_validator import BaseQualityValidator, QualityValidationResult, create_quality_report
from .article_validator import ArticleQualityValidator
from .metadata_validator import MetadataQualityValidator
from .diagram_validator import DiagramQualityValidator

logger = logging.getLogger(__name__)

@dataclass
class CrossProviderComparisonResult:
    """クロスプロバイダー比較結果"""
    
    # 基本情報
    success: bool
    providers_compared: List[str]
    content_type: str
    comparison_timestamp: datetime = field(default_factory=datetime.now)
    
    # 比較結果
    provider_scores: Dict[str, float] = field(default_factory=dict)
    provider_rankings: List[str] = field(default_factory=list)
    
    # 統計情報
    average_score: float = 0.0
    score_variance: float = 0.0
    best_provider: Optional[str] = None
    worst_provider: Optional[str] = None
    
    # 詳細比較
    metric_comparisons: Dict[str, Dict[str, float]] = field(default_factory=dict)
    quality_consistency: float = 0.0
    
    # 推奨事項
    recommendations: List[str] = field(default_factory=list)
    provider_strengths: Dict[str, List[str]] = field(default_factory=dict)
    provider_weaknesses: Dict[str, List[str]] = field(default_factory=dict)
    
    # メタデータ
    processing_time: float = 0.0
    total_validations: int = 0
    
    # エラー情報
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'success': self.success,
            'providers_compared': self.providers_compared,
            'content_type': self.content_type,
            'comparison_timestamp': self.comparison_timestamp.isoformat(),
            'provider_scores': self.provider_scores,
            'provider_rankings': self.provider_rankings,
            'average_score': self.average_score,
            'score_variance': self.score_variance,
            'best_provider': self.best_provider,
            'worst_provider': self.worst_provider,
            'metric_comparisons': self.metric_comparisons,
            'quality_consistency': self.quality_consistency,
            'recommendations': self.recommendations,
            'provider_strengths': self.provider_strengths,
            'provider_weaknesses': self.provider_weaknesses,
            'processing_time': self.processing_time,
            'total_validations': self.total_validations
        }


class CrossProviderQualityValidator(BaseQualityValidator):
    """クロスプロバイダー品質検証器"""
    
    def __init__(self, 
                 quality_threshold: float = 0.7,
                 enable_detailed_analysis: bool = True):
        """
        初期化
        
        Args:
            quality_threshold: 品質閾値
            enable_detailed_analysis: 詳細分析を有効にするか
        """
        super().__init__(quality_threshold, enable_detailed_analysis)
        
        self.version = "1.0.0"
        
        # 個別検証器の初期化
        self.article_validator = ArticleQualityValidator(quality_threshold, enable_detailed_analysis)
        self.metadata_validator = MetadataQualityValidator(quality_threshold, enable_detailed_analysis)
        self.diagram_validator = DiagramQualityValidator(quality_threshold, enable_detailed_analysis)
        
        # 比較重み
        self.comparison_weights = {
            'quality_score': 0.4,
            'consistency': 0.2,
            'cost_efficiency': 0.15,
            'processing_speed': 0.15,
            'error_rate': 0.1
        }
        
        logger.info(f"🔍 クロスプロバイダー品質検証器を初期化しました")
    
    async def validate(self, content: Any, **kwargs) -> QualityValidationResult:
        """
        単一コンテンツの品質検証
        
        Args:
            content: 検証対象のコンテンツ
            **kwargs: 追加パラメータ
            
        Returns:
            QualityValidationResult: 検証結果
        """
        # 基本的な検証は個別の検証器に委譲
        content_type = self._detect_content_type(content)
        
        if content_type == 'article':
            return await self.article_validator.validate(content, **kwargs)
        elif content_type == 'metadata':
            return await self.metadata_validator.validate(content, **kwargs)
        elif content_type == 'diagram':
            return await self.diagram_validator.validate(content, **kwargs)
        else:
            result = self._create_base_result("unknown", "unknown")
            result.success = False
            result.add_error(f"未知のコンテンツタイプ: {content_type}")
            return result
    
    async def compare_providers(self, 
                              provider_contents: Dict[str, Any],
                              content_type: str,
                              **kwargs) -> CrossProviderComparisonResult:
        """
        複数プロバイダーの品質比較
        
        Args:
            provider_contents: プロバイダー別のコンテンツ
            content_type: コンテンツタイプ
            **kwargs: 追加パラメータ
            
        Returns:
            CrossProviderComparisonResult: 比較結果
        """
        start_time = time.time()
        
        try:
            logger.info(f"🔍 クロスプロバイダー比較開始: {list(provider_contents.keys())}")
            
            # 各プロバイダーの品質検証
            validation_results = {}
            
            for provider, content in provider_contents.items():
                try:
                    logger.info(f"📊 {provider} の品質検証中...")
                    
                    if content_type == 'article':
                        result = await self.article_validator.validate(content, **kwargs)
                    elif content_type == 'metadata':
                        result = await self.metadata_validator.validate(content, **kwargs)
                    elif content_type == 'diagram':
                        result = await self.diagram_validator.validate(content, **kwargs)
                    else:
                        raise ValueError(f"未サポートのコンテンツタイプ: {content_type}")
                    
                    validation_results[provider] = result
                    
                except Exception as e:
                    logger.error(f"❌ {provider} の検証エラー: {e}")
                    error_result = self._create_base_result(provider, content_type)
                    error_result.success = False
                    error_result.add_error(f"検証エラー: {str(e)}")
                    validation_results[provider] = error_result
            
            # 比較分析の実行
            comparison_result = await self._analyze_provider_comparison(
                validation_results, content_type, start_time
            )
            
            logger.info(f"✅ クロスプロバイダー比較完了")
            logger.info(f"🏆 最優秀プロバイダー: {comparison_result.best_provider}")
            
            return comparison_result
            
        except Exception as e:
            logger.error(f"❌ クロスプロバイダー比較エラー: {e}")
            
            return CrossProviderComparisonResult(
                success=False,
                providers_compared=list(provider_contents.keys()),
                content_type=content_type,
                error=f"比較処理エラー: {str(e)}",
                processing_time=time.time() - start_time
            )
    
    async def batch_compare_providers(self, 
                                    batch_contents: List[Dict[str, Any]],
                                    content_type: str,
                                    **kwargs) -> List[CrossProviderComparisonResult]:
        """
        バッチでのプロバイダー比較
        
        Args:
            batch_contents: バッチコンテンツリスト
            content_type: コンテンツタイプ
            **kwargs: 追加パラメータ
            
        Returns:
            List[CrossProviderComparisonResult]: 比較結果リスト
        """
        results = []
        
        for i, provider_contents in enumerate(batch_contents):
            try:
                logger.info(f"バッチ比較 {i+1}/{len(batch_contents)} 実行中...")
                
                result = await self.compare_providers(provider_contents, content_type, **kwargs)
                results.append(result)
                
            except Exception as e:
                logger.error(f"バッチ比較 {i+1} でエラー: {e}")
                
                error_result = CrossProviderComparisonResult(
                    success=False,
                    providers_compared=list(provider_contents.keys()) if provider_contents else [],
                    content_type=content_type,
                    error=f"バッチ比較エラー: {str(e)}"
                )
                results.append(error_result)
        
        return results
    
    async def generate_provider_benchmark(self, 
                                        test_cases: List[Dict[str, Any]],
                                        providers: List[str],
                                        content_type: str) -> Dict[str, Any]:
        """
        プロバイダーベンチマークの生成
        
        Args:
            test_cases: テストケースリスト
            providers: 比較対象プロバイダー
            content_type: コンテンツタイプ
            
        Returns:
            Dict[str, Any]: ベンチマーク結果
        """
        start_time = time.time()
        
        try:
            logger.info(f"🏁 プロバイダーベンチマーク開始: {providers}")
            
            benchmark_results = {
                'benchmark_timestamp': datetime.now().isoformat(),
                'providers': providers,
                'content_type': content_type,
                'test_cases_count': len(test_cases),
                'provider_performance': {},
                'overall_rankings': [],
                'detailed_metrics': {},
                'recommendations': [],
                'processing_time': 0.0
            }
            
            # 各テストケースでの比較実行
            all_comparisons = []
            
            for i, test_case in enumerate(test_cases):
                logger.info(f"ベンチマークテスト {i+1}/{len(test_cases)} 実行中...")
                
                # テストケースから各プロバイダーのコンテンツを抽出
                provider_contents = {}
                for provider in providers:
                    if provider in test_case:
                        provider_contents[provider] = test_case[provider]
                
                if provider_contents:
                    comparison = await self.compare_providers(provider_contents, content_type)
                    all_comparisons.append(comparison)
            
            # ベンチマーク分析
            if all_comparisons:
                benchmark_results.update(
                    await self._analyze_benchmark_results(all_comparisons, providers)
                )
            
            benchmark_results['processing_time'] = time.time() - start_time
            
            logger.info(f"✅ プロバイダーベンチマーク完了")
            
            return benchmark_results
            
        except Exception as e:
            logger.error(f"❌ ベンチマーク生成エラー: {e}")
            
            return {
                'success': False,
                'error': f"ベンチマーク生成エラー: {str(e)}",
                'processing_time': time.time() - start_time
            }
    
    async def _analyze_provider_comparison(self, 
                                         validation_results: Dict[str, QualityValidationResult],
                                         content_type: str,
                                         start_time: float) -> CrossProviderComparisonResult:
        """プロバイダー比較の分析"""
        
        # 成功した検証結果のみを使用
        successful_results = {
            provider: result for provider, result in validation_results.items() 
            if result.success
        }
        
        if not successful_results:
            return CrossProviderComparisonResult(
                success=False,
                providers_compared=list(validation_results.keys()),
                content_type=content_type,
                error="有効な検証結果がありません",
                processing_time=time.time() - start_time
            )
        
        # 基本統計の計算
        provider_scores = {provider: result.overall_score for provider, result in successful_results.items()}
        scores = list(provider_scores.values())
        
        # ランキングの作成
        provider_rankings = sorted(provider_scores.keys(), key=lambda p: provider_scores[p], reverse=True)
        
        # 統計値の計算
        average_score = statistics.mean(scores)
        score_variance = statistics.variance(scores) if len(scores) > 1 else 0.0
        best_provider = provider_rankings[0] if provider_rankings else None
        worst_provider = provider_rankings[-1] if provider_rankings else None
        
        # メトリック別比較
        metric_comparisons = {}
        all_metrics = set()
        
        for result in successful_results.values():
            all_metrics.update(result.scores.keys())
        
        for metric in all_metrics:
            metric_comparisons[metric] = {}
            for provider, result in successful_results.items():
                metric_comparisons[metric][provider] = result.scores.get(metric, 0.0)
        
        # 品質一貫性の計算
        quality_consistency = 1.0 - (score_variance / max(average_score, 0.1))
        quality_consistency = max(0.0, min(1.0, quality_consistency))
        
        # プロバイダーの強み・弱みの分析
        provider_strengths, provider_weaknesses = self._analyze_provider_characteristics(
            successful_results, metric_comparisons
        )
        
        # 推奨事項の生成
        recommendations = self._generate_comparison_recommendations(
            provider_scores, metric_comparisons, content_type
        )
        
        return CrossProviderComparisonResult(
            success=True,
            providers_compared=list(validation_results.keys()),
            content_type=content_type,
            provider_scores=provider_scores,
            provider_rankings=provider_rankings,
            average_score=average_score,
            score_variance=score_variance,
            best_provider=best_provider,
            worst_provider=worst_provider,
            metric_comparisons=metric_comparisons,
            quality_consistency=quality_consistency,
            recommendations=recommendations,
            provider_strengths=provider_strengths,
            provider_weaknesses=provider_weaknesses,
            processing_time=time.time() - start_time,
            total_validations=len(validation_results)
        )
    
    def _analyze_provider_characteristics(self, 
                                        results: Dict[str, QualityValidationResult],
                                        metric_comparisons: Dict[str, Dict[str, float]]) -> tuple[Dict[str, List[str]], Dict[str, List[str]]]:
        """プロバイダーの特性分析"""
        
        strengths = {}
        weaknesses = {}
        
        for provider in results.keys():
            strengths[provider] = []
            weaknesses[provider] = []
            
            # 各メトリックでの相対的な強み・弱みを分析
            for metric, provider_scores in metric_comparisons.items():
                if provider in provider_scores:
                    provider_score = provider_scores[provider]
                    other_scores = [score for p, score in provider_scores.items() if p != provider]
                    
                    if other_scores:
                        avg_others = statistics.mean(other_scores)
                        
                        # 強みの判定（他より20%以上高い）
                        if provider_score > avg_others * 1.2:
                            strengths[provider].append(f"{metric}で優秀 ({provider_score:.2f})")
                        
                        # 弱みの判定（他より20%以上低い）
                        elif provider_score < avg_others * 0.8:
                            weaknesses[provider].append(f"{metric}で劣る ({provider_score:.2f})")
            
            # 全体的な特徴の分析
            result = results[provider]
            
            # コスト効率の分析
            if hasattr(result, 'cost') and result.cost is not None:
                if result.cost < 0.001:
                    strengths[provider].append("コスト効率が優秀")
                elif result.cost > 0.01:
                    weaknesses[provider].append("コストが高い")
            
            # 処理速度の分析
            if result.processing_time < 2.0:
                strengths[provider].append("処理速度が高速")
            elif result.processing_time > 10.0:
                weaknesses[provider].append("処理速度が遅い")
            
            # エラー・警告の分析
            if len(result.errors) == 0:
                strengths[provider].append("エラーなし")
            else:
                weaknesses[provider].append(f"エラー {len(result.errors)}件")
            
            if len(result.warnings) <= 1:
                strengths[provider].append("警告が少ない")
            elif len(result.warnings) > 3:
                weaknesses[provider].append(f"警告が多い ({len(result.warnings)}件)")
        
        return strengths, weaknesses
    
    def _generate_comparison_recommendations(self, 
                                           provider_scores: Dict[str, float],
                                           metric_comparisons: Dict[str, Dict[str, float]],
                                           content_type: str) -> List[str]:
        """比較に基づく推奨事項の生成"""
        
        recommendations = []
        
        if not provider_scores:
            return recommendations
        
        # 最高・最低スコアプロバイダー
        best_provider = max(provider_scores.keys(), key=lambda p: provider_scores[p])
        worst_provider = min(provider_scores.keys(), key=lambda p: provider_scores[p])
        
        best_score = provider_scores[best_provider]
        worst_score = provider_scores[worst_provider]
        
        # 基本推奨事項
        if best_score > 0.8:
            recommendations.append(f"品質重視の場合は {best_provider} を推奨します（スコア: {best_score:.2f}）")
        
        if worst_score < 0.6:
            recommendations.append(f"{worst_provider} は品質改善が必要です（スコア: {worst_score:.2f}）")
        
        # スコア差の分析
        score_gap = best_score - worst_score
        if score_gap > 0.3:
            recommendations.append("プロバイダー間の品質差が大きいため、用途に応じた選択が重要です")
        elif score_gap < 0.1:
            recommendations.append("プロバイダー間の品質差は小さく、コストや速度で選択できます")
        
        # メトリック別の推奨事項
        for metric, scores in metric_comparisons.items():
            if len(scores) > 1:
                best_in_metric = max(scores.keys(), key=lambda p: scores[p])
                best_metric_score = scores[best_in_metric]
                
                if best_metric_score > 0.9:
                    recommendations.append(f"{metric}重視の場合は {best_in_metric} が最適です")
        
        # コンテンツタイプ別の推奨事項
        if content_type == 'article':
            recommendations.append("記事生成では構造の明確性と技術的正確性を重視してください")
        elif content_type == 'metadata':
            recommendations.append("メタデータ生成ではSEO最適化とキーワード関連性を重視してください")
        elif content_type == 'diagram':
            recommendations.append("図解生成では構文正確性と視覚的効果性を重視してください")
        
        return recommendations
    
    async def _analyze_benchmark_results(self, 
                                       comparisons: List[CrossProviderComparisonResult],
                                       providers: List[str]) -> Dict[str, Any]:
        """ベンチマーク結果の分析"""
        
        # プロバイダー別の統計
        provider_stats = {}
        for provider in providers:
            scores = []
            wins = 0
            total_comparisons = 0
            
            for comparison in comparisons:
                if comparison.success and provider in comparison.provider_scores:
                    scores.append(comparison.provider_scores[provider])
                    total_comparisons += 1
                    
                    if comparison.best_provider == provider:
                        wins += 1
            
            if scores:
                provider_stats[provider] = {
                    'average_score': statistics.mean(scores),
                    'median_score': statistics.median(scores),
                    'score_std': statistics.stdev(scores) if len(scores) > 1 else 0.0,
                    'win_rate': wins / total_comparisons if total_comparisons > 0 else 0.0,
                    'total_tests': len(scores),
                    'consistency': 1.0 - (statistics.stdev(scores) / statistics.mean(scores)) if len(scores) > 1 and statistics.mean(scores) > 0 else 1.0
                }
        
        # 総合ランキング
        overall_rankings = sorted(
            provider_stats.keys(),
            key=lambda p: (provider_stats[p]['average_score'], provider_stats[p]['win_rate']),
            reverse=True
        )
        
        # 詳細メトリクス
        detailed_metrics = {}
        all_metrics = set()
        
        for comparison in comparisons:
            if comparison.success:
                all_metrics.update(comparison.metric_comparisons.keys())
        
        for metric in all_metrics:
            detailed_metrics[metric] = {}
            for provider in providers:
                metric_scores = []
                
                for comparison in comparisons:
                    if (comparison.success and 
                        metric in comparison.metric_comparisons and 
                        provider in comparison.metric_comparisons[metric]):
                        metric_scores.append(comparison.metric_comparisons[metric][provider])
                
                if metric_scores:
                    detailed_metrics[metric][provider] = {
                        'average': statistics.mean(metric_scores),
                        'median': statistics.median(metric_scores),
                        'std': statistics.stdev(metric_scores) if len(metric_scores) > 1 else 0.0
                    }
        
        # 推奨事項
        recommendations = []
        if overall_rankings:
            best_overall = overall_rankings[0]
            recommendations.append(f"総合的に最も優秀なプロバイダー: {best_overall}")
            
            if len(overall_rankings) > 1:
                most_consistent = min(
                    provider_stats.keys(),
                    key=lambda p: provider_stats[p]['score_std']
                )
                recommendations.append(f"最も一貫性の高いプロバイダー: {most_consistent}")
        
        return {
            'provider_performance': provider_stats,
            'overall_rankings': overall_rankings,
            'detailed_metrics': detailed_metrics,
            'recommendations': recommendations
        }
    
    def _detect_content_type(self, content: Any) -> str:
        """コンテンツタイプの検出"""
        # クラス名やattributeから判定
        class_name = content.__class__.__name__
        
        if 'Article' in class_name:
            return 'article'
        elif 'Metadata' in class_name:
            return 'metadata'
        elif 'Diagram' in class_name:
            return 'diagram'
        elif 'Trend' in class_name:
            return 'trend'
        else:
            return 'unknown'
    
    async def create_quality_dashboard(self, 
                                     validation_results: List[QualityValidationResult]) -> Dict[str, Any]:
        """品質ダッシュボードの作成"""
        
        if not validation_results:
            return {'error': 'ダッシュボード作成用のデータがありません'}
        
        dashboard = {
            'dashboard_timestamp': datetime.now().isoformat(),
            'total_validations': len(validation_results),
            'overview': {},
            'provider_comparison': {},
            'quality_trends': {},
            'alerts': [],
            'recommendations': []
        }
        
        # 概要統計
        successful_results = [r for r in validation_results if r.success]
        
        if successful_results:
            scores = [r.overall_score for r in successful_results]
            
            dashboard['overview'] = {
                'success_rate': len(successful_results) / len(validation_results),
                'average_quality_score': statistics.mean(scores),
                'median_quality_score': statistics.median(scores),
                'quality_variance': statistics.variance(scores) if len(scores) > 1 else 0.0,
                'high_quality_rate': len([s for s in scores if s >= 0.8]) / len(scores),
                'low_quality_rate': len([s for s in scores if s < 0.6]) / len(scores)
            }
        
        # プロバイダー別比較
        provider_data = {}
        for result in successful_results:
            provider = result.provider
            if provider not in provider_data:
                provider_data[provider] = []
            provider_data[provider].append(result.overall_score)
        
        for provider, scores in provider_data.items():
            dashboard['provider_comparison'][provider] = {
                'average_score': statistics.mean(scores),
                'score_count': len(scores),
                'consistency': 1.0 - (statistics.stdev(scores) / statistics.mean(scores)) if len(scores) > 1 and statistics.mean(scores) > 0 else 1.0
            }
        
        # アラートの生成
        if dashboard['overview'].get('success_rate', 0) < 0.8:
            dashboard['alerts'].append("検証成功率が80%を下回っています")
        
        if dashboard['overview'].get('low_quality_rate', 0) > 0.2:
            dashboard['alerts'].append("低品質コンテンツの割合が20%を超えています")
        
        # 推奨事項
        if dashboard['provider_comparison']:
            best_provider = max(
                dashboard['provider_comparison'].keys(),
                key=lambda p: dashboard['provider_comparison'][p]['average_score']
            )
            dashboard['recommendations'].append(f"品質重視の場合は {best_provider} を推奨")
        
        return dashboard


# ユーティリティ関数
async def compare_all_providers(article_contents: Dict[str, Any],
                              metadata_contents: Dict[str, Any],
                              diagram_contents: Dict[str, Any]) -> Dict[str, Any]:
    """全プロバイダーの全コンテンツタイプ比較"""
    
    validator = CrossProviderQualityValidator()
    
    results = {
        'comparison_timestamp': datetime.now().isoformat(),
        'article_comparison': None,
        'metadata_comparison': None,
        'diagram_comparison': None,
        'overall_summary': {}
    }
    
    try:
        # 記事比較
        if article_contents:
            results['article_comparison'] = await validator.compare_providers(
                article_contents, 'article'
            )
        
        # メタデータ比較
        if metadata_contents:
            results['metadata_comparison'] = await validator.compare_providers(
                metadata_contents, 'metadata'
            )
        
        # 図解比較
        if diagram_contents:
            results['diagram_comparison'] = await validator.compare_providers(
                diagram_contents, 'diagram'
            )
        
        # 総合サマリー
        all_providers = set()
        provider_scores = {}
        
        for comparison in [results['article_comparison'], results['metadata_comparison'], results['diagram_comparison']]:
            if comparison and comparison.success:
                all_providers.update(comparison.providers_compared)
                
                for provider, score in comparison.provider_scores.items():
                    if provider not in provider_scores:
                        provider_scores[provider] = []
                    provider_scores[provider].append(score)
        
        # 総合ランキング
        overall_rankings = []
        if provider_scores:
            for provider, scores in provider_scores.items():
                avg_score = statistics.mean(scores)
                overall_rankings.append((provider, avg_score))
            
            overall_rankings.sort(key=lambda x: x[1], reverse=True)
        
        results['overall_summary'] = {
            'providers_evaluated': list(all_providers),
            'overall_rankings': [provider for provider, _ in overall_rankings],
            'provider_average_scores': {provider: statistics.mean(scores) for provider, scores in provider_scores.items()}
        }
        
    except Exception as e:
        results['error'] = f"比較処理エラー: {str(e)}"
    
    return results