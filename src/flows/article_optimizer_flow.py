#!/usr/bin/env python3
"""
記事最適化投稿フロー

既存の記事ファイル（Markdown形式）をWordPressに最適化して投稿するフロー。
ユーザーが既に作成した記事を読み込み、文末アフィリエイトのみを追加してWordPressに投稿する機能を提供。
"""

import os
import logging
import traceback
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

# ロガー設定
logger = logging.getLogger(__name__)

# エラーログ用のファイルハンドラーを追加
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)
error_log_file = log_dir / f"article_optimizer_errors_{datetime.now().strftime('%Y%m%d')}.log"

file_handler = logging.FileHandler(error_log_file, encoding='utf-8')
file_handler.setLevel(logging.ERROR)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logger.addHandler(file_handler)


class ArticleOptimizerFlow:
    """記事最適化投稿フロー - 既存記事をWordPressに最適化投稿"""
    
    def __init__(self, blog_type: str = "ai"):
        """
        Args:
            blog_type: ブログタイプ (ai/gaming/lifestyle/note/premium)
        """
        self.blog_type = blog_type.lower()
        logger.info(f"記事最適化投稿フロー初期化完了 (ブログタイプ: {self.blog_type})")
    
    def optimize_and_publish(
        self,
        file_path: str,
        enable_end_affiliate: bool = True,
        post_status: str = "draft"
    ) -> Dict[str, Any]:
        """
        記事を最適化してWordPressに投稿
        
        Args:
            file_path: 記事ファイルのパス
            enable_end_affiliate: 文末アフィリエイトを追加するか
            post_status: 投稿ステータス (draft/publish)
        
        Returns:
            投稿結果の辞書
        """
        start_time = datetime.now()
        
        try:
            logger.info("=" * 80)
            logger.info("📄 記事最適化投稿フロー開始...")
            logger.info(f"   開始時刻: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"   ファイル: {file_path}")
            logger.info(f"   ブログタイプ: {self.blog_type}")
            logger.info(f"   文末アフィリエイト: {'有効' if enable_end_affiliate else '無効'}")
            logger.info(f"   投稿ステータス: {post_status}")
            logger.info("=" * 80)
            
            # 入力パラメータの検証
            if not file_path:
                error_msg = "ファイルパスが指定されていません"
                logger.error(f"パラメータエラー: {error_msg}")
                return {'success': False, 'error': error_msg}
            
            if post_status not in ['draft', 'publish']:
                logger.warning(f"無効な投稿ステータス: {post_status}。'draft'を使用します")
                post_status = 'draft'
            
            # 1. ファイル読み込み
            logger.info("📖 ステップ1: ファイル読み込み中...")
            try:
                title, content = self._read_article_file(file_path)
                logger.info(f"✅ ファイル読み込み完了")
                logger.info(f"   タイトル: {title}")
                logger.info(f"   文字数: {len(content):,}文字")
            except FileNotFoundError as e:
                error_msg = f"ファイルが見つかりません: {str(e)}"
                logger.error(f"❌ ファイル読み込み失敗: {error_msg}")
                return {'success': False, 'error': error_msg, 'step': 'file_reading'}
            except PermissionError as e:
                error_msg = f"ファイルアクセス権限がありません: {str(e)}"
                logger.error(f"❌ ファイル読み込み失敗: {error_msg}")
                return {'success': False, 'error': error_msg, 'step': 'file_reading'}
            except ValueError as e:
                error_msg = f"ファイル読み込みエラー: {str(e)}"
                logger.error(f"❌ ファイル読み込み失敗: {error_msg}")
                return {'success': False, 'error': error_msg, 'step': 'file_reading'}
            except Exception as e:
                error_msg = f"予期しないファイル読み込みエラー: {str(e)}"
                logger.error(f"❌ ファイル読み込み失敗: {error_msg}", exc_info=True)
                return {'success': False, 'error': error_msg, 'step': 'file_reading'}
            
            # 2. 文末アフィリエイト追加
            if enable_end_affiliate and self.blog_type not in ['note', 'premium']:
                logger.info("🔗 ステップ2: 文末アフィリエイト追加中...")
                try:
                    original_length = len(content)
                    content = self._add_end_affiliate(title, content)
                    added_length = len(content) - original_length
                    
                    if added_length > 0:
                        logger.info(f"✅ 文末アフィリエイト追加完了 (+{added_length:,}文字)")
                    else:
                        logger.info("ℹ️ アフィリエイトは追加されませんでした")
                except Exception as e:
                    # アフィリエイト追加エラーは致命的ではないため、警告のみ
                    logger.warning(f"⚠️ アフィリエイト追加でエラーが発生しましたが、処理を続行します: {e}")
            else:
                if self.blog_type in ['note', 'premium']:
                    logger.info(f"ℹ️ ステップ2: {self.blog_type}ブログタイプのため、アフィリエイトをスキップ")
                else:
                    logger.info("ℹ️ ステップ2: 文末アフィリエイトが無効化されています")
            
            # 3. メタデータ生成
            logger.info("📝 ステップ3: メタデータ生成中...")
            try:
                metadata = self._generate_metadata(title, content)
                logger.info(f"✅ メタデータ生成完了")
                logger.info(f"   カテゴリー: {', '.join(metadata.get('categories', []))}")
                logger.info(f"   タグ数: {len(metadata.get('tags', []))}")
            except Exception as e:
                # メタデータ生成エラーは致命的ではないため、デフォルト値を使用
                logger.warning(f"⚠️ メタデータ生成でエラーが発生しました。デフォルト値を使用します: {e}")
                metadata = {
                    'title': title,
                    'slug': self._generate_simple_slug(title),
                    'excerpt': content[:150],
                    'categories': [self._get_default_category()],
                    'tags': [],
                    'meta_description': content[:160]
                }
            
            # 4. WordPress投稿またはファイル保存
            if self.blog_type in ['note', 'premium']:
                # note/premiumの場合はファイル保存のみ
                logger.info(f"💾 ステップ4: {self.blog_type}ブログタイプのため、ファイル保存のみ実行")
                try:
                    saved_path = self._save_to_file(title, content, metadata)
                    
                    if saved_path:
                        end_time = datetime.now()
                        duration = (end_time - start_time).total_seconds()
                        
                        logger.info("=" * 80)
                        logger.info(f"✅ 記事最適化投稿フロー完了！")
                        logger.info(f"   処理時間: {duration:.2f}秒")
                        logger.info(f"   保存先: {saved_path}")
                        logger.info("=" * 80)
                        
                        return {
                            'success': True,
                            'title': title,
                            'saved_path': saved_path,
                            'blog_type': self.blog_type,
                            'message': f'記事を保存しました: {saved_path}',
                            'duration': duration
                        }
                    else:
                        error_msg = "ファイル保存に失敗しました"
                        logger.error(f"❌ ファイル保存失敗: {error_msg}")
                        return {'success': False, 'error': error_msg, 'step': 'file_saving'}
                        
                except Exception as e:
                    error_msg = f"ファイル保存エラー: {str(e)}"
                    logger.error(f"❌ ファイル保存失敗: {error_msg}", exc_info=True)
                    return {'success': False, 'error': error_msg, 'step': 'file_saving'}
            else:
                # WordPress投稿
                logger.info("🚀 ステップ4: WordPress投稿中...")
                result = self._publish_to_wordpress(title, content, metadata, post_status)
                
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds()
                
                if result and result.get('success'):
                    logger.info("=" * 80)
                    logger.info(f"✅ 記事最適化投稿フロー完了！")
                    logger.info(f"   処理時間: {duration:.2f}秒")
                    logger.info(f"   投稿ID: {result.get('post_id')}")
                    logger.info(f"   URL: {result.get('post_url')}")
                    logger.info("=" * 80)
                    
                    result['duration'] = duration
                    return result
                else:
                    error_msg = result.get('error', '不明なエラー') if result else '投稿に失敗しました'
                    logger.error("=" * 80)
                    logger.error(f"❌ WordPress投稿失敗: {error_msg}")
                    logger.error(f"   処理時間: {duration:.2f}秒")
                    logger.error("=" * 80)
                    return {
                        'success': False,
                        'error': error_msg,
                        'step': 'wordpress_publishing',
                        'duration': duration
                    }
            
        except KeyboardInterrupt:
            error_msg = "ユーザーによって処理が中断されました"
            logger.warning(f"⚠️ {error_msg}")
            return {'success': False, 'error': error_msg, 'step': 'interrupted'}
            
        except Exception as e:
            # 予期しない最上位エラー
            error_msg = f"予期しないエラーが発生しました: {str(e)}"
            logger.error("=" * 80)
            logger.error(f"❌ 記事最適化投稿エラー: {error_msg}", exc_info=True)
            logger.error(f"トレースバック: {traceback.format_exc()}")
            logger.error("=" * 80)
            
            return {
                'success': False,
                'error': error_msg,
                'step': 'unknown',
                'traceback': traceback.format_exc()
            }
    
    def _read_article_file(self, file_path: str) -> Tuple[str, str]:
        """
        記事ファイルを読み込んでタイトルと本文を抽出
        
        Args:
            file_path: ファイルパス
        
        Returns:
            (タイトル, 本文) のタプル
        
        Raises:
            FileNotFoundError: ファイルが見つからない場合
            PermissionError: ファイルアクセス権限がない場合
            ValueError: ファイルを読み込めない場合
        """
        try:
            # ファイルパスの検証
            if not file_path or not isinstance(file_path, str):
                error_msg = "無効なファイルパスです"
                logger.error(f"ファイル読み込みエラー: {error_msg}")
                raise ValueError(error_msg)
            
            # ファイルの存在確認
            if not os.path.exists(file_path):
                error_msg = f"ファイルが見つかりません: {file_path}"
                logger.error(f"ファイル読み込みエラー: {error_msg}")
                raise FileNotFoundError(error_msg)
            
            # ファイルサイズチェック（10MB以上は警告）
            file_size = os.path.getsize(file_path)
            if file_size > 10 * 1024 * 1024:  # 10MB
                logger.warning(f"大きなファイルです: {file_size / 1024 / 1024:.2f}MB")
            
            # エンコーディングのフォールバック処理
            encodings = ['utf-8', 'shift-jis', 'euc-jp', 'cp932']
            content = None
            used_encoding = None
            encoding_errors = []
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        content = f.read()
                    used_encoding = encoding
                    logger.info(f"ファイル読み込み成功 (エンコーディング: {encoding})")
                    break
                except UnicodeDecodeError as e:
                    encoding_errors.append(f"{encoding}: {str(e)}")
                    logger.debug(f"エンコーディング {encoding} で読み込み失敗")
                    continue
                except PermissionError as e:
                    error_msg = f"ファイルアクセス権限がありません: {file_path}"
                    logger.error(f"ファイル読み込みエラー: {error_msg}", exc_info=True)
                    raise PermissionError(error_msg) from e
            
            if content is None:
                error_msg = f"ファイルを読み込めませんでした。サポートされているエンコーディング: {', '.join(encodings)}"
                logger.error(f"ファイル読み込みエラー: {error_msg}")
                logger.error(f"エンコーディングエラー詳細: {'; '.join(encoding_errors)}")
                raise ValueError(error_msg)
            
            # 空ファイルチェック
            if not content.strip():
                error_msg = "ファイルが空です"
                logger.error(f"ファイル読み込みエラー: {error_msg}")
                raise ValueError(error_msg)
            
            # タイトルを抽出（最初の # 見出し）
            title = self._extract_title(content)
            
            logger.info(f"ファイル読み込み完了: タイトル='{title}', 文字数={len(content)}")
            
            return title, content
            
        except (FileNotFoundError, PermissionError, ValueError) as e:
            # 既知のエラーは再スロー
            raise
        except Exception as e:
            # 予期しないエラーをログに記録
            error_msg = f"予期しないファイル読み込みエラー: {str(e)}"
            logger.error(error_msg, exc_info=True)
            logger.error(f"トレースバック: {traceback.format_exc()}")
            raise RuntimeError(error_msg) from e
    
    def _extract_title(self, content: str) -> str:
        """
        記事からタイトルを抽出
        
        Args:
            content: 記事コンテンツ
        
        Returns:
            タイトル
        """
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            # 最初の # 見出しをタイトルとして使用
            if line.startswith('# ') and len(line) > 2:
                title = line[2:].strip()
                # メタデータヘッダーなどの一般的な見出しは除外
                if not self._is_generic_heading(title):
                    return title
        
        # タイトルが見つからない場合はファイル名から推測
        return "記事タイトル"
    
    def _is_generic_heading(self, heading: str) -> bool:
        """一般的な見出し（メインタイトルではない）かどうかを判定"""
        generic_headings = [
            'はじめに', '概要', 'まとめ', '結論', '終わりに', '最後に',
            '導入', 'イントロ', '序論', '前置き', '背景', '目次',
            '生成日時', 'プロバイダー', '生成方法'
        ]
        heading_clean = heading.strip().lower()
        
        for generic in generic_headings:
            if heading_clean.startswith(generic.lower()):
                return True
        
        return False
    
    def _add_end_affiliate(self, title: str, content: str) -> str:
        """
        記事に文末アフィリエイトを追加
        
        Args:
            title: 記事タイトル
            content: 記事本文
        
        Returns:
            アフィリエイトが追加された記事本文
        """
        try:
            logger.info("文末アフィリエイト生成を開始...")
            
            from src.utils.affiliate_helper import generate_ai_affiliate_recommendations
            
            # 入力検証
            if not title or not isinstance(title, str):
                logger.warning("無効なタイトル。アフィリエイト追加をスキップします")
                return content
            
            if not content or not isinstance(content, str):
                logger.warning("無効な本文。アフィリエイト追加をスキップします")
                return content
            
            # AIでアフィリエイト商品を推薦
            try:
                recommendation = generate_ai_affiliate_recommendations(
                    article_title=title,
                    article_body=content,
                    blog_type=self.blog_type
                )
            except ImportError as e:
                error_msg = f"アフィリエイトヘルパーのインポートエラー: {e}"
                logger.error(error_msg, exc_info=True)
                logger.info("フォールバック: 元の記事をそのまま使用します")
                return content
            except Exception as e:
                error_msg = f"アフィリエイト推薦API呼び出しエラー: {e}"
                logger.error(error_msg, exc_info=True)
                logger.error(f"トレースバック: {traceback.format_exc()}")
                logger.info("フォールバック: 元の記事をそのまま使用します")
                return content
            
            # 推薦結果の検証
            if recommendation and hasattr(recommendation, 'section_markdown') and recommendation.section_markdown:
                # 「まとめ」セクションの後にアフィリエイトセクションを挿入
                lines = content.split('\n')
                insert_position = len(lines)  # デフォルトは最後
                
                # 「まとめ」「結論」「終わりに」などの後を探す
                summary_keywords = ['まとめ', '結論', '終わりに', '最後に', 'まとめると', '総括', 'おわりに']
                
                for i in range(len(lines) - 1, -1, -1):
                    line = lines[i].strip()
                    if line.startswith('##') and not line.startswith('###'):
                        # 見出しテキストを取得
                        heading_text = line.replace('#', '').strip()
                        # まとめ系のキーワードが含まれているかチェック
                        if any(keyword in heading_text for keyword in summary_keywords):
                            # このまとめセクションの後に挿入
                            # まとめセクションの内容の後を探す
                            for j in range(i + 1, len(lines)):
                                if j + 1 < len(lines) and lines[j + 1].strip().startswith('##'):
                                    # 次の見出しの前に挿入
                                    insert_position = j + 1
                                    break
                            else:
                                # 次の見出しがない場合は最後に挿入
                                insert_position = len(lines)
                            break
                
                # アフィリエイトセクションを挿入
                lines.insert(insert_position, "")
                lines.insert(insert_position + 1, recommendation.section_markdown)
                content_with_affiliate = '\n'.join(lines)
                
                # 商品数をログに記録
                product_count = len(recommendation.selections) if hasattr(recommendation, 'selections') else 0
                logger.info(f"✅ アフィリエイト商品を{product_count}個追加しました（まとめの後に配置）")
                
                return content_with_affiliate
            else:
                logger.warning("アフィリエイト推薦が生成されませんでした（空の結果）")
                logger.info("フォールバック: 元の記事をそのまま使用します")
                return content
                
        except Exception as e:
            # 予期しないエラーをキャッチ
            error_msg = f"予期しないアフィリエイト追加エラー: {str(e)}"
            logger.error(error_msg, exc_info=True)
            logger.error(f"トレースバック: {traceback.format_exc()}")
            logger.info("フォールバック: 元の記事をそのまま使用します")
            return content
    
    def _generate_metadata(self, title: str, content: str) -> Dict[str, Any]:
        """
        記事のメタデータを生成
        
        Args:
            title: 記事タイトル
            content: 記事本文
        
        Returns:
            メタデータ辞書
        """
        try:
            from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer
            
            # メタデータ最適化
            optimizer = WordPressMetadataOptimizer()
            optimized = optimizer.optimize_metadata(title, content)
            
            # カテゴリーとタグをGemini APIで生成
            categories, tags = self._generate_categories_and_tags(title, content)
            
            metadata = {
                'title': optimized.get('title', title),
                'slug': optimized.get('slug', ''),
                'excerpt': optimized.get('meta_description', '')[:150],
                'categories': categories,
                'tags': tags,
                'meta_description': optimized.get('meta_description', '')
            }
            
            return metadata
            
        except Exception as e:
            logger.warning(f"メタデータ生成エラー: {e}")
            # フォールバック
            return {
                'title': title,
                'slug': self._generate_simple_slug(title),
                'excerpt': content[:150],
                'categories': [self._get_default_category()],
                'tags': [],
                'meta_description': content[:160]
            }
    
    def _generate_categories_and_tags(self, title: str, content: str) -> Tuple[list, list]:
        """
        Gemini APIでカテゴリーとタグを生成
        
        Args:
            title: 記事タイトル
            content: 記事本文
        
        Returns:
            (カテゴリーリスト, タグリスト) のタプル
        """
        try:
            import google.generativeai as genai
            
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                logger.warning("GEMINI_API_KEYが設定されていません")
                return [self._get_default_category()], []
            
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            # コンテンツの最初の1000文字のみ使用
            content_sample = content[:1000]
            
            prompt = f"""
以下の記事に適したWordPressのカテゴリーとタグを生成してください。

タイトル: {title}
本文: {content_sample}

【要件】
1. カテゴリー: 2-3個（記事の主要テーマ）
2. タグ: 10-12個（記事の詳細なキーワード）

【出力形式】
カテゴリー: [カテゴリー1], [カテゴリー2], [カテゴリー3]
タグ: [タグ1], [タグ2], [タグ3], [タグ4], [タグ5], [タグ6], [タグ7], [タグ8], [タグ9], [タグ10]
"""
            
            response = model.generate_content(prompt)
            
            if response and response.text:
                return self._parse_categories_and_tags(response.text)
            else:
                logger.warning("カテゴリー・タグ生成に失敗しました")
                return [self._get_default_category()], []
                
        except Exception as e:
            logger.warning(f"カテゴリー・タグ生成エラー: {e}")
            return [self._get_default_category()], []
    
    def _parse_categories_and_tags(self, response_text: str) -> Tuple[list, list]:
        """
        AI応答からカテゴリーとタグを解析
        
        Args:
            response_text: AI応答テキスト
        
        Returns:
            (カテゴリーリスト, タグリスト) のタプル
        """
        categories = []
        tags = []
        
        lines = response_text.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('カテゴリー:') or line.startswith('Categories:'):
                cat_text = line.split(':', 1)[1].strip()
                categories = [c.strip() for c in cat_text.split(',') if c.strip()]
            elif line.startswith('タグ:') or line.startswith('Tags:'):
                tag_text = line.split(':', 1)[1].strip()
                tags = [t.strip() for t in tag_text.split(',') if t.strip()]
        
        # デフォルト値
        if not categories:
            categories = [self._get_default_category()]
        
        return categories, tags
    
    def _get_default_category(self) -> str:
        """ブログタイプに応じたデフォルトカテゴリーを取得"""
        defaults = {
            'ai': 'AI技術',
            'gaming': 'ゲーミング',
            'lifestyle': 'ライフスタイル',
            'note': '記事',
            'rakuten_room': '楽天ROOM',
            'premium': 'プレミアム'
        }
        return defaults.get(self.blog_type, '未分類')
    
    def _generate_simple_slug(self, title: str) -> str:
        """シンプルなスラッグを生成"""
        import re
        
        # 英数字のみ抽出
        slug = ''.join(c for c in title if ord(c) < 128)
        slug = slug.lower()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[-\s]+', '-', slug)
        slug = slug.strip('-')[:50]
        
        if not slug or len(slug) < 3:
            slug = f"article-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        return slug
    
    def _publish_to_wordpress(
        self,
        title: str,
        content: str,
        metadata: Dict[str, Any],
        status: str
    ) -> Dict[str, Any]:
        """
        記事をWordPressに投稿
        
        Args:
            title: 記事タイトル
            content: 記事本文
            metadata: メタデータ
            status: 投稿ステータス
        
        Returns:
            投稿結果の辞書
        """
        try:
            logger.info("WordPress投稿を開始...")
            
            # 入力検証
            if not title or not isinstance(title, str):
                error_msg = "無効なタイトルです"
                logger.error(f"WordPress投稿エラー: {error_msg}")
                return {'success': False, 'error': error_msg}
            
            if not content or not isinstance(content, str):
                error_msg = "無効な本文です"
                logger.error(f"WordPress投稿エラー: {error_msg}")
                return {'success': False, 'error': error_msg}
            
            if not metadata or not isinstance(metadata, dict):
                logger.warning("メタデータが無効です。デフォルト値を使用します")
                metadata = {}
            
            # モジュールのインポート
            try:
                from src.publishers.wordpress_publisher import WordPressPublisher, WordPressMetadata
            except ImportError as e:
                error_msg = f"WordPressPublisherのインポートエラー: {e}"
                logger.error(error_msg, exc_info=True)
                return {'success': False, 'error': error_msg}
            
            # ブログタイプに応じたWordPress設定を読み込み
            wp_config = self._get_wordpress_config()
            
            if not wp_config:
                error_msg = f'{self.blog_type}ブログタイプのWordPress設定が見つかりません。環境変数を確認してください。'
                logger.error(f"WordPress投稿エラー: {error_msg}")
                return {'success': False, 'error': error_msg}
            
            # WordPress設定の検証
            required_keys = ['url', 'username', 'password']
            missing_keys = [key for key in required_keys if not wp_config.get(key)]
            if missing_keys:
                error_msg = f"WordPress設定が不完全です。不足: {', '.join(missing_keys)}"
                logger.error(f"WordPress投稿エラー: {error_msg}")
                return {'success': False, 'error': error_msg}
            
            # WordPressPublisherを初期化
            try:
                publisher = WordPressPublisher(
                    config_or_url=wp_config['url'],
                    username=wp_config['username'],
                    password=wp_config['password'],
                    blog_type=self.blog_type
                )
                logger.info(f"WordPressPublisher初期化完了: {wp_config['url']}")
            except Exception as e:
                error_msg = f"WordPressPublisher初期化エラー: {e}"
                logger.error(error_msg, exc_info=True)
                return {'success': False, 'error': error_msg}
            
            # WordPressMetadataオブジェクトを作成
            try:
                wp_metadata = WordPressMetadata(
                    title=metadata.get('title', title),
                    slug=metadata.get('slug', ''),
                    excerpt=metadata.get('excerpt', ''),
                    tags=metadata.get('tags', []),
                    categories=metadata.get('categories', []),
                    meta_description=metadata.get('meta_description', '')
                )
                logger.info(f"メタデータ作成完了: カテゴリー={len(wp_metadata.categories)}, タグ={len(wp_metadata.tags)}")
            except Exception as e:
                error_msg = f"メタデータ作成エラー: {e}"
                logger.error(error_msg, exc_info=True)
                return {'success': False, 'error': error_msg}
            
            # WordPress投稿
            try:
                logger.info("WordPress API呼び出し中...")
                result = publisher.publish_with_metadata(
                    content_markdown=content,
                    metadata=wp_metadata,
                    status=status
                )
            except ConnectionError as e:
                error_msg = f"WordPress接続エラー: ネットワーク接続を確認してください ({e})"
                logger.error(error_msg, exc_info=True)
                return {'success': False, 'error': error_msg}
            except TimeoutError as e:
                error_msg = f"WordPressタイムアウトエラー: サーバーが応答しません ({e})"
                logger.error(error_msg, exc_info=True)
                return {'success': False, 'error': error_msg}
            except Exception as e:
                error_msg = f"WordPress API呼び出しエラー: {e}"
                logger.error(error_msg, exc_info=True)
                logger.error(f"トレースバック: {traceback.format_exc()}")
                
                # 認証エラーの特定
                if 'auth' in str(e).lower() or '401' in str(e) or '403' in str(e):
                    error_msg = f"WordPress認証エラー: ユーザー名とアプリケーションパスワードを確認してください ({e})"
                
                return {'success': False, 'error': error_msg}
            
            # 結果の検証
            if result and isinstance(result, dict):
                post_id = result.get('id')
                post_url = result.get('link')
                
                if post_id:
                    logger.info(f"✅ WordPress投稿成功: ID={post_id}, URL={post_url}")
                    return {
                        'success': True,
                        'post_id': post_id,
                        'post_url': post_url,
                        'title': result.get('title', {}).get('rendered', title),
                        'status': result.get('status', status)
                    }
                else:
                    error_msg = 'WordPress投稿に失敗しました（投稿IDが取得できませんでした）'
                    logger.error(f"WordPress投稿エラー: {error_msg}")
                    logger.error(f"API応答: {result}")
                    return {'success': False, 'error': error_msg}
            else:
                error_msg = 'WordPress投稿に失敗しました（無効な応答）'
                logger.error(f"WordPress投稿エラー: {error_msg}")
                logger.error(f"API応答: {result}")
                return {'success': False, 'error': error_msg}
                
        except Exception as e:
            # 予期しないエラーをキャッチ
            error_msg = f"予期しないWordPress投稿エラー: {str(e)}"
            logger.error(error_msg, exc_info=True)
            logger.error(f"トレースバック: {traceback.format_exc()}")
            return {'success': False, 'error': error_msg}
    
    def _get_wordpress_config(self) -> Optional[Dict[str, str]]:
        """
        ブログタイプに応じたWordPress設定を取得
        
        Returns:
            WordPress設定辞書、または None
        """
        # ブログタイプに応じた環境変数のサフィックス
        suffix_map = {
            'ai': 'AI_NEWS',
            'gaming': 'GAMING_DEVICES',
            'lifestyle': 'LIFESTYLE_DEALS',
            'rakuten_room': 'RAKUTEN_ROOM'
        }
        
        suffix = suffix_map.get(self.blog_type)
        if not suffix:
            logger.warning(f"未対応のブログタイプ: {self.blog_type}")
            return None
        
        # 環境変数から設定を読み込み
        url = os.getenv(f'WORDPRESS_URL_{suffix}')
        username = os.getenv(f'WORDPRESS_USERNAME_{suffix}')
        password = os.getenv(f'WORDPRESS_APP_PASSWORD_{suffix}')
        
        if not all([url, username, password]):
            logger.warning(f"WordPress設定が不完全です (ブログタイプ: {self.blog_type})")
            logger.info(f"必要な環境変数: WORDPRESS_URL_{suffix}, WORDPRESS_USERNAME_{suffix}, WORDPRESS_APP_PASSWORD_{suffix}")
            return None
        
        logger.info(f"WordPress設定を読み込みました (ブログタイプ: {self.blog_type}, URL: {url})")
        
        return {
            'url': url,
            'username': username,
            'password': password
        }
    
    def _save_to_file(self, title: str, content: str, metadata: Dict[str, Any]) -> str:
        """
        記事をファイルに保存（note/premium用）
        
        Args:
            title: 記事タイトル
            content: 記事本文
            metadata: メタデータ
        
        Returns:
            保存したファイルのパス（失敗時は空文字列）
        """
        try:
            logger.info("ファイル保存を開始...")
            
            # 入力検証
            if not title or not isinstance(title, str):
                logger.warning("無効なタイトル。デフォルトタイトルを使用します")
                title = "無題の記事"
            
            if not content or not isinstance(content, str):
                error_msg = "無効な本文です"
                logger.error(f"ファイル保存エラー: {error_msg}")
                raise ValueError(error_msg)
            
            # 保存先ディレクトリ
            output_dir = Path(f"output/{self.blog_type}_articles")
            
            try:
                output_dir.mkdir(parents=True, exist_ok=True)
                logger.info(f"保存先ディレクトリ: {output_dir}")
            except PermissionError as e:
                error_msg = f"ディレクトリ作成権限がありません: {output_dir}"
                logger.error(f"ファイル保存エラー: {error_msg}", exc_info=True)
                raise PermissionError(error_msg) from e
            except Exception as e:
                error_msg = f"ディレクトリ作成エラー: {e}"
                logger.error(f"ファイル保存エラー: {error_msg}", exc_info=True)
                raise
            
            # ファイル名生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # 安全なファイル名を生成（日本語文字も許可）
            safe_title = "".join(c for c in title[:30] if c.isalnum() or c in (' ', '-', '_', 'ー', '、', '。')).strip()
            
            # タイトルが空の場合のフォールバック
            if not safe_title:
                safe_title = "article"
            
            filename = f"{timestamp}_{safe_title}.md"
            filepath = output_dir / filename
            
            logger.info(f"ファイル名: {filename}")
            
            # メタデータヘッダー
            try:
                categories_str = ', '.join(metadata.get('categories', [])) if metadata else ''
                tags_str = ', '.join(metadata.get('tags', [])[:5]) if metadata else ''
                
                header = f"""# {title}

生成日時: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}
ブログタイプ: {self.blog_type.upper()}
カテゴリー: {categories_str}
タグ: {tags_str}

---

"""
            except Exception as e:
                logger.warning(f"メタデータヘッダー生成エラー: {e}。シンプルなヘッダーを使用します")
                header = f"# {title}\n\n生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n\n---\n\n"
            
            # ファイルに保存
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(header)
                    f.write(content)
                
                # ファイルサイズを確認
                file_size = filepath.stat().st_size
                logger.info(f"✅ 記事を保存しました: {filepath} ({file_size:,} bytes)")
                
                return str(filepath)
                
            except PermissionError as e:
                error_msg = f"ファイル書き込み権限がありません: {filepath}"
                logger.error(f"ファイル保存エラー: {error_msg}", exc_info=True)
                raise PermissionError(error_msg) from e
            except IOError as e:
                error_msg = f"ファイル書き込みエラー: {e}"
                logger.error(f"ファイル保存エラー: {error_msg}", exc_info=True)
                raise IOError(error_msg) from e
            
        except (ValueError, PermissionError, IOError) as e:
            # 既知のエラーは再スロー
            raise
        except Exception as e:
            # 予期しないエラー
            error_msg = f"予期しないファイル保存エラー: {str(e)}"
            logger.error(error_msg, exc_info=True)
            logger.error(f"トレースバック: {traceback.format_exc()}")
            raise RuntimeError(error_msg) from e


def main():
    """テスト用メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='記事最適化投稿フロー')
    parser.add_argument('file_path', type=str, help='記事ファイルのパス')
    parser.add_argument('--blog-type', choices=['ai', 'gaming', 'lifestyle', 'note', 'rakuten_room', 'premium'], 
                       default='ai', help='ブログタイプ')
    parser.add_argument('--no-affiliate', action='store_true', help='文末アフィリエイトを無効化')
    parser.add_argument('--status', choices=['draft', 'publish'], default='draft', 
                       help='投稿ステータス')
    
    args = parser.parse_args()
    
    # フロー実行
    flow = ArticleOptimizerFlow(blog_type=args.blog_type)
    result = flow.optimize_and_publish(
        file_path=args.file_path,
        enable_end_affiliate=not args.no_affiliate,
        post_status=args.status
    )
    
    if result['success']:
        print("✅ 記事最適化投稿成功！")
        if 'post_url' in result:
            print(f"   投稿URL: {result['post_url']}")
        elif 'saved_path' in result:
            print(f"   保存先: {result['saved_path']}")
    else:
        print(f"❌ 記事最適化投稿失敗: {result.get('error', '不明なエラー')}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    main()
