#!/usr/bin/env python3
"""
Diagram Quality Validator
図解品質検証器
"""

import asyncio
import time
import re
from typing import Dict, Any, Optional, List
import logging

from .base_validator import BaseQualityValidator, QualityValidationResult
from ..generators.base.diagram_generator import DiagramGenerationResult

logger = logging.getLogger(__name__)

class DiagramQualityValidator(BaseQualityValidator):
    """図解品質検証器"""
    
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
        
        # 品質評価の重み
        self.quality_weights = {
            'syntax_correctness': 0.25,
            'structure_clarity': 0.20,
            'visual_effectiveness': 0.20,
            'content_coverage': 0.15,
            'complexity_balance': 0.10,
            'accessibility': 0.10
        }
        
        # サポートされている図解タイプ
        self.supported_diagram_types = [
            'flowchart', 'sequence', 'class', 'state', 'entity_relationship',
            'mindmap', 'timeline', 'gitgraph', 'user_journey', 'gantt'
        ]
        
        # Mermaid構文パターン
        self.mermaid_patterns = {
            'flowchart': r'^(flowchart|graph)\s+(TD|TB|BT|RL|LR)',
            'sequence': r'^sequenceDiagram',
            'class': r'^classDiagram',
            'state': r'^stateDiagram',
            'mindmap': r'^mindmap',
            'timeline': r'^timeline',
            'gitgraph': r'^gitGraph',
            'journey': r'^journey',
            'gantt': r'^gantt'
        }
        
        logger.info(f"📊 図解品質検証器を初期化しました")
    
    async def validate(self, 
                      content: DiagramGenerationResult, 
                      original_content: Optional[str] = None,
                      **kwargs) -> QualityValidationResult:
        """
        図解品質の検証
        
        Args:
            content: 検証対象の図解結果
            original_content: 元のコンテンツ
            **kwargs: 追加パラメータ
            
        Returns:
            QualityValidationResult: 検証結果
        """
        start_time = time.time()
        
        try:
            # 基本結果オブジェクトの作成
            result = self._create_base_result(
                provider=getattr(content, 'model_used', 'unknown'),
                content_type='diagram'
            )
            
            # 基本要件チェック
            if not self._validate_basic_requirements(content, result):
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            # DiagramGenerationResultの検証
            if not isinstance(content, DiagramGenerationResult):
                result.add_error("DiagramGenerationResult オブジェクトが必要です")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            if not content.success:
                result.add_error(f"図解生成が失敗しています: {content.error}")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            mermaid_code = content.mermaid_code or ""
            diagram_type = content.diagram_type or "unknown"
            
            # 各品質指標の評価
            await self._evaluate_syntax_correctness(mermaid_code, diagram_type, result)
            await self._evaluate_structure_clarity(mermaid_code, diagram_type, result)
            await self._evaluate_visual_effectiveness(mermaid_code, diagram_type, result)
            await self._evaluate_content_coverage(mermaid_code, original_content, result)
            await self._evaluate_complexity_balance(mermaid_code, result)
            await self._evaluate_accessibility(mermaid_code, result)
            
            # 総合スコアの計算
            result.overall_score = self._calculate_overall_score(result)
            
            # 改善提案の生成
            self._generate_improvement_suggestions(content, result)
            
            # 詳細分析（オプション）
            if self.enable_detailed_analysis:
                await self._perform_detailed_analysis(mermaid_code, diagram_type, result)
            
            # メタデータの追加
            result.validation_details.update({
                'mermaid_code_length': len(mermaid_code),
                'diagram_type': diagram_type,
                'style': getattr(content, 'style', 'unknown'),
                'generation_cost': getattr(content, 'cost', 0.0),
                'generation_time': getattr(content, 'processing_time', 0.0),
                'tokens_used': getattr(content, 'tokens_used', 0)
            })
            
            result.processing_time = time.time() - start_time
            
            logger.info(f"✅ 図解品質検証完了 (スコア: {result.overall_score:.2f})")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 図解品質検証エラー: {e}")
            
            result = self._create_base_result("unknown", "diagram")
            result.success = False
            result.add_error(f"検証処理エラー: {str(e)}")
            result.processing_time = time.time() - start_time
            
            return result
    
    async def _evaluate_syntax_correctness(self, 
                                         mermaid_code: str, 
                                         diagram_type: str, 
                                         result: QualityValidationResult):
        """構文正確性の評価"""
        syntax_score = 0.0
        
        if not mermaid_code:
            result.add_error("Mermaidコードが空です")
            result.add_score('syntax_correctness', 0.0, self.quality_weights['syntax_correctness'])
            return
        
        # 図解タイプ宣言の確認
        lines = mermaid_code.strip().split('\n')
        first_line = lines[0].strip() if lines else ""
        
        type_declared = False
        if diagram_type in self.mermaid_patterns:
            pattern = self.mermaid_patterns[diagram_type]
            if re.match(pattern, first_line, re.IGNORECASE):
                syntax_score += 0.3
                type_declared = True
        
        if not type_declared:
            result.add_warning(f"図解タイプ宣言が不正または不明です: {first_line}")
        
        # 基本構文チェック
        syntax_issues = []
        
        # 矢印の構文チェック
        arrow_patterns = [r'-->', r'--->', r'-.->', r'==>', r'-.->']
        valid_arrows = 0
        total_arrows = 0
        
        for line in lines[1:]:  # 最初の行（宣言）をスキップ
            line = line.strip()
            if not line or line.startswith('%%'):  # 空行やコメントをスキップ
                continue
            
            # 矢印の検出
            for pattern in arrow_patterns:
                arrows_in_line = len(re.findall(pattern, line))
                total_arrows += arrows_in_line
                
                # 矢印の前後に適切な要素があるかチェック
                if arrows_in_line > 0:
                    # 簡易的な検証
                    if re.search(r'\w+\s*' + pattern + r'\s*\w+', line):
                        valid_arrows += arrows_in_line
        
        if total_arrows > 0:
            arrow_validity = valid_arrows / total_arrows
            syntax_score += arrow_validity * 0.3
        else:
            # 矢印がない場合（マインドマップなど）
            syntax_score += 0.3
        
        # ノード定義の検証
        node_patterns = [
            r'\w+\[.*?\]',  # 矩形ノード
            r'\w+\(.*?\)',  # 丸角矩形ノード
            r'\w+\{.*?\}',  # 菱形ノード
            r'\w+\(\(.*?\)\)',  # 円形ノード
        ]
        
        valid_nodes = 0
        for line in lines:
            line = line.strip()
            for pattern in node_patterns:
                if re.search(pattern, line):
                    valid_nodes += 1
                    break
        
        if valid_nodes > 0:
            syntax_score += 0.2
        
        # 日本語文字列のクォート確認
        japanese_strings = re.findall(r'[ひらがなカタカナ漢字]+', mermaid_code)
        quoted_japanese = re.findall(r'["\'][^"\']*[ひらがなカタカナ漢字][^"\']*["\']', mermaid_code)
        
        if japanese_strings:
            quote_ratio = len(quoted_japanese) / len(japanese_strings)
            if quote_ratio > 0.8:
                syntax_score += 0.2
            elif quote_ratio > 0.5:
                syntax_score += 0.1
            else:
                result.add_warning("日本語文字列が適切にクォートされていない可能性があります")
        else:
            syntax_score += 0.2  # 日本語がない場合は満点
        
        syntax_score = min(1.0, syntax_score)
        
        result.add_score('syntax_correctness', syntax_score, self.quality_weights['syntax_correctness'])
        
        # 構文に関する提案
        if syntax_score < 0.7:
            result.add_suggestion("Mermaid構文を確認し、正しい形式で記述してください")
        
        if not type_declared:
            result.add_suggestion(f"図解の最初に適切なタイプ宣言（例: {diagram_type}）を追加してください")
        
        result.quality_indicators.update({
            'type_declaration_valid': type_declared,
            'arrow_validity_ratio': valid_arrows / total_arrows if total_arrows > 0 else 1.0,
            'node_count': valid_nodes,
            'japanese_quote_ratio': len(quoted_japanese) / len(japanese_strings) if japanese_strings else 1.0
        })
    
    async def _evaluate_structure_clarity(self, 
                                        mermaid_code: str, 
                                        diagram_type: str, 
                                        result: QualityValidationResult):
        """構造明確性の評価"""
        structure_score = 0.0
        
        lines = [line.strip() for line in mermaid_code.split('\n') if line.strip() and not line.strip().startswith('%%')]
        
        if len(lines) < 2:
            result.add_warning("図解の構造が単純すぎます")
            result.add_score('structure_clarity', 0.3, self.quality_weights['structure_clarity'])
            return
        
        # ノードとエッジの分析
        nodes = set()
        edges = []
        
        for line in lines[1:]:  # 宣言行をスキップ
            # ノードの抽出
            node_matches = re.findall(r'(\w+)(?:\[.*?\]|\(.*?\)|\{.*?\}|\(\(.*?\)\))?', line)
            for match in node_matches:
                nodes.add(match)
            
            # エッジの抽出
            if '-->' in line or '--->' in line or '-.->' in line:
                edges.append(line)
        
        # 構造の評価
        node_count = len(nodes)
        edge_count = len(edges)
        
        # 適切なノード数
        if 3 <= node_count <= 15:
            structure_score += 0.3
        elif 2 <= node_count <= 20:
            structure_score += 0.2
        elif node_count > 0:
            structure_score += 0.1
        
        # 接続性の評価
        if edge_count > 0 and node_count > 1:
            connectivity_ratio = edge_count / max(node_count - 1, 1)  # 最小スパニングツリーとの比較
            if 0.8 <= connectivity_ratio <= 2.0:  # 適度な接続性
                structure_score += 0.3
            elif 0.5 <= connectivity_ratio <= 3.0:
                structure_score += 0.2
            else:
                structure_score += 0.1
        
        # 階層構造の検出（フローチャートの場合）
        if diagram_type == 'flowchart':
            # 開始ノードと終了ノードの検出
            start_nodes = []
            end_nodes = []
            
            for line in edges:
                # 簡易的な開始・終了ノード検出
                if '開始' in line or 'Start' in line or 'start' in line:
                    start_nodes.append(line)
                if '終了' in line or 'End' in line or 'end' in line:
                    end_nodes.append(line)
            
            if start_nodes and end_nodes:
                structure_score += 0.2
            elif start_nodes or end_nodes:
                structure_score += 0.1
        
        # ラベルの明確性
        labeled_elements = len(re.findall(r'\[.*?\]|\(.*?\)|\{.*?\}', mermaid_code))
        if labeled_elements >= node_count * 0.8:
            structure_score += 0.2
        elif labeled_elements >= node_count * 0.5:
            structure_score += 0.1
        
        structure_score = min(1.0, structure_score)
        
        result.add_score('structure_clarity', structure_score, self.quality_weights['structure_clarity'])
        
        # 構造に関する提案
        if node_count < 3:
            result.add_suggestion("図解にもう少し詳細な要素を追加してください")
        elif node_count > 20:
            result.add_suggestion("図解が複雑すぎます。重要な要素に絞り込んでください")
        
        if edge_count == 0 and diagram_type in ['flowchart', 'sequence']:
            result.add_suggestion("要素間の関係を矢印で明確に示してください")
        
        result.quality_indicators.update({
            'node_count': node_count,
            'edge_count': edge_count,
            'connectivity_ratio': edge_count / max(node_count - 1, 1) if node_count > 1 else 0,
            'labeled_elements_ratio': labeled_elements / node_count if node_count > 0 else 0
        })
    
    async def _evaluate_visual_effectiveness(self, 
                                           mermaid_code: str, 
                                           diagram_type: str, 
                                           result: QualityValidationResult):
        """視覚的効果性の評価"""
        visual_score = 0.0
        
        # ノードの種類の多様性
        node_types = {
            'rectangle': len(re.findall(r'\[.*?\]', mermaid_code)),
            'rounded': len(re.findall(r'\(.*?\)', mermaid_code)),
            'diamond': len(re.findall(r'\{.*?\}', mermaid_code)),
            'circle': len(re.findall(r'\(\(.*?\)\)', mermaid_code))
        }
        
        used_node_types = sum(1 for count in node_types.values() if count > 0)
        if used_node_types >= 2:
            visual_score += 0.3
        elif used_node_types >= 1:
            visual_score += 0.2
        
        # 矢印の種類の多様性
        arrow_types = {
            'solid': len(re.findall(r'-->', mermaid_code)),
            'thick': len(re.findall(r'===>', mermaid_code)),
            'dotted': len(re.findall(r'-.->', mermaid_code)),
            'long': len(re.findall(r'--->', mermaid_code))
        }
        
        used_arrow_types = sum(1 for count in arrow_types.values() if count > 0)
        if used_arrow_types >= 2:
            visual_score += 0.2
        elif used_arrow_types >= 1:
            visual_score += 0.1
        
        # ラベルの適切性
        labels = re.findall(r'(?:\[|\(|\{|\(\()([^)\]}\)]+)(?:\]|\)|\}|\)\))', mermaid_code)
        if labels:
            # ラベルの長さの適切性
            appropriate_labels = [label for label in labels if 2 <= len(label) <= 20]
            label_quality = len(appropriate_labels) / len(labels)
            visual_score += label_quality * 0.2
        
        # 日本語の使用（理解しやすさ）
        has_japanese = bool(re.search(r'[ひらがなカタカナ漢字]', mermaid_code))
        if has_japanese:
            visual_score += 0.1
        
        # スタイリングの使用（クラス定義など）
        has_styling = bool(re.search(r'class\s+\w+\s+\w+', mermaid_code)) or bool(re.search(r'style\s+\w+', mermaid_code))
        if has_styling:
            visual_score += 0.2
        
        visual_score = min(1.0, visual_score)
        
        result.add_score('visual_effectiveness', visual_score, self.quality_weights['visual_effectiveness'])
        
        # 視覚的効果に関する提案
        if used_node_types < 2 and diagram_type == 'flowchart':
            result.add_suggestion("異なる種類のノード（矩形、菱形など）を使って情報を区別してください")
        
        if not has_japanese:
            result.add_suggestion("日本語のラベルを使用して理解しやすくしてください")
        
        result.quality_indicators.update({
            'node_type_variety': used_node_types,
            'arrow_type_variety': used_arrow_types,
            'has_japanese_labels': has_japanese,
            'has_styling': has_styling,
            'label_count': len(labels)
        })
    
    async def _evaluate_content_coverage(self, 
                                       mermaid_code: str, 
                                       original_content: Optional[str], 
                                       result: QualityValidationResult):
        """コンテンツカバレッジの評価"""
        coverage_score = 0.0
        
        if not original_content:
            # 元コンテンツがない場合は基本的な評価のみ
            coverage_score = 0.7
            result.add_score('content_coverage', coverage_score, self.quality_weights['content_coverage'])
            result.quality_indicators['content_coverage_available'] = False
            return
        
        # 元コンテンツから重要な概念を抽出
        important_terms = self._extract_important_terms(original_content)
        
        # 図解に含まれている概念をチェック
        diagram_text = mermaid_code.lower()
        covered_terms = [term for term in important_terms if term.lower() in diagram_text]
        
        if important_terms:
            coverage_ratio = len(covered_terms) / len(important_terms)
            coverage_score += coverage_ratio * 0.6
        else:
            coverage_score += 0.3
        
        # 図解の情報密度
        diagram_words = len(re.findall(r'\w+', mermaid_code))
        content_words = len(original_content.split()) if original_content else 1
        
        # 適切な情報密度（元コンテンツの5-20%程度が理想）
        density_ratio = diagram_words / content_words
        if 0.05 <= density_ratio <= 0.2:
            coverage_score += 0.3
        elif 0.02 <= density_ratio <= 0.3:
            coverage_score += 0.2
        else:
            coverage_score += 0.1
        
        # 構造的な表現
        has_process_flow = bool(re.search(r'(開始|終了|処理|判定|入力|出力)', mermaid_code))
        if has_process_flow:
            coverage_score += 0.1
        
        coverage_score = min(1.0, coverage_score)
        
        result.add_score('content_coverage', coverage_score, self.quality_weights['content_coverage'])
        
        # カバレッジに関する提案
        if coverage_ratio < 0.5:
            result.add_suggestion("元コンテンツの重要な概念をより多く図解に含めてください")
        
        if density_ratio < 0.02:
            result.add_suggestion("図解の情報量を増やしてください")
        elif density_ratio > 0.3:
            result.add_suggestion("図解を簡潔にして重要な情報に絞り込んでください")
        
        result.quality_indicators.update({
            'content_coverage_available': True,
            'important_terms_count': len(important_terms),
            'covered_terms_count': len(covered_terms),
            'coverage_ratio': coverage_ratio,
            'information_density': density_ratio
        })
    
    async def _evaluate_complexity_balance(self, mermaid_code: str, result: QualityValidationResult):
        """複雑度バランスの評価"""
        complexity_score = 0.0
        
        lines = [line.strip() for line in mermaid_code.split('\n') if line.strip() and not line.strip().startswith('%%')]
        
        # 基本的な複雑度指標
        total_lines = len(lines)
        node_count = len(re.findall(r'\w+(?:\[.*?\]|\(.*?\)|\{.*?\}|\(\(.*?\)\))', mermaid_code))
        edge_count = len(re.findall(r'-->|===>|-\.->|--->', mermaid_code))
        
        # 適切な複雑度の評価
        if 5 <= total_lines <= 20:
            complexity_score += 0.3
        elif 3 <= total_lines <= 30:
            complexity_score += 0.2
        else:
            complexity_score += 0.1
        
        # ノード数の適切性
        if 3 <= node_count <= 12:
            complexity_score += 0.3
        elif 2 <= node_count <= 20:
            complexity_score += 0.2
        else:
            complexity_score += 0.1
        
        # 接続の複雑度
        if node_count > 0:
            connection_density = edge_count / node_count
            if 0.5 <= connection_density <= 2.0:
                complexity_score += 0.2
            elif 0.3 <= connection_density <= 3.0:
                complexity_score += 0.1
        
        # ネストの深さ（サブグラフなど）
        nesting_level = mermaid_code.count('subgraph')
        if nesting_level <= 2:
            complexity_score += 0.2
        elif nesting_level <= 4:
            complexity_score += 0.1
        
        complexity_score = min(1.0, complexity_score)
        
        result.add_score('complexity_balance', complexity_score, self.quality_weights['complexity_balance'])
        
        # 複雑度に関する提案
        if total_lines > 30:
            result.add_suggestion("図解が複雑すぎます。重要な要素に絞り込んでください")
        elif total_lines < 3:
            result.add_suggestion("図解にもう少し詳細を追加してください")
        
        if node_count > 20:
            result.add_suggestion("ノード数が多すぎます。グループ化を検討してください")
        
        result.quality_indicators.update({
            'total_lines': total_lines,
            'node_count': node_count,
            'edge_count': edge_count,
            'connection_density': edge_count / node_count if node_count > 0 else 0,
            'nesting_level': nesting_level
        })
    
    async def _evaluate_accessibility(self, mermaid_code: str, result: QualityValidationResult):
        """アクセシビリティの評価"""
        accessibility_score = 0.0
        
        # 明確なラベル
        labels = re.findall(r'(?:\[|\(|\{|\(\()([^)\]}\)]+)(?:\]|\)|\}|\)\))', mermaid_code)
        meaningful_labels = [label for label in labels if len(label) > 1 and not label.isdigit()]
        
        if labels:
            label_quality = len(meaningful_labels) / len(labels)
            accessibility_score += label_quality * 0.4
        
        # 日本語の使用（理解しやすさ）
        has_japanese = bool(re.search(r'[ひらがなカタカナ漢字]', mermaid_code))
        if has_japanese:
            accessibility_score += 0.3
        
        # 論理的な流れ
        has_logical_flow = bool(re.search(r'(開始|終了|次|前|上|下)', mermaid_code))
        if has_logical_flow:
            accessibility_score += 0.2
        
        # 色やスタイルの使用（視覚的区別）
        has_visual_distinction = bool(re.search(r'(class|style|fill|stroke)', mermaid_code))
        if has_visual_distinction:
            accessibility_score += 0.1
        
        accessibility_score = min(1.0, accessibility_score)
        
        result.add_score('accessibility', accessibility_score, self.quality_weights['accessibility'])
        
        # アクセシビリティに関する提案
        if not has_japanese:
            result.add_suggestion("日本語のラベルを使用して理解しやすくしてください")
        
        if len(meaningful_labels) < len(labels) * 0.8:
            result.add_suggestion("より意味のあるラベルを使用してください")
        
        result.quality_indicators.update({
            'has_meaningful_labels': len(meaningful_labels) > 0,
            'label_quality_ratio': len(meaningful_labels) / len(labels) if labels else 0,
            'has_japanese': has_japanese,
            'has_logical_flow': has_logical_flow,
            'has_visual_distinction': has_visual_distinction
        })
    
    def _extract_important_terms(self, content: str) -> List[str]:
        """重要な用語を抽出"""
        # 簡易的な重要用語抽出
        important_patterns = [
            r'[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*',  # 固有名詞
            r'[ひらがなカタカナ漢字]{3,}',  # 日本語の重要語
            r'\d+[年月日時分秒]',  # 時間表現
            r'[0-9]+[%％]',  # パーセンテージ
        ]
        
        terms = []
        for pattern in important_patterns:
            matches = re.findall(pattern, content)
            terms.extend(matches)
        
        # 頻出する技術用語
        tech_terms = ['AI', 'API', 'システム', 'データ', 'プロセス', 'フロー', '処理', '機能', '方法', '手順']
        for term in tech_terms:
            if term in content:
                terms.append(term)
        
        return list(set(terms))  # 重複を除去
    
    def _calculate_overall_score(self, result: QualityValidationResult) -> float:
        """総合スコアの計算"""
        if not result.scores:
            return 0.0
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for metric, score in result.scores.items():
            weight = self.quality_weights.get(metric, 1.0)
            weighted_score += score * weight
            total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _generate_improvement_suggestions(self, 
                                        content: DiagramGenerationResult, 
                                        result: QualityValidationResult):
        """改善提案の生成"""
        # 具体的な改善提案
        if result.scores.get('syntax_correctness', 0) < 0.7:
            result.add_suggestion("Mermaid構文エラーを修正してください")
        
        if result.scores.get('structure_clarity', 0) < 0.7:
            result.add_suggestion("図解の構造をより明確にしてください")
        
        if result.scores.get('visual_effectiveness', 0) < 0.7:
            result.add_suggestion("視覚的な効果を高めるために異なるノードタイプを使用してください")
        
        if result.scores.get('content_coverage', 0) < 0.7:
            result.add_suggestion("元コンテンツの重要な要素をより多く含めてください")
        
        if result.scores.get('complexity_balance', 0) < 0.7:
            result.add_suggestion("図解の複雑度を適切なレベルに調整してください")
        
        if result.scores.get('accessibility', 0) < 0.7:
            result.add_suggestion("理解しやすいラベルと構造を使用してください")
    
    async def _perform_detailed_analysis(self, 
                                       mermaid_code: str, 
                                       diagram_type: str, 
                                       result: QualityValidationResult):
        """詳細分析の実行"""
        detailed_analysis = {
            'syntax_analysis': self._analyze_syntax_details(mermaid_code),
            'layout_analysis': self._analyze_layout_quality(mermaid_code, diagram_type),
            'semantic_analysis': self._analyze_semantic_structure(mermaid_code),
            'rendering_analysis': self._analyze_rendering_potential(mermaid_code)
        }
        
        result.validation_details['detailed_analysis'] = detailed_analysis
    
    def _analyze_syntax_details(self, mermaid_code: str) -> Dict[str, Any]:
        """構文の詳細分析"""
        return {
            'total_lines': len(mermaid_code.split('\n')),
            'comment_lines': len(re.findall(r'%%.*', mermaid_code)),
            'empty_lines': len([line for line in mermaid_code.split('\n') if not line.strip()]),
            'syntax_errors': [],  # 実際の実装では詳細なエラー検出
            'warnings': []
        }
    
    def _analyze_layout_quality(self, mermaid_code: str, diagram_type: str) -> Dict[str, Any]:
        """レイアウト品質の分析"""
        return {
            'diagram_type': diagram_type,
            'estimated_width': 'medium',  # 実際の実装では計算
            'estimated_height': 'medium',
            'layout_direction': self._detect_layout_direction(mermaid_code),
            'balance_score': 0.8  # 実際の実装では計算
        }
    
    def _analyze_semantic_structure(self, mermaid_code: str) -> Dict[str, Any]:
        """意味構造の分析"""
        return {
            'has_start_end': bool(re.search(r'(開始|終了|start|end)', mermaid_code, re.IGNORECASE)),
            'has_decision_points': bool(re.search(r'\{.*?\}', mermaid_code)),
            'has_processes': bool(re.search(r'\[.*?\]', mermaid_code)),
            'semantic_completeness': 0.8  # 実際の実装では計算
        }
    
    def _analyze_rendering_potential(self, mermaid_code: str) -> Dict[str, Any]:
        """レンダリング可能性の分析"""
        return {
            'estimated_render_success': True,  # 実際の実装では検証
            'potential_issues': [],
            'optimization_suggestions': [],
            'compatibility_score': 0.9
        }
    
    def _detect_layout_direction(self, mermaid_code: str) -> str:
        """レイアウト方向の検出"""
        if re.search(r'(TD|TB)', mermaid_code):
            return 'top-down'
        elif re.search(r'(BT)', mermaid_code):
            return 'bottom-top'
        elif re.search(r'(LR)', mermaid_code):
            return 'left-right'
        elif re.search(r'(RL)', mermaid_code):
            return 'right-left'
        else:
            return 'default'