#!/usr/bin/env python3
"""
有料コンテンツファイル管理システム

有料コンテンツの保存、管理、出力を担当するユーティリティクラス。
"""

import os
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class PremiumFileManager:
    """有料コンテンツファイル管理クラス"""
    
    def __init__(self, base_output_dir: str = "output/premium_content"):
        """
        初期化
        
        Args:
            base_output_dir: 基本出力ディレクトリ
        """
        self.base_output_dir = Path(base_output_dir)
        self.setup_directories()
    
    def setup_directories(self):
        """必要なディレクトリを作成"""
        try:
            # メインディレクトリ
            self.base_output_dir.mkdir(parents=True, exist_ok=True)
            
            # サブディレクトリ
            subdirs = [
                "content",           # メインコンテンツ
                "reports",           # 詳細レポート
                "marketing",         # マーケティング素材
                "platform_optimized", # プラットフォーム最適化版
                "archives"           # アーカイブ
            ]
            
            for subdir in subdirs:
                (self.base_output_dir / subdir).mkdir(exist_ok=True)
            
            logger.info(f"📁 有料コンテンツディレクトリを初期化: {self.base_output_dir}")
            
        except Exception as e:
            logger.error(f"❌ ディレクトリ作成エラー: {e}")
            raise
    
    def generate_filename(self, title: str, content_type: str = "content", 
                         platform: str = None, extension: str = "md") -> str:
        """
        ファイル名を生成
        
        Args:
            title: コンテンツタイトル
            content_type: コンテンツタイプ（content, report, marketing等）
            platform: プラットフォーム名
            extension: ファイル拡張子
            
        Returns:
            生成されたファイル名
        """
        try:
            # タイムスタンプ
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # タイトルをファイル名用に変換
            safe_title = "".join(c for c in title[:30] if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_title = safe_title.replace(' ', '_')
            
            # ファイル名構築
            filename_parts = [timestamp, safe_title]
            
            if platform:
                filename_parts.append(platform)
            
            if content_type != "content":
                filename_parts.append(content_type)
            
            filename = "_".join(filename_parts) + f".{extension}"
            
            return filename
            
        except Exception as e:
            logger.error(f"❌ ファイル名生成エラー: {e}")
            return f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_content.{extension}"
    
    def save_main_content(self, result: Dict[str, Any]) -> Path:
        """
        メインコンテンツを保存
        
        Args:
            result: 生成結果辞書
            
        Returns:
            保存されたファイルのパス
        """
        try:
            title = result.get('title', 'Untitled')
            content = result.get('content', '')
            platform = result.get('platform', 'note')
            
            # ファイル名生成
            filename = self.generate_filename(title, "content", platform)
            filepath = self.base_output_dir / "content" / filename
            
            # メタデータ付きでコンテンツを保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {title}\n\n")
                f.write(f"**生成日時:** {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
                f.write(f"**プラットフォーム:** {platform}\n")
                f.write(f"**文字数:** {len(content):,}文字\n")
                
                # 品質情報があれば追加
                if 'quality_assessment' in result:
                    quality = result['quality_assessment']
                    if hasattr(quality, 'quality_score'):
                        f.write(f"**品質スコア:** {quality.quality_score.total}/100点\n")
                
                # 価格推奨があれば追加
                if 'price_recommendation' in result:
                    price_rec = result['price_recommendation']
                    f.write(f"**推奨価格:** {price_rec.get('recommended_price', 'N/A')}円\n")
                
                f.write("\n---\n\n")
                f.write(content)
            
            logger.info(f"💾 メインコンテンツを保存: {filename}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ メインコンテンツ保存エラー: {e}")
            raise
    
    def save_detailed_report(self, result: Dict[str, Any]) -> Path:
        """
        詳細レポートを保存
        
        Args:
            result: 生成結果辞書
            
        Returns:
            保存されたファイルのパス
        """
        try:
            title = result.get('title', 'Untitled')
            
            # ファイル名生成
            filename = self.generate_filename(title, "report", extension="json")
            filepath = self.base_output_dir / "reports" / filename
            
            # レポートデータ構築
            report_data = {
                "metadata": {
                    "title": title,
                    "generation_time": datetime.now().isoformat(),
                    "platform": result.get('platform', 'note'),
                    "word_count": len(result.get('content', '')),
                    "file_version": "1.0"
                },
                "content_analysis": {
                    "word_count": len(result.get('content', '')),
                    "character_count": len(result.get('content', '')),
                    "estimated_reading_time": len(result.get('content', '')) // 400  # 400文字/分
                },
                "quality_assessment": self._serialize_quality_assessment(result.get('quality_assessment')),
                "price_recommendation": self._serialize_price_recommendation(result.get('price_recommendation')),
                "marketing_assistance": self._serialize_marketing_assistance(result.get('marketing_assistance')),
                "platform_optimization": self._serialize_platform_optimization(result.get('platform_optimization')),
                "generation_settings": {
                    "provider": result.get('provider', 'unknown'),
                    "platform": result.get('platform', 'note'),
                    "optimization_enabled": True
                }
            }
            
            # JSON形式で保存
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"📊 詳細レポートを保存: {filename}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ 詳細レポート保存エラー: {e}")
            raise
    
    def save_marketing_materials(self, result: Dict[str, Any]) -> Path:
        """
        マーケティング素材を保存
        
        Args:
            result: 生成結果辞書
            
        Returns:
            保存されたファイルのパス
        """
        try:
            title = result.get('title', 'Untitled')
            
            # ファイル名生成
            filename = self.generate_filename(title, "marketing")
            filepath = self.base_output_dir / "marketing" / filename
            
            marketing = result.get('marketing_assistance')
            if not marketing:
                logger.warning("⚠️ マーケティング素材が見つかりません")
                return None
            
            # マーケティング素材をMarkdown形式で保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {title} - マーケティング素材\n\n")
                f.write(f"生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n\n")
                
                # マーケティングコピー
                f.write("## 📝 マーケティングコピー\n\n")
                copy = marketing.marketing_copy
                f.write(f"### メインキャッチコピー\n{copy.headline}\n\n")
                f.write(f"### サブキャッチコピー\n{copy.subheadline}\n\n")
                f.write(f"### 価値提案\n{copy.value_proposition}\n\n")
                
                f.write("### ベネフィット\n")
                for benefit in copy.benefits:
                    f.write(f"- {benefit}\n")
                f.write("\n")
                
                f.write("### 社会的証明\n")
                for proof in copy.social_proof:
                    f.write(f"- {proof}\n")
                f.write("\n")
                
                f.write(f"### 行動喚起\n{copy.call_to_action}\n\n")
                f.write(f"### 保証\n{copy.guarantee}\n\n")
                
                # SNS投稿コンテンツ
                f.write("## 📱 SNS投稿コンテンツ\n\n")
                for smc in marketing.social_media_content:
                    f.write(f"### {smc.platform.upper()}\n")
                    f.write(f"**投稿推奨時間:** {smc.posting_time}\n\n")
                    f.write(f"**投稿文:**\n```\n{smc.post_text}\n```\n\n")
                    f.write(f"**ハッシュタグ:** {' '.join(smc.hashtags[:10])}\n\n")
                    f.write(f"**画像提案:** {', '.join(smc.image_suggestions)}\n\n")
                
                # マーケティング戦略
                f.write("## 📈 マーケティング戦略\n\n")
                strategy = marketing.marketing_strategy
                f.write(f"**ポジショニング:** {strategy.positioning}\n\n")
                f.write(f"**価格戦略:** {strategy.pricing_strategy}\n\n")
                
                f.write("**配信チャネル:**\n")
                for channel in strategy.distribution_channels:
                    f.write(f"- {channel}\n")
                f.write("\n")
                
                f.write("**プロモーション戦術:**\n")
                for tactic in strategy.promotion_tactics:
                    f.write(f"- {tactic}\n")
                f.write("\n")
                
                # 競合分析
                f.write("## 🔍 競合分析\n\n")
                comp = marketing.competitive_analysis
                price_comp = comp['price_comparison']
                f.write(f"**価格比較:** あなたの価格 {price_comp['your_price']}円 vs 市場平均 {price_comp['market_average']}円\n\n")
                f.write(f"**価格ポジション:** {price_comp['price_position']}\n\n")
                
                f.write("**差別化機会:**\n")
                for opp in comp['differentiation_opportunities']:
                    f.write(f"- {opp}\n")
                f.write("\n")
                
                # 推奨事項
                f.write("## 💡 推奨事項\n\n")
                for rec in marketing.recommendations:
                    f.write(f"- {rec}\n")
            
            logger.info(f"📈 マーケティング素材を保存: {filename}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ マーケティング素材保存エラー: {e}")
            raise
    
    def save_platform_optimized_content(self, result: Dict[str, Any]) -> Optional[Path]:
        """
        プラットフォーム最適化コンテンツを保存
        
        Args:
            result: 生成結果辞書
            
        Returns:
            保存されたファイルのパス（最適化版がない場合はNone）
        """
        try:
            platform_opt = result.get('platform_optimization')
            if not platform_opt:
                logger.info("ℹ️ プラットフォーム最適化版が見つかりません")
                return None
            
            title = result.get('title', 'Untitled')
            platform = result.get('platform', 'note')
            
            # ファイル名生成
            filename = self.generate_filename(title, f"{platform}_optimized")
            filepath = self.base_output_dir / "platform_optimized" / filename
            
            # 最適化コンテンツを保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {title} ({platform}最適化版)\n\n")
                f.write(f"生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
                f.write(f"プラットフォーム: {platform}\n")
                f.write(f"最適化スコア: {getattr(platform_opt, 'optimization_score', 'N/A')}/100点\n\n")
                f.write("---\n\n")
                
                # 最適化コンテンツを安全に取得
                optimized_content = getattr(platform_opt, 'optimized_content', None)
                if optimized_content:
                    if hasattr(optimized_content, 'content'):
                        f.write(getattr(optimized_content, 'content', '最適化コンテンツが見つかりません'))
                    elif isinstance(optimized_content, str):
                        f.write(optimized_content)
                    else:
                        f.write(str(optimized_content))
                else:
                    f.write('最適化コンテンツが見つかりません')
            
            logger.info(f"🔧 {platform}最適化版を保存: {filename}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ プラットフォーム最適化版保存エラー: {e}")
            return None
    
    def save_complete_package(self, result: Dict[str, Any]) -> Dict[str, Path]:
        """
        完全パッケージを保存（全ファイル）
        
        Args:
            result: 生成結果辞書
            
        Returns:
            保存されたファイルパスの辞書
        """
        try:
            logger.info("📦 有料コンテンツ完全パッケージの保存を開始...")
            
            saved_files = {}
            
            # メインコンテンツ
            saved_files['main_content'] = self.save_main_content(result)
            
            # 詳細レポート
            saved_files['detailed_report'] = self.save_detailed_report(result)
            
            # マーケティング素材
            marketing_path = self.save_marketing_materials(result)
            if marketing_path:
                saved_files['marketing_materials'] = marketing_path
            
            # プラットフォーム最適化版
            platform_path = self.save_platform_optimized_content(result)
            if platform_path:
                saved_files['platform_optimized'] = platform_path
            
            # サマリーファイルを作成
            summary_path = self.create_package_summary(result, saved_files)
            saved_files['package_summary'] = summary_path
            
            logger.info(f"✅ 完全パッケージ保存完了: {len(saved_files)}ファイル")
            return saved_files
            
        except Exception as e:
            logger.error(f"❌ 完全パッケージ保存エラー: {e}")
            raise
    
    def create_package_summary(self, result: Dict[str, Any], saved_files: Dict[str, Path]) -> Path:
        """
        パッケージサマリーファイルを作成
        
        Args:
            result: 生成結果辞書
            saved_files: 保存されたファイルパスの辞書
            
        Returns:
            サマリーファイルのパス
        """
        try:
            title = result.get('title', 'Untitled')
            
            # ファイル名生成
            filename = self.generate_filename(title, "package_summary")
            filepath = self.base_output_dir / filename
            
            # サマリー作成
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {title} - 有料コンテンツパッケージ\n\n")
                f.write(f"**生成日時:** {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
                f.write(f"**プラットフォーム:** {result.get('platform', 'note')}\n")
                f.write(f"**文字数:** {len(result.get('content', '')):,}文字\n\n")
                
                # 品質情報
                if 'quality_assessment' in result:
                    quality = result['quality_assessment']
                    if hasattr(quality, 'quality_score'):
                        f.write(f"**品質スコア:** {quality.quality_score.total}/100点 (グレード: {quality.quality_score.grade})\n")
                
                # 価格推奨
                if 'price_recommendation' in result:
                    price_rec = result['price_recommendation']
                    f.write(f"**推奨価格:** {price_rec.get('recommended_price', 'N/A')}円\n")
                
                f.write("\n## 📁 パッケージ内容\n\n")
                
                # ファイル一覧
                for file_type, file_path in saved_files.items():
                    if file_path and file_path.exists():
                        relative_path = file_path.relative_to(self.base_output_dir)
                        f.write(f"- **{self._get_file_type_name(file_type)}:** `{relative_path}`\n")
                
                f.write("\n## 🚀 使用方法\n\n")
                f.write("1. **メインコンテンツ** をプラットフォームにアップロード\n")
                f.write("2. **詳細レポート** で品質・価格情報を確認\n")
                f.write("3. **マーケティング素材** でプロモーション実施\n")
                f.write("4. **最適化版** で各プラットフォームに最適化\n\n")
                
                f.write("## 💡 販売のヒント\n\n")
                f.write("- 品質スコアが80点以上の場合、高価格設定を検討\n")
                f.write("- マーケティング素材のSNS投稿を活用\n")
                f.write("- 競合分析を参考に差別化ポイントを強調\n")
                f.write("- 定期的な価格見直しで最適化\n")
            
            logger.info(f"📋 パッケージサマリーを作成: {filename}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ パッケージサマリー作成エラー: {e}")
            raise
    
    def _get_file_type_name(self, file_type: str) -> str:
        """ファイルタイプの表示名を取得"""
        type_names = {
            'main_content': 'メインコンテンツ',
            'detailed_report': '詳細レポート',
            'marketing_materials': 'マーケティング素材',
            'platform_optimized': 'プラットフォーム最適化版',
            'package_summary': 'パッケージサマリー'
        }
        return type_names.get(file_type, file_type)
    
    def _serialize_quality_assessment(self, quality_assessment) -> Dict[str, Any]:
        """品質評価をシリアライズ"""
        if not quality_assessment:
            return {}
        
        try:
            if hasattr(quality_assessment, 'quality_score'):
                score = quality_assessment.quality_score
                return {
                    "total_score": getattr(score, 'total', 0),
                    "grade": getattr(score, 'grade', 'N/A'),
                    "accuracy": getattr(score, 'accuracy', 0),
                    "practicality": getattr(score, 'practicality', 0),
                    "originality": getattr(score, 'originality', 0),
                    "structure": getattr(score, 'structure', 0),
                    "value": getattr(score, 'value', 0)
                }
            return {}
        except Exception as e:
            logger.warning(f"品質評価シリアライズエラー: {e}")
            return {}
    
    def _serialize_price_recommendation(self, price_recommendation) -> Dict[str, Any]:
        """価格推奨をシリアライズ"""
        if not price_recommendation:
            return {}
        
        try:
            if isinstance(price_recommendation, dict):
                return price_recommendation
            
            # オブジェクトの場合
            return {
                "recommended_price": getattr(price_recommendation, 'recommended_price', 0),
                "price_range": getattr(price_recommendation, 'price_range', [0, 0]),
                "confidence": getattr(price_recommendation, 'confidence', 0),
                "reasoning": getattr(price_recommendation, 'reasoning', '')
            }
        except Exception as e:
            logger.warning(f"価格推奨シリアライズエラー: {e}")
            return {}
    
    def _serialize_marketing_assistance(self, marketing_assistance) -> Dict[str, Any]:
        """マーケティング支援をシリアライズ"""
        if not marketing_assistance:
            return {}
        
        try:
            # オブジェクトを辞書形式に変換
            result = {}
            
            # ターゲット読者層
            target_audience = getattr(marketing_assistance, 'target_audience', None)
            if target_audience:
                result["target_audience"] = self._serialize_object_to_dict(target_audience)
            
            # マーケティングコピー
            marketing_copy = getattr(marketing_assistance, 'marketing_copy', None)
            if marketing_copy:
                result["marketing_copy"] = self._serialize_object_to_dict(marketing_copy)
            
            # SNS投稿コンテンツ
            social_media_content = getattr(marketing_assistance, 'social_media_content', [])
            if social_media_content:
                result["social_media_content"] = [
                    self._serialize_object_to_dict(smc) for smc in social_media_content
                ]
            
            # マーケティング戦略
            marketing_strategy = getattr(marketing_assistance, 'marketing_strategy', None)
            if marketing_strategy:
                result["marketing_strategy"] = self._serialize_object_to_dict(marketing_strategy)
            
            # 競合分析
            competitive_analysis = getattr(marketing_assistance, 'competitive_analysis', {})
            if competitive_analysis:
                result["competitive_analysis"] = competitive_analysis
            
            # 推奨事項
            recommendations = getattr(marketing_assistance, 'recommendations', [])
            if recommendations:
                result["recommendations"] = recommendations
            
            return result
            
        except Exception as e:
            logger.warning(f"マーケティング支援シリアライズエラー: {e}")
            return {}
    
    def _serialize_object_to_dict(self, obj) -> Dict[str, Any]:
        """オブジェクトを辞書に変換"""
        if obj is None:
            return {}
        
        if isinstance(obj, dict):
            return obj
        
        try:
            # オブジェクトの属性を辞書に変換
            result = {}
            for attr_name in dir(obj):
                if not attr_name.startswith('_'):  # プライベート属性は除外
                    try:
                        attr_value = getattr(obj, attr_name)
                        if not callable(attr_value):  # メソッドは除外
                            if isinstance(attr_value, (str, int, float, bool, list)):
                                result[attr_name] = attr_value
                            elif isinstance(attr_value, dict):
                                result[attr_name] = attr_value
                            else:
                                # 複雑なオブジェクトは文字列に変換
                                result[attr_name] = str(attr_value)
                    except Exception:
                        continue  # 取得できない属性はスキップ
            return result
        except Exception as e:
            logger.warning(f"オブジェクトシリアライズエラー: {e}")
            return {"error": str(e)}
    
    def _serialize_platform_optimization(self, platform_optimization) -> Dict[str, Any]:
        """プラットフォーム最適化をシリアライズ"""
        if not platform_optimization:
            return {}
        
        try:
            result = {
                "platform": getattr(platform_optimization, 'platform', ''),
                "optimization_score": getattr(platform_optimization, 'optimization_score', 0),
                "optimizations_applied": getattr(platform_optimization, 'optimizations_applied', [])
            }
            
            # 最適化コンテンツの長さを安全に取得
            optimized_content = getattr(platform_optimization, 'optimized_content', None)
            if optimized_content:
                if hasattr(optimized_content, 'content'):
                    result["content_length"] = len(getattr(optimized_content, 'content', ''))
                elif isinstance(optimized_content, str):
                    result["content_length"] = len(optimized_content)
                else:
                    result["content_length"] = 0
            else:
                result["content_length"] = 0
            
            return result
            
        except Exception as e:
            logger.warning(f"プラットフォーム最適化シリアライズエラー: {e}")
            return {}
    
    def archive_old_files(self, days_old: int = 30) -> int:
        """
        古いファイルをアーカイブ
        
        Args:
            days_old: アーカイブ対象の日数
            
        Returns:
            アーカイブしたファイル数
        """
        try:
            from datetime import timedelta
            
            cutoff_date = datetime.now() - timedelta(days=days_old)
            archived_count = 0
            
            # 各サブディレクトリをチェック
            for subdir in ["content", "reports", "marketing", "platform_optimized"]:
                subdir_path = self.base_output_dir / subdir
                if not subdir_path.exists():
                    continue
                
                for file_path in subdir_path.iterdir():
                    if file_path.is_file():
                        # ファイルの作成日時をチェック
                        file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
                        
                        if file_time < cutoff_date:
                            # アーカイブディレクトリに移動
                            archive_subdir = self.base_output_dir / "archives" / subdir
                            archive_subdir.mkdir(parents=True, exist_ok=True)
                            
                            archive_path = archive_subdir / file_path.name
                            shutil.move(str(file_path), str(archive_path))
                            archived_count += 1
            
            logger.info(f"📦 {archived_count}ファイルをアーカイブしました")
            return archived_count
            
        except Exception as e:
            logger.error(f"❌ アーカイブエラー: {e}")
            return 0
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """
        ストレージ統計を取得
        
        Returns:
            ストレージ統計辞書
        """
        try:
            stats = {
                "total_files": 0,
                "total_size_mb": 0,
                "by_type": {}
            }
            
            # 各サブディレクトリの統計
            for subdir in ["content", "reports", "marketing", "platform_optimized", "archives"]:
                subdir_path = self.base_output_dir / subdir
                if not subdir_path.exists():
                    continue
                
                file_count = 0
                total_size = 0
                
                for file_path in subdir_path.rglob("*"):
                    if file_path.is_file():
                        file_count += 1
                        total_size += file_path.stat().st_size
                
                stats["by_type"][subdir] = {
                    "files": file_count,
                    "size_mb": total_size / (1024 * 1024)
                }
                
                stats["total_files"] += file_count
                stats["total_size_mb"] += total_size / (1024 * 1024)
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ ストレージ統計取得エラー: {e}")
            return {"error": str(e)}


def main():
    """テスト用メイン関数"""
    print("🧪 PremiumFileManagerのテストを開始...")
    
    # テスト用のダミーデータ
    test_result = {
        'title': 'AIを活用したブログ記事作成の効率化術',
        'content': 'これはテスト用の有料コンテンツです。' * 100,
        'platform': 'note',
        'provider': 'gemini'
    }
    
    try:
        # ファイルマネージャー初期化
        file_manager = PremiumFileManager()
        
        # 完全パッケージ保存のテスト
        saved_files = file_manager.save_complete_package(test_result)
        
        print("✅ ファイル保存テスト成功")
        print(f"📁 保存されたファイル: {len(saved_files)}件")
        
        for file_type, file_path in saved_files.items():
            print(f"  - {file_type}: {file_path}")
        
        # ストレージ統計のテスト
        stats = file_manager.get_storage_stats()
        print(f"\n📊 ストレージ統計:")
        print(f"  総ファイル数: {stats['total_files']}")
        print(f"  総サイズ: {stats['total_size_mb']:.2f} MB")
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")


if __name__ == "__main__":
    main()