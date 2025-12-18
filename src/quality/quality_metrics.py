#!/usr/bin/env python3
"""
Quality Metrics and Benchmarking System
品質メトリクスとベンチマークシステム
"""

import asyncio
import time
import statistics
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import json
import logging

from .base_validator import QualityValidationResult

logger = logging.getLogger(__name__)

@dataclass
class QualityMetrics:
    """品質メトリクス"""
    
    # 基本情報
    provider: str
    content_type: str
    measurement_period: str
    
    # 品質指標
    average_quality_score: float = 0.0
    median_quality_score: float = 0.0
    quality_variance: float = 0.0
    
    # 成功率指標
    success_rate: float = 0.0
    error_rate: float = 0.0
    warning_rate: float = 0.0
    
    # パフォーマンス指標
    average_processing_time: float = 0.0
    average_cost: float = 0.0
    cost_per_quality_point: float = 0.0
    
    # 一貫性指標
    consistency_score: float = 0.0
    reliability_score: float = 0.0
    
    # 詳細統計
    total_validations: int = 0
    high_quality_count: int = 0  # スコア >= 0.8
    medium_quality_count: int = 0  # 0.6 <= スコア < 0.8
    low_quality_count: int = 0  # スコア < 0.6
    
    # 時系列データ
    quality_trend: List[float] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'provider': self.provider,
            'content_type': self.content_type,
            'measurement_period': self.measurement_period,
            'average_quality_score': self.average_quality_score,
            'median_quality_score': self.median_quality_score,
            'quality_variance': self.quality_variance,
            'success_rate': self.success_rate,
            'error_rate': self.error_rate,
            'warning_rate': self.warning_rate,
            'average_processing_time': self.average_processing_time,
            'average_cost': self.average_cost,
            'cost_per_quality_point': self.cost_per_quality_point,
            'consistency_score': self.consistency_score,
            'reliability_score': self.reliability_score,
            'total_validations': self.total_validations,
            'high_quality_count': self.high_quality_count,
            'medium_quality_count': self.medium_quality_count,
            'low_quality_count': self.low_quality_count,
            'quality_trend': self.quality_trend,
            'timestamp': self.timestamp.isoformat()
        }


@dataclass
class QualityBenchmark:
    """品質ベンチマーク"""
    
    # ベンチマーク情報
    benchmark_name: str
    benchmark_version: str
    created_at: datetime = field(default_factory=datetime.now)
    
    # テスト設定
    test_cases_count: int = 0
    providers_tested: List[str] = field(default_factory=list)
    content_types: List[str] = field(default_factory=list)
    
    # ベンチマーク結果
    provider_rankings: Dict[str, int] = field(default_factory=dict)  # provider -> rank
    provider_scores: Dict[str, float] = field(default_factory=dict)  # provider -> score
    
    # 詳細メトリクス
    detailed_metrics: Dict[str, QualityMetrics] = field(default_factory=dict)
    
    # 比較分析
    best_provider: Optional[str] = None
    most_consistent_provider: Optional[str] = None
    most_cost_effective_provider: Optional[str] = None
    
    # 推奨事項
    recommendations: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """辞書形式に変換"""
        return {
            'benchmark_name': self.benchmark_name,
            'benchmark_version': self.benchmark_version,
            'created_at': self.created_at.isoformat(),
            'test_cases_count': self.test_cases_count,
            'providers_tested': self.providers_tested,
            'content_types': self.content_types,
            'provider_rankings': self.provider_rankings,
            'provider_scores': self.provider_scores,
            'detailed_metrics': {k: v.to_dict() for k, v in self.detailed_metrics.items()},
            'best_provider': self.best_provider,
            'most_consistent_provider': self.most_consistent_provider,
            'most_cost_effective_provider': self.most_cost_effective_provider,
            'recommendations': self.recommendations
        }


class QualityMetricsCollector:
    """品質メトリクス収集器"""
    
    def __init__(self):
        """初期化"""
        self.metrics_history: List[QualityValidationResult] = []
        self.benchmarks: Dict[str, QualityBenchmark] = {}
        
        logger.info("📊 品質メトリクス収集器を初期化しました")
    
    def add_validation_result(self, result: QualityValidationResult):
        """検証結果を追加"""
        self.metrics_history.append(result)
        logger.debug(f"検証結果を追加: {result.provider} - {result.content_type}")
    
    def calculate_metrics(self, 
                         provider: str,
                         content_type: str,
                         period_days: int = 30) -> QualityMetrics:
        """指定期間のメトリクスを計算"""
        
        # 期間内の結果をフィルタ
        cutoff_date = datetime.now() - timedelta(days=period_days)
        filtered_results = [
            result for result in self.metrics_history
            if (result.provider == provider and 
                result.content_type == content_type and
                result.validation_timestamp >= cutoff_date)
        ]
        
        if not filtered_results:
            return QualityMetrics(
                provider=provider,
                content_type=content_type,
                measurement_period=f"{period_days}日間"
            )
        
        # 成功した結果のみで品質計算
        successful_results = [r for r in filtered_results if r.success]
        
        metrics = QualityMetrics(
            provider=provider,
            content_type=content_type,
            measurement_period=f"{period_days}日間",
            total_validations=len(filtered_results)
        )
        
        # 成功率の計算
        metrics.success_rate = len(successful_results) / len(filtered_results)
        metrics.error_rate = len([r for r in filtered_results if r.errors]) / len(filtered_results)
        metrics.warning_rate = len([r for r in filtered_results if r.warnings]) / len(filtered_results)
        
        if successful_results:
            # 品質スコアの統計
            quality_scores = [r.overall_score for r in successful_results]
            metrics.average_quality_score = statistics.mean(quality_scores)
            metrics.median_quality_score = statistics.median(quality_scores)
            metrics.quality_variance = statistics.variance(quality_scores) if len(quality_scores) > 1 else 0.0
            
            # 品質分布
            metrics.high_quality_count = len([s for s in quality_scores if s >= 0.8])
            metrics.medium_quality_count = len([s for s in quality_scores if 0.6 <= s < 0.8])
            metrics.low_quality_count = len([s for s in quality_scores if s < 0.6])
            
            # パフォーマンス指標
            processing_times = [r.processing_time for r in successful_results if r.processing_time > 0]
            if processing_times:
                metrics.average_processing_time = statistics.mean(processing_times)
            
            # コスト指標（利用可能な場合）
            costs = []
            for r in successful_results:
                if hasattr(r, 'cost') and r.cost is not None and r.cost > 0:
                    costs.append(r.cost)
            
            if costs:
                metrics.average_cost = statistics.mean(costs)
                metrics.cost_per_quality_point = metrics.average_cost / max(metrics.average_quality_score, 0.1)
            
            # 一貫性スコア
            if len(quality_scores) > 1:
                cv = statistics.stdev(quality_scores) / metrics.average_quality_score
                metrics.consistency_score = max(0.0, 1.0 - cv)
            else:
                metrics.consistency_score = 1.0
            
            # 信頼性スコア（成功率と一貫性の組み合わせ）
            metrics.reliability_score = (metrics.success_rate + metrics.consistency_score) / 2
            
            # 品質トレンド（時系列）
            sorted_results = sorted(successful_results, key=lambda r: r.validation_timestamp)
            metrics.quality_trend = [r.overall_score for r in sorted_results[-10:]]  # 最新10件
        
        return metrics
    
    def compare_providers(self, 
                         providers: List[str],
                         content_type: str,
                         period_days: int = 30) -> Dict[str, Any]:
        """プロバイダー間の比較分析"""
        
        comparison = {
            'comparison_timestamp': datetime.now().isoformat(),
            'providers': providers,
            'content_type': content_type,
            'period_days': period_days,
            'provider_metrics': {},
            'rankings': {},
            'analysis': {}
        }
        
        # 各プロバイダーのメトリクス計算
        provider_metrics = {}
        for provider in providers:
            metrics = self.calculate_metrics(provider, content_type, period_days)
            provider_metrics[provider] = metrics
            comparison['provider_metrics'][provider] = metrics.to_dict()
        
        # ランキング作成
        if provider_metrics:
            # 品質スコアランキング
            quality_ranking = sorted(
                provider_metrics.keys(),
                key=lambda p: provider_metrics[p].average_quality_score,
                reverse=True
            )
            
            # 一貫性ランキング
            consistency_ranking = sorted(
                provider_metrics.keys(),
                key=lambda p: provider_metrics[p].consistency_score,
                reverse=True
            )
            
            # コスト効率ランキング
            cost_efficiency_ranking = []
            providers_with_cost = [
                p for p in provider_metrics.keys()
                if provider_metrics[p].cost_per_quality_point > 0
            ]
            if providers_with_cost:
                cost_efficiency_ranking = sorted(
                    providers_with_cost,
                    key=lambda p: provider_metrics[p].cost_per_quality_point
                )
            
            comparison['rankings'] = {
                'quality': quality_ranking,
                'consistency': consistency_ranking,
                'cost_efficiency': cost_efficiency_ranking
            }
            
            # 分析結果
            comparison['analysis'] = {
                'best_quality': quality_ranking[0] if quality_ranking else None,
                'most_consistent': consistency_ranking[0] if consistency_ranking else None,
                'most_cost_effective': cost_efficiency_ranking[0] if cost_efficiency_ranking else None,
                'quality_gap': (
                    provider_metrics[quality_ranking[0]].average_quality_score -
                    provider_metrics[quality_ranking[-1]].average_quality_score
                ) if len(quality_ranking) > 1 else 0.0
            }
        
        return comparison
    
    def create_benchmark(self, 
                        benchmark_name: str,
                        test_results: List[Dict[str, QualityValidationResult]],
                        benchmark_version: str = "1.0") -> QualityBenchmark:
        """ベンチマークを作成"""
        
        benchmark = QualityBenchmark(
            benchmark_name=benchmark_name,
            benchmark_version=benchmark_version,
            test_cases_count=len(test_results)
        )
        
        # プロバイダーとコンテンツタイプの収集
        all_providers = set()
        all_content_types = set()
        
        for test_case in test_results:
            for provider, result in test_case.items():
                all_providers.add(provider)
                all_content_types.add(result.content_type)
        
        benchmark.providers_tested = list(all_providers)
        benchmark.content_types = list(all_content_types)
        
        # プロバイダー別スコア計算
        provider_scores = {}
        for provider in all_providers:
            scores = []
            for test_case in test_results:
                if provider in test_case and test_case[provider].success:
                    scores.append(test_case[provider].overall_score)
            
            if scores:
                provider_scores[provider] = statistics.mean(scores)
            else:
                provider_scores[provider] = 0.0
        
        benchmark.provider_scores = provider_scores
        
        # ランキング作成
        sorted_providers = sorted(
            provider_scores.keys(),
            key=lambda p: provider_scores[p],
            reverse=True
        )
        
        for i, provider in enumerate(sorted_providers):
            benchmark.provider_rankings[provider] = i + 1
        
        # 最優秀プロバイダーの特定
        if sorted_providers:
            benchmark.best_provider = sorted_providers[0]
            
            # 一貫性の計算
            consistency_scores = {}
            for provider in all_providers:
                scores = []
                for test_case in test_results:
                    if provider in test_case and test_case[provider].success:
                        scores.append(test_case[provider].overall_score)
                
                if len(scores) > 1:
                    cv = statistics.stdev(scores) / statistics.mean(scores)
                    consistency_scores[provider] = 1.0 - cv
                else:
                    consistency_scores[provider] = 1.0 if scores else 0.0
            
            benchmark.most_consistent_provider = max(
                consistency_scores.keys(),
                key=lambda p: consistency_scores[p]
            )
            
            # コスト効率の計算
            cost_efficiency = {}
            for provider in all_providers:
                costs = []
                scores = []
                
                for test_case in test_results:
                    if provider in test_case and test_case[provider].success:
                        result = test_case[provider]
                        if hasattr(result, 'cost') and result.cost is not None and result.cost > 0:
                            costs.append(result.cost)
                            scores.append(result.overall_score)
                
                if costs and scores:
                    avg_cost = statistics.mean(costs)
                    avg_score = statistics.mean(scores)
                    cost_efficiency[provider] = avg_score / avg_cost
            
            if cost_efficiency:
                benchmark.most_cost_effective_provider = max(
                    cost_efficiency.keys(),
                    key=lambda p: cost_efficiency[p]
                )
        
        # 詳細メトリクスの計算
        for provider in all_providers:
            for content_type in all_content_types:
                key = f"{provider}_{content_type}"
                
                # 該当する結果を収集
                relevant_results = []
                for test_case in test_results:
                    if (provider in test_case and 
                        test_case[provider].content_type == content_type):
                        relevant_results.append(test_case[provider])
                
                if relevant_results:
                    # 一時的にメトリクス履歴に追加
                    original_history = self.metrics_history.copy()
                    self.metrics_history = relevant_results
                    
                    metrics = self.calculate_metrics(provider, content_type, 365)  # 全期間
                    benchmark.detailed_metrics[key] = metrics
                    
                    # 履歴を復元
                    self.metrics_history = original_history
        
        # 推奨事項の生成
        benchmark.recommendations = self._generate_benchmark_recommendations(benchmark)
        
        # ベンチマークを保存
        self.benchmarks[benchmark_name] = benchmark
        
        logger.info(f"✅ ベンチマーク '{benchmark_name}' を作成しました")
        
        return benchmark
    
    def _generate_benchmark_recommendations(self, benchmark: QualityBenchmark) -> List[str]:
        """ベンチマーク推奨事項の生成"""
        
        recommendations = []
        
        if benchmark.best_provider:
            best_score = benchmark.provider_scores.get(benchmark.best_provider, 0)
            recommendations.append(
                f"総合的に最も優秀: {benchmark.best_provider} (スコア: {best_score:.2f})"
            )
        
        if benchmark.most_consistent_provider:
            recommendations.append(
                f"最も一貫性が高い: {benchmark.most_consistent_provider}"
            )
        
        if benchmark.most_cost_effective_provider:
            recommendations.append(
                f"最もコスト効率が良い: {benchmark.most_cost_effective_provider}"
            )
        
        # スコア分布の分析
        if benchmark.provider_scores:
            scores = list(benchmark.provider_scores.values())
            score_range = max(scores) - min(scores)
            
            if score_range > 0.3:
                recommendations.append("プロバイダー間の品質差が大きいため、用途に応じた選択が重要")
            elif score_range < 0.1:
                recommendations.append("プロバイダー間の品質差は小さく、コストや速度で選択可能")
        
        # コンテンツタイプ別の推奨
        for content_type in benchmark.content_types:
            type_scores = {}
            for provider in benchmark.providers_tested:
                key = f"{provider}_{content_type}"
                if key in benchmark.detailed_metrics:
                    type_scores[provider] = benchmark.detailed_metrics[key].average_quality_score
            
            if type_scores:
                best_for_type = max(type_scores.keys(), key=lambda p: type_scores[p])
                recommendations.append(
                    f"{content_type}生成には {best_for_type} を推奨"
                )
        
        return recommendations
    
    def export_metrics(self, 
                      provider: Optional[str] = None,
                      content_type: Optional[str] = None,
                      format: str = "json") -> Union[str, Dict[str, Any]]:
        """メトリクスのエクスポート"""
        
        # フィルタリング
        filtered_results = self.metrics_history
        
        if provider:
            filtered_results = [r for r in filtered_results if r.provider == provider]
        
        if content_type:
            filtered_results = [r for r in filtered_results if r.content_type == content_type]
        
        # データの準備
        export_data = {
            'export_timestamp': datetime.now().isoformat(),
            'total_results': len(filtered_results),
            'filters': {
                'provider': provider,
                'content_type': content_type
            },
            'results': [result.to_dict() for result in filtered_results],
            'benchmarks': {name: benchmark.to_dict() for name, benchmark in self.benchmarks.items()}
        }
        
        if format.lower() == "json":
            return json.dumps(export_data, indent=2, ensure_ascii=False)
        else:
            return export_data
    
    def get_quality_summary(self, period_days: int = 30) -> Dict[str, Any]:
        """品質サマリーの取得"""
        
        cutoff_date = datetime.now() - timedelta(days=period_days)
        recent_results = [
            r for r in self.metrics_history
            if r.validation_timestamp >= cutoff_date
        ]
        
        if not recent_results:
            return {'error': f'過去{period_days}日間のデータがありません'}
        
        successful_results = [r for r in recent_results if r.success]
        
        summary = {
            'period': f"{period_days}日間",
            'total_validations': len(recent_results),
            'successful_validations': len(successful_results),
            'success_rate': len(successful_results) / len(recent_results),
            'provider_summary': {},
            'content_type_summary': {},
            'quality_distribution': {
                'high_quality': 0,  # >= 0.8
                'medium_quality': 0,  # 0.6-0.8
                'low_quality': 0  # < 0.6
            },
            'trends': {}
        }
        
        if successful_results:
            # 全体統計
            scores = [r.overall_score for r in successful_results]
            summary['average_quality_score'] = statistics.mean(scores)
            summary['median_quality_score'] = statistics.median(scores)
            
            # 品質分布
            summary['quality_distribution']['high_quality'] = len([s for s in scores if s >= 0.8])
            summary['quality_distribution']['medium_quality'] = len([s for s in scores if 0.6 <= s < 0.8])
            summary['quality_distribution']['low_quality'] = len([s for s in scores if s < 0.6])
            
            # プロバイダー別サマリー
            providers = set(r.provider for r in successful_results)
            for provider in providers:
                provider_results = [r for r in successful_results if r.provider == provider]
                provider_scores = [r.overall_score for r in provider_results]
                
                summary['provider_summary'][provider] = {
                    'count': len(provider_results),
                    'average_score': statistics.mean(provider_scores),
                    'success_rate': len(provider_results) / len([r for r in recent_results if r.provider == provider])
                }
            
            # コンテンツタイプ別サマリー
            content_types = set(r.content_type for r in successful_results)
            for content_type in content_types:
                type_results = [r for r in successful_results if r.content_type == content_type]
                type_scores = [r.overall_score for r in type_results]
                
                summary['content_type_summary'][content_type] = {
                    'count': len(type_results),
                    'average_score': statistics.mean(type_scores)
                }
        
        return summary