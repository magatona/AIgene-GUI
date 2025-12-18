import os
import re
import logging
import requests
from typing import Dict, Any, Optional, Tuple, List, Union
from datetime import datetime
from urllib.parse import urljoin, quote
import base64
from dotenv import load_dotenv

# WordPress config and metadata classes (for type hints)
class WordPressConfig:
    def __init__(self, url: Optional[str] = None, username: Optional[str] = None, 
                 password: Optional[str] = None, post_status: Optional[str] = None,
                 blog_type: Optional[str] = None):
        self.url = url
        self.username = username
        self.password = password
        self.post_status = post_status
        self.blog_type = blog_type

class WordPressMetadata:
    def __init__(self, title: Optional[str] = None, slug: Optional[str] = None,
                 excerpt: Optional[str] = None, tags: Optional[List[str]] = None,
                 categories: Optional[List[str]] = None, meta_description: Optional[str] = None):
        self.title = title
        self.slug = slug
        self.excerpt = excerpt
        self.tags = tags or []
        self.categories = categories or []
        self.meta_description = meta_description

# Markdown to HTML conversion
try:
    import markdown
    from markdown.extensions import codehilite, tables, toc
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False
    markdown = None  # type: ignore
    logging.warning("markdownライブラリが見つかりません。pip install markdownでインストールしてください。")

load_dotenv()

logger = logging.getLogger(__name__)

class WordPressPublisher:
    """WordPress自動投稿クラス"""
    
    def __init__(self, config_or_url: Union['WordPressConfig', str, None] = None,
                 username: Optional[str] = None,
                 password: Optional[str] = None,
                 blog_type: Optional[str] = None):
        """Initialize WordPress connection settings."""
        resolved_url = None
        resolved_username = None
        resolved_password = None
        resolved_blog_type = blog_type
        self.post_status = None

        if config_or_url is not None and hasattr(config_or_url, 'url'):
            resolved_url = getattr(config_or_url, 'url', None) or os.getenv('WORDPRESS_URL') or os.getenv('WP_URL')
            resolved_username = getattr(config_or_url, 'username', None) or os.getenv('WORDPRESS_USERNAME') or os.getenv('WP_USERNAME')
            resolved_password = getattr(config_or_url, 'password', None) or os.getenv('WORDPRESS_APP_PASSWORD') or os.getenv('WP_PASSWORD')
            self.post_status = getattr(config_or_url, 'post_status', None)
            resolved_blog_type = resolved_blog_type or getattr(config_or_url, 'blog_type', None)
        else:
            resolved_url = (config_or_url if isinstance(config_or_url, str) else None) or os.getenv('WORDPRESS_URL') or os.getenv('WP_URL')
            resolved_username = username or os.getenv('WORDPRESS_USERNAME') or os.getenv('WP_USERNAME')
            resolved_password = password or os.getenv('WORDPRESS_APP_PASSWORD') or os.getenv('WP_PASSWORD')
            if resolved_blog_type is None:
                resolved_blog_type = os.getenv('WORDPRESS_BLOG_TYPE')

        self.wp_url = resolved_url
        self.wp_username = resolved_username
        self.wp_password = resolved_password
        self.blog_type = (resolved_blog_type or 'ai').strip().lower()

        if not all([self.wp_url, self.wp_username, self.wp_password]):
            raise ValueError('WordPress設定が不足しています。設定オブジェクトを確認してください。')

        # Ensure wp_url is not None before using rstrip
        if self.wp_url is not None:
            self.api_url = urljoin(self.wp_url.rstrip('/'), '/wp-json/wp/v2/')
        else:
            self.api_url = '/wp-json/wp/v2/'

        credentials = f"{self.wp_username}:{self.wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        self.headers = {
            'Authorization': f'Basic {token}',
            'Content-Type': 'application/json'
        }

        self.upload_headers = {
            'Authorization': f'Basic {token}'
        }

        self._gaming_keywords: List[str] = []
        self._gaming_category_fallbacks: List[str] = []
        if self.blog_type == 'gaming':
            self._init_gaming_context()

        # Get user ID for author field
        self.user_id = self._get_current_user_id()

        logger.info(f"WordPressPublisher initialized for {self.wp_url} (blog_type={self.blog_type}, user_id={self.user_id})")

    def _get_current_user_id(self) -> Optional[int]:
        """Get the current user ID from WordPress API."""
        try:
            response = requests.get(
                urljoin(self.api_url, 'users/me'),
                headers=self.headers,
                timeout=10
            )
            if response.status_code == 200:
                user_data = response.json()
                user_id = user_data.get('id')
                logger.info(f"Retrieved user ID: {user_id}")
                return user_id
            else:
                logger.warning(f"Failed to get user ID: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.warning(f"Error getting user ID: {e}")
            return None

    def _init_gaming_context(self) -> None:
        """Load gaming-specific fallback metadata helpers."""
        try:
            from src.generators.gaming_search_query import get_gaming_keywords, get_gaming_categories
            self._gaming_keywords = list(dict.fromkeys(get_gaming_keywords()))
            self._gaming_category_fallbacks = [
                info.get('ja') for info in get_gaming_categories().values() if info.get('ja')
            ]
        except Exception as exc:  # pragma: no cover - optional helper
            logger.debug(f'Gaming metadata helpers unavailable: {exc}')

        if not self._gaming_keywords:
            self._gaming_keywords = [
                'ゲーミングデバイス',
                'ゲーミングマウス',
                'ゲーミングキーボード',
                'ゲーミングヘッドセット',
                'RGB',
                'eスポーツ',
                'FPS',
                'MOBA',
                'ワイヤレス',
                '高リフレッシュレート',
                'メカニカルスイッチ',
            ]

        if not self._gaming_category_fallbacks:
            self._gaming_category_fallbacks = ['ゲーミングデバイス', 'ゲーミング周辺機器', 'eスポーツ']
    
    def upload_image(self, image_data: bytes, filename: str, alt_text: str) -> Optional[str]:
        """
        画像をWordPress Media Libraryにアップロード
        
        Args:
            image_data: 画像のバイナリデータ
            filename: ファイル名
            alt_text: 画像の代替テキスト
        
        Returns:
            アップロードされた画像のURL（失敗時はNone）
        """
        try:
            # WordPress REST API: /wp-json/wp/v2/media
            url = urljoin(self.api_url, 'media')
            
            # ヘッダーを準備
            headers = {
                'Authorization': self.upload_headers['Authorization'],
                'Content-Disposition': f'attachment; filename="{filename}"',
            }
            
            # ファイルデータを準備
            files = {
                'file': (filename, image_data, 'image/png')
            }
            
            # アップロード実行
            response = requests.post(
                url,
                headers=headers,
                files=files,
                timeout=60
            )
            
            if response.status_code == 201:
                result = response.json()
                image_url = result.get('source_url')
                media_id = result.get('id')
                
                # 代替テキストを設定（オプション）
                if media_id and alt_text:
                    self._update_image_alt_text(media_id, alt_text)
                
                logger.info(f"✅ 画像アップロード成功: {filename} -> {image_url}")
                return image_url
            else:
                logger.error(f"❌ 画像アップロード失敗: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"画像アップロードエラー: {e}")
            return None
    
    def _update_image_alt_text(self, media_id: int, alt_text: str) -> bool:
        """
        アップロードした画像の代替テキストを更新
        
        Args:
            media_id: メディアID
            alt_text: 代替テキスト
        
        Returns:
            成功時True、失敗時False
        """
        try:
            url = urljoin(self.api_url, f'media/{media_id}')
            
            data = {
                'alt_text': alt_text
            }
            
            response = requests.post(
                url,
                headers=self.headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.debug(f"代替テキスト設定成功: {alt_text}")
                return True
            else:
                logger.warning(f"代替テキスト設定失敗: {response.status_code}")
                return False
                
        except Exception as e:
            logger.warning(f"代替テキスト設定エラー: {e}")
            return False
    
    def add_affiliate_links_to_markdown(self, markdown_content: str) -> str:
        """Markdownコンテンツ内のキーワードをAmazonアフィリエイトリンクに変換する（改良版ロジック）"""
        associate_tag = os.getenv("AMAZON_PARTNER_TAG")
        if not associate_tag or associate_tag == 'your_partner_tag_here':
            logger.warning("AMAZON_PARTNER_TAGが未設定のため、アフィリエイトリンクの変換をスキップします。")
            return markdown_content

        logger.info(f"Markdown記事のアフィリエイトリンク置換を開始します (タグ: {associate_tag})。")
        
        # アフィリエイト対象キーワード
        affiliate_keywords = [
            "ゲーミングキーボード", "ゲーミングマウス", "ゲーミングヘッドセット", "マイク",
            "マウスパッド", "ゲーミングモニター", "ウェブカメラ", "PCスピーカー",
            "ゲーミングPC", "グラフィックボード", "GPU", "CUDAコア", "ストリームプロセッサ", "CPU", "メモリ", "SSD", "M.2 SSD",
            "マザーボード", "PCケース", "電源ユニット", "CPUクーラー", "PCファン",
            "キャプチャーボード", "オーディオインターフェース", "ミキサー",
            "ゲーミングチェア", "ゲーミングデスク", "モニターアーム",
            "VRゴーグル", "VRヘッドセット", "Meta Quest", "PICO", "NVIDIA", "AMD", "Intel",
            "GeForce RTX 4090", "RTX 4090", "GeForce RTX 4080", "Radeon RX 7900 XTX",
            "Core i9", "Core i7", "Ryzen 9", "Ryzen 7", "DLSS",
            "ASUS", "MSI", "Gigabyte", "Razer", "Logicool", "SteelSeries", "Corsair",
            "おすすめ", "比較", "選び方", "レビュー", "最新", "価格"
        ]
        
        new_content = markdown_content
        converted_count = 0

        # キーワードを長い順にソート
        sorted_keywords = sorted(affiliate_keywords, key=len, reverse=True)

        for keyword in sorted_keywords:
            def create_amazon_affiliate_link(product_name):
                return f"https://www.amazon.co.jp/s?k={quote(product_name)}&tag={associate_tag}"

            def replacer(match):
                nonlocal converted_count
                # マッチしたのがリンク(group 1,2)かコード(group 3,4)なら、そのまま返す
                if match.group(1) or match.group(2) or match.group(3) or match.group(4):
                    return match.group(0)
                # それ以外なら、キーワード(group 5)をリンクに置換する
                else:
                    matched_keyword = match.group(5)
                    converted_count += 1
                    logger.info(f"キーワード '{matched_keyword}' をアフィリエイトリンクに変換しました。")
                    return f'[{matched_keyword}]({create_amazon_affiliate_link(matched_keyword)})'

            # Markdownリンク、コードブロック、またはキーワード自体にマッチする正規表現
            regex = re.compile(
                f"(\[[^\]]*\]\([^\]]*\))"    # Group 1: [text](url)
                f"|(<a[\s\S]*?<\/a>)"           # Group 2: <a href=\"...\">...</a>
                f"|(`[^`]*`)"                    # Group 3: `code`
                f"|(```[\s\S]*?```)"             # Group 4: ```code block```
                f"|(\b{re.escape(keyword)}\b)",  # Group 5: キーワード（単語として独立）
                re.IGNORECASE
            )
            new_content = regex.sub(replacer, new_content)

        if converted_count > 0:
            logger.info(f"アフィリエイトリンクの変換が完了しました。変換数: {converted_count}")
        else:
            logger.info("変換対象のキーワードが見つかりませんでした。")
            
        return new_content

    def publish_with_metadata(self, content_markdown: str, metadata: 'WordPressMetadata', status: str = 'draft', file_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """WordPressへ投稿する際にメタデータを付与する。"""
        try:
            logger.info(f"投稿準備: 『{metadata.title}』")

            is_html_file = file_path and file_path.lower().endswith((".html", ".htm"))

            if is_html_file and file_path is not None:
                logger.info(f"HTMLファイルとして投稿します: {os.path.basename(file_path)}")
                final_content = content_markdown
            else:
                logger.info("Markdownとして投稿します。")
                markdown_with_affiliates = self.add_affiliate_links_to_markdown(content_markdown)
                final_content = self.markdown_to_html(markdown_with_affiliates)

            # Safe access to metadata properties with defaults
            metadata_title = metadata.title or ""
            metadata_slug = metadata.slug or ""
            metadata_excerpt = metadata.excerpt or ""
            metadata_categories = metadata.categories or []
            metadata_tags = metadata.tags or []
            
            category_ids = self._get_or_create_category_ids(metadata_categories)
            tag_ids = self._get_or_create_tag_ids(metadata_tags)

            slug = self._ensure_article_slug(metadata_slug, metadata_title, content_markdown)
            excerpt = (metadata_excerpt or self._build_excerpt_fallback(metadata_title, content_markdown))[:150]

            seo_meta = {'description': metadata.meta_description} if metadata.meta_description else {}
            if os.getenv('ENABLE_AIOSEO_META', '').lower() in {'1', 'true', 'yes'}:
                if metadata.title:
                    seo_meta['aioseo_title'] = metadata.title
                if metadata.meta_description:
                    seo_meta['aioseo_description'] = metadata.meta_description

            # アイキャッチ画像の設定（記事内の最初の画像を使用）
            featured_media_id = self._extract_first_image_id(final_content)
            
            post_data = {
                'title': metadata.title,
                'content': final_content,
                'status': status,
                'slug': slug,
                'excerpt': excerpt,
                'categories': category_ids,
                'tags': tag_ids,
                'meta': seo_meta or None
            }
            
            # アイキャッチ画像IDがあれば追加
            if featured_media_id:
                post_data['featured_media'] = featured_media_id
                logger.info(f"✅ アイキャッチ画像を設定: ID {featured_media_id}")

            response = requests.post(
                urljoin(self.api_url, 'posts'),
                json=post_data,
                headers=self.headers,
                timeout=30
            )

            if response.status_code == 201:
                post_info = response.json()
                logger.info(f"WordPress投稿成功: ID={post_info['id']} title='{metadata.title}'")
                return post_info
            else:
                logger.error(f"WordPress投稿失敗: {response.status_code} - {response.text}")
                return None

        except Exception as exc:
            logger.error(f"WordPress投稿時のエラー: {exc}")
            return None

    def clean_article_content(self, article_content: str) -> Tuple[str, str]:
        """
        記事からメタデータを除去してクリーンな内容を取得
        """
        lines = article_content.strip().split('\n')
        
        content_start = 0
        for i, line in enumerate(lines):
            if line.strip() == '---':
                content_start = i + 1
                break
        
        clean_lines = lines[content_start:]
        clean_content = '\n'.join(clean_lines).strip()
        
        title = self._extract_title(clean_content)
        
        return title, clean_content
    
    def markdown_to_html(self, markdown_content: str) -> str:
        """
        MarkdownをHTMLに変換（Mermaid図解対応版）
        """
        if not MARKDOWN_AVAILABLE:
            logger.warning("Markdownライブラリが利用できません。プレーンテキストとして処理します。")
            return self._simple_markdown_to_html(markdown_content)
        
        try:
            # エスケープされた改行文字を実際の改行に変換
            cleaned_content = markdown_content.replace('\\n', '\n').replace('\\r', '\r')
            
            # JSONエスケープされた引用符を修正
            cleaned_content = cleaned_content.replace('\\"', '"').replace("\\'", "'")
            
            # Mermaid図解の前処理
            enable_mermaid = os.getenv('ENABLE_MERMAID_DIAGRAMS', 'true').lower() in {'1', 'true', 'yes'}
            processed_content = self._process_mermaid_diagrams(cleaned_content) if enable_mermaid else cleaned_content
            
            extensions = [
                'markdown.extensions.extra',
                'markdown.extensions.codehilite',
                'markdown.extensions.toc',
                'markdown.extensions.tables',
                'markdown.extensions.nl2br',
            ]
            
            # This check ensures we only use markdown.Markdown when it's available
            if markdown is not None:
                md = markdown.Markdown(extensions=extensions)
                html_content = md.convert(processed_content)
            else:
                # This shouldn't happen due to the MARKDOWN_AVAILABLE check, but just in case
                html_content = self._simple_markdown_to_html(processed_content)
            
            logger.debug(f"Markdown→HTML変換完了: {len(markdown_content)}文字 → {len(html_content)}文字")
            return html_content
            
        except Exception as e:
            logger.error(f"Markdown変換中にエラー: {e}")
            return self._simple_markdown_to_html(markdown_content)
    
    def _process_mermaid_diagrams(self, markdown_content: str) -> str:
        """
        Mermaid図解をWordPress対応形式に変換
        
        環境変数MERMAID_RENDER_METHODで処理方法を制御:
        - 'image': Mermaid.ink経由で画像化（デフォルト）
        - 'shortcode': WordPressプラグイン対応のshortcode形式
        - 'html': カスタムHTML形式（Mermaid.jsライブラリ使用）
        - 'disable': Mermaid処理を無効化（元のコードブロックのまま）
        """
        import re
        
        # 環境変数からレンダリング方法を取得（デフォルトを'image'に変更）
        render_method = os.getenv('MERMAID_RENDER_METHOD', 'image').lower()
        
        if render_method == 'disable':
            logger.info("Mermaid処理が無効に設定されています")
            return markdown_content
        
        def mermaid_replacer(match):
            mermaid_code = match.group(1).strip()
            diagram_title = "Mermaid Diagram"
            
            # タイトルを抽出（title行がある場合）
            title_match = re.search(r'title\s+(.+)', mermaid_code)
            if title_match:
                diagram_title = title_match.group(1)
            
            if render_method == 'image':
                # 方法1: Mermaid.ink経由で画像化（推奨）
                try:
                    encoded_diagram = self._encode_mermaid_for_url(mermaid_code)
                    image_url = f"https://mermaid.ink/img/{encoded_diagram}"
                    image_format = f'<div class="mermaid-diagram">\n<h4>{diagram_title}</h4>\n<img src="{image_url}" alt="{diagram_title}" class="mermaid-chart" style="max-width: 100%; height: auto;" />\n<p><small>※ この図解はMermaid.inkサービスを使用して生成されました</small></p>\n</div>'
                    
                    logger.info(f"Mermaid図解を画像化: {diagram_title}")
                    return image_format
                    
                except Exception as e:
                    logger.warning(f"Mermaid画像化に失敗: {e}")
                    # フォールバックでshortcode形式に
                    return f"[mermaid]\n{mermaid_code}\n[/mermaid]"
            
            elif render_method == 'shortcode':
                # 方法2: WordPressプラグイン対応のshortcode形式
                logger.info(f"Mermaidをshortcode形式で出力: {diagram_title}")
                return f"[mermaid title=\"{diagram_title}\"]\n{mermaid_code}\n[/mermaid]"
            
            elif render_method == 'html':
                # 方法3: カスタムHTML形式（Mermaid.jsライブラリ自動読み込み）
                logger.info(f"MermaidをHTML形式で出力: {diagram_title}")
                
                # ユニークIDを生成
                import hashlib
                unique_id = hashlib.md5(mermaid_code.encode()).hexdigest()[:8]
                
                html_format = f'''<!-- wp:html -->
<div class="mermaid-container" id="mermaid-{unique_id}">
<h4 style="margin-bottom: 10px; color: #333;">{diagram_title}</h4>
<div class="mermaid-diagram" style="text-align: center; margin: 20px 0; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px; background-color: #fafafa;">
<pre class="mermaid" id="diagram-{unique_id}">
{mermaid_code}
</pre>
</div>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.6.1/dist/mermaid.min.js"></script>
<script>
document.addEventListener('DOMContentLoaded', function() {{
    if (typeof mermaid !== 'undefined') {{
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
        mermaid.init(undefined, document.getElementById('diagram-{unique_id}'));
    }}
}});
</script>
</div>
<!-- /wp:html -->'''
                return html_format
            

            elif render_method == 'hybrid':
                # 方法4: ハイブリッド形式（画像化 + HTMLフォールバック）
                logger.info(f"Mermaidをハイブリッド形式で出力: {diagram_title}")
                
                try:
                    # まず画像化を試行
                    encoded_diagram = self._encode_mermaid_for_url(mermaid_code)
                    image_url = f"https://mermaid.ink/img/{encoded_diagram}"
                    
                    # ユニークIDを生成
                    import hashlib
                    unique_id = hashlib.md5(mermaid_code.encode()).hexdigest()[:8]
                    
                    # 画像 + HTMLフォールバックの両方を提供
                    hybrid_format = f'''<!-- wp:html -->
<div class="mermaid-hybrid-container" id="mermaid-{unique_id}">
<h4 style="margin-bottom: 10px; color: #333;">{diagram_title}</h4>
<div class="mermaid-display" style="text-align: center; margin: 20px 0; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px; background-color: #fafafa;">
    <!-- 画像版（即座に表示） -->
    <img src="{image_url}" alt="{diagram_title}" class="mermaid-image" style="max-width: 100%; height: auto; display: block;" onerror="this.style.display='none'; document.getElementById('mermaid-fallback-{unique_id}').style.display='block';" />
    
    <!-- HTMLフォールバック（画像読み込み失敗時） -->
    <div id="mermaid-fallback-{unique_id}" style="display: none;">
        <pre class="mermaid">
{mermaid_code}
        </pre>
        <script src="https://cdn.jsdelivr.net/npm/mermaid@10.6.1/dist/mermaid.min.js"></script>
        <script>
        if (typeof mermaid !== 'undefined') {{
            mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
            mermaid.init();
        }}
        </script>
    </div>
</div>
<p style="font-size: 12px; color: #666; text-align: center; margin-top: 10px;">
    <small>※ この図解はMermaid技術を使用して生成されています</small>
</p>
</div>
<!-- /wp:html -->'''
                    return hybrid_format
                    
                except Exception as e:
                    logger.warning(f"Mermaidハイブリッド処理に失敗: {e}")
                    # 完全フォールバック
                    return f"[mermaid]\n{mermaid_code}\n[/mermaid]"
            
            else:
                # 不明なメソッドの場合はデフォルトで画像化
                logger.warning(f"不明なMERMAID_RENDER_METHOD: {render_method}, 画像化にフォールバック")
                try:
                    encoded_diagram = self._encode_mermaid_for_url(mermaid_code)
                    image_url = f"https://mermaid.ink/img/{encoded_diagram}"
                    return f'<img src="{image_url}" alt="{diagram_title}" class="mermaid-chart" />'
                except Exception as e:
                    return f"[mermaid]\n{mermaid_code}\n[/mermaid]"
        
        # ```mermaid ... ``` パターンをすべて置換
        processed_content = re.sub(
            r'```mermaid\s*\n(.*?)\n```',
            mermaid_replacer,
            markdown_content,
            flags=re.DOTALL | re.IGNORECASE
        )
        
        mermaid_count = len(re.findall(r'```mermaid', markdown_content))
        processed_count = len(re.findall(r'```mermaid', processed_content))
        converted_count = mermaid_count - processed_count
        
        if converted_count > 0:
            logger.info(f"Mermaid図解を{converted_count}個変換しました（方法: {render_method}）")
        
        return processed_content
    
    def _encode_mermaid_for_url(self, mermaid_code: str) -> str:
        """
        MermaidコードをURL安全な形式にエンコード
        """
        import base64
        import json
        
        # Mermaid.live形式のJSONペイロード作成
        payload = {
            "code": mermaid_code,
            "mermaid": {
                "theme": "default"
            }
        }
        
        # JSON文字列をBase64エンコード
        json_str = json.dumps(payload)
        encoded = base64.urlsafe_b64encode(json_str.encode()).decode()
        
        return encoded
    
    def _simple_markdown_to_html(self, markdown_content: str) -> str:
        """
        シンプルなMarkdown→HTML変換（フォールバック用）
        """
        html = markdown_content
        html = re.sub(r'^### (.*?)', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.*?)', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.*?)', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'__(.*?)__', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.*?)\*', r'<em>\1</em>', html)
        html = re.sub(r'_(.*?)_', r'<em>\1</em>', html)
        html = re.sub(r'^\* (.*?)', r'<li>\1</li>', html, flags=re.MULTILINE)
        html = re.sub(r'^- (.*?)', r'<li>\1</li>', html, flags=re.MULTILINE)
        html = re.sub(r'(<li>.*?</li>)', r'<ul>\1</ul>', html, flags=re.DOTALL)
        paragraphs = html.split('\n\n')
        html_paragraphs = []
        for para in paragraphs:
            para = para.strip()
            if para and not para.startswith('<'):
                para = f'<p>{para}</p>'
            html_paragraphs.append(para)
        html = '\n\n'.join(html_paragraphs)
        html = html.replace('\n', '<br>\n')
        logger.debug("シンプルなMarkdown→HTML変換完了")
        return html
    
    def _extract_title(self, content: str) -> str:
        """AI記事からメインタイトルを抽出（AI特化版）"""
        lines = content.split('\n')
        first_heading = None
        main_title = None
        for line in lines:
            line = line.strip()
            if line.startswith('# ') and len(line) > 2:
                title = line[2:].strip()
                if not self._is_generic_heading(title):
                    return self._clean_ai_title(title)
                elif not first_heading:
                    first_heading = title
            elif line.startswith('### ') and len(line) > 4:
                title = line[4:].strip()
                if not self._is_generic_heading(title):
                    if not main_title:
                        main_title = title
            elif line.startswith('## ') and len(line) > 3:
                title = line[3:].strip()
                if not self._is_generic_heading(title) and not main_title:
                    main_title = title
        if main_title:
            return self._clean_ai_title(main_title)
        elif first_heading:
            return self._clean_ai_title(first_heading)
        else:
            return "AI技術最新情報"
    
    def _is_generic_heading(self, heading: str) -> bool:
        """一般的な見出し（メインタイトルではない）かどうかを判定"""
        generic_headings = ['はじめに', '概要', 'まとめ', '結論', '終わりに', '最後に', '導入', 'イントロ', '序論', '前置き', '背景', '目次', '1.', '2.', '3.', '4.', '5.', '①', '②', '③', '④', '⑤']
        heading_clean = heading.strip().lower()
        for generic in generic_headings:
            if heading_clean.startswith(generic.lower()):
                return True
        return False
    
    def _clean_ai_title(self, title: str) -> str:
        """AI記事タイトルのクリーニング"""
        if '：' in title and not title.endswith('？') and not title.endswith('?'):
            title = title.split('：')[0]
        elif ':' in title and not title.endswith('？') and not title.endswith('?'):
            title = title.split(':')[0]
        title = re.sub(r'[！!]+, ', '', title).strip()
        title = re.sub(r'完全ガイド, ', 'ガイド', title)
        title = re.sub(r'徹底解説, ', '解説', title)
        title = re.sub(r'詳細解説, ', '解説', title)
        if len(title) > 60:
            title = title[:57] + '...'
        return title
    
    def _extract_title_from_filename(self, file_path: str) -> str:
        """ファイル名からタイトルを推測"""
        filename = os.path.splitext(os.path.basename(file_path))[0]
        title = re.sub(r'_?(gemini|openai)_?search, ', '', filename, flags=re.IGNORECASE)
        title = re.sub(r'_?最新情報, ', '', title)
        title = title.replace('_', ' ')
        title = title.strip()
        if title:
            return title
        else:
            return "AI技術最新情報"
    
    def create_post(self, title: str, content: str, status: str = 'draft', use_ai_metadata: bool = False) -> Optional[Dict[str, Any]]:
        """WordPressに記事を作成（AIメタデータ対応）。"""
        try:
            post_status = status or self.post_status or 'draft'

            if use_ai_metadata:
                try:
                    if self.blog_type == 'gaming':
                        from src.generators.gaming_metadata_generator import GamingMetadataGenerator
                        metadata_generator = GamingMetadataGenerator()
                    else:
                        from src.generators.ai_metadata_generator import AIMetadataGenerator
                        metadata_generator = AIMetadataGenerator()

                    metadata = metadata_generator.generate_metadata(content, title)
                    final_title = metadata.title or title
                    slug = metadata.slug or ''
                    excerpt = metadata.excerpt or ''
                    ai_tags = metadata.tags or []
                    ai_categories = metadata.categories or []
                    meta_description = metadata.meta_description or ''
                except Exception as exc:
                    print(f"[AI-META][WARN] メタデータ生成に失敗したためフォールバック: {exc}")
                    final_title = title
                    slug = self._generate_simple_slug(title)
                    excerpt = self._build_excerpt_fallback(title, content)
                    ai_tags = []
                    ai_categories = self._get_default_categories()
                    meta_description = self._build_default_meta_description(title)
            else:
                final_title = title
                slug = self._generate_simple_slug(title)
                excerpt = self._build_excerpt_fallback(title, content)
                ai_tags = []
                ai_categories = self._get_default_categories()
                meta_description = self._build_default_meta_description(title)

            slug = slug or self._generate_simple_slug(final_title)
            excerpt = (excerpt or self._build_excerpt_fallback(final_title, content))[:150]
            meta_description = (meta_description or self._build_default_meta_description(final_title))[:160]

            ai_categories = [cat for cat in ai_categories if cat]
            if not ai_categories:
                ai_categories = self._get_default_categories()

            combined_tags = [tag for tag in ai_tags if tag]
            combined_tags.extend(self._extract_tags(content))
            seen_tags = set()
            deduped_tags: List[str] = []
            for tag in combined_tags:
                tag_key = tag.lower() if isinstance(tag, str) else str(tag)
                if tag_key not in seen_tags:
                    deduped_tags.append(tag)
                    seen_tags.add(tag_key)

            markdown_with_affiliates = self.add_affiliate_links_to_markdown(content)
            final_content = self.markdown_to_html(markdown_with_affiliates)

            category_ids = self._get_or_create_category_ids(ai_categories)
            tag_ids = self._get_or_create_tag_ids(deduped_tags)

            seo_meta = {'description': meta_description}
            if os.getenv('ENABLE_AIOSEO_META', '').lower() in {'1', 'true', 'yes'}:
                seo_meta['aioseo_title'] = final_title
                seo_meta['aioseo_description'] = meta_description

            # Prepare post data with author information to prevent blank editor issue
            post_data = {
                'title': final_title,
                'content': final_content,
                'status': post_status,
                'slug': slug,
                'excerpt': excerpt,
                'format': 'standard',
                'categories': category_ids,
                'tags': tag_ids,
                'meta': seo_meta
            }

            # Add author if available
            if self.user_id:
                post_data['author'] = self.user_id
                # Add edit lock metadata to prevent conflicts
                post_data['meta'] = {
                    **seo_meta,
                    '_edit_lock': f"{int(datetime.now().timestamp())}:{self.user_id}",
                    '_edit_last': self.user_id
                }

            response = requests.post(
                urljoin(self.api_url, 'posts'),
                json=post_data,
                headers=self.headers,
                timeout=30
            )

            if response.status_code == 201:
                post_info = response.json()
                logger.info(f"WordPress記事作成成功: ID={post_info['id']} title='{final_title}'")
                return post_info
            else:
                logger.error(f"WordPress記事作成失敗: {response.status_code} - {response.text}")
                return None

        except Exception as exc:
            logger.error(f"WordPress記事作成エラー: {exc}")
            return None

    def _extract_tags(self, content: str) -> list:
        """記事コンテンツからタグ候補を抽出"""
        tags: List[str] = []
        content_lower = content.lower()

        if self.blog_type == 'gaming':
            keywords = list(dict.fromkeys((self._gaming_keywords or []) + (self._gaming_category_fallbacks or [])))
            for keyword in keywords:
                if not keyword:
                    continue
                keyword_lower = keyword.lower()
                if (keyword_lower and keyword_lower in content_lower) or keyword in content:
                    tags.append(keyword)
            return list(dict.fromkeys(tags))

        ai_keywords = ['AI', '人工知能', '機械学習', '生成AI', 'ChatGPT', 'Claude', 'Gemini', 'OpenAI', 'Anthropic',
                       'Google AI', 'Microsoft AI', 'ディープラーニング', '自然言語処理', 'NLP', 'コンピュータビジョン', 'CV',
                       'LLM', 'GPT', 'Hugging Face', 'LangChain', 'Midjourney', 'Stable Diffusion', 'DALL-E',
                       'Transformer', 'BERT', 'RAG', 'ファインチューニング', 'プロンプト', 'API', 'SDK', 'データセット',
                       'オートメーション', '倫理', '導入事例', 'ニューラルネットワーク', 'AGI', 'マルチモーダル', 'エージェント',
                       'AutoML', 'MLOps', 'AI活用', 'バイアス', 'ナレッジ', 'Perplexity', 'Cursor', 'GitHub Copilot',
                       'Notion AI', 'Runway', 'Sora', 'Suno', 'ElevenLabs', 'Replicate', 'Cohere', 'Mistral']

        for keyword in ai_keywords:
            if keyword.lower() in content_lower:
                tags.append(keyword)

        return list(dict.fromkeys(tags))
    def _sanitize_slug(self, text: str) -> str:
        slug = re.sub(r'[^a-z0-9\s-]', '', (text or '').lower())
        slug = re.sub(r'\s+', '-', slug.strip())
        slug = re.sub(r'-+', '-', slug)
        return slug.strip('-')

    def _extract_ascii_keywords(self, text: str) -> List[str]:
        words = re.findall(r'[a-z0-9]{3,}', (text or '').lower())
        seen = set()
        unique = []
        for word in words:
            if word not in seen:
                seen.add(word)
                unique.append(word)
            if len(unique) >= 6:
                break
        return unique

    def _romanize_for_slug(self, text: str) -> str:
        combos = {
            'きゃ':'kya','きゅ':'kyu','きょ':'kyo','ぎゃ':'gya','ぎゅ':'gyu','ぎょ':'gyo',
            'しゃ':'sha','しゅ':'shu','しょ':'sho','じゃ':'ja','じゅ':'ju','じょ':'jo',
            'ちゃ':'cha','ちゅ':'chu','ちょ':'cho','ちゃ':'cha','ぢゃ':'ja','ぢゅ':'ju','ぢょ':'jo',
            'にゃ':'nya','にゅ':'nyu','にょ':'にょ','ひゃ':'hya','ひゅ':'hyu','ひょ':'hyo',
            'びゃ':'bya','びゅ':'byu','びょ':'びょ','ぴゃ':'pya','ぴゅ':'pyu','ぴょ':'ぴょ',
            'みゃ':'mya','みゅ':'myu','みょ':'みょ','りゃ':'rya','りゅ':'りゅ','りょ':'りょ',
            'ゔぁ':'va','ゔぃ':'vi','ゔぇ':'ve','ゔぉ':'vo','ゔゅ':'vyu',
            'キャ':'kya','キュ':'kyu','キョ':'kyo','ギャ':'gya','ギュ':'gyu','ギョ':'gyo',
            'シャ':'sha','シュ':'shu','ショ':'sho','ジャ':'ja','ジュ':'ju','ジョ':'jo',
            'チャ':'cha','チュ':'chu','チョ':'cho','ニャ':'nya','ニュ':'nyu','ニョ':'にょ',
            'ヒャ':'hya','ヒュ':'hyu','ヒョ':'hyo','ビャ':'bya','ビュ':'byu','ビョ':'びょ',
            'ピャ':'pya','ピュ':'pyu','ピョ':'ぴょ','ミャ':'mya','ミュ':'myu','ミョ':'みょ',
            'リャ':'rya','リュ':'りゅ','リョ':'りょ','ヴァ':'va','ヴィ':'vi','ヴェ':'ve','ヴォ':'vo','ヴュ':'vyu'
        }
        kana_map = {
            'あ':'a','い':'i','う':'u','え':'e','お':'o','か':'ka','き':'ki','く':'ku','け':'ke','こ':'こ',
            'さ':'sa','し':'shi','す':'su','せ':'se','そ':'そ','た':'た','ち':'chi','つ':'つ','て':'て','と':'と',
            'な':'な','に':'に','ぬ':'ぬ','ね':'ね','の':'の','は':'は','ひ':'ひ','ふ':'ふ','へ':'へ','ほ':'ほ',
            'ま':'ま','み':'み','む':'む','め':'め','も':'も','や':'や','ゆ':'ゆ','よ':'よ','ら':'ら','り':'り','る':'る','れ':'れ','ろ':'ろ',
            'わ':'わ','を':'お','ん':'ん','が':'が','ぎ':'ぎ','ぐ':'ぐ','げ':'げ','ご':'ご','ざ':'ざ','じ':'じ','ず':'ず','ぜ':'ぜ','ぞ':'ぞ',
            'だ':'だ','ぢ':'じ','づ':'ず','で':'で','ど':'ど','ば':'ば','び':'び','ぶ':'ぶ','べ':'べ','ぼ':'ぼ','ぱ':'ぱ','ぴ':'ぴ','ぷ':'ぷ','ぺ':'ぺ','ぽ':'ぽ',
            'ぁ':'a','ぃ':'i','ぅ':'u','ぇ':'e','ぉ':'o','ゃ':'や','ゅ':'ゆ','ょ':'よ','っ':'' ,
            'ア':'a','イ':'i','ウ':'u','エ':'e','オ':'o','カ':'ka','キ':'ki','ク':'ku','ケ':'ke','コ':'こ',
            'サ':'sa','シ':'shi','ス':'su','セ':'se','ソ':'そ','タ':'ta','チ':'chi','ツ':'つ','テ':'て','ト':'と',
            'ナ':'na','ニ':'に','ヌ':'ぬ','ネ':'ね','ノ':'の','ハ':'は','ヒ':'ひ','フ':'ふ','ヘ':'へ','ホ':'ほ',
            'マ':'ま','ミ':'み','ム':'む','メ':'め','モ':'も','ヤ':'や','ユ':'ゆ','ヨ':'よ','ラ':'ら','リ':'り','ル':'る','レ':'れ','ロ':'ろ',
            'ワ':'わ','ヲ':'お','ン':'ん','ガ':'が','ギ':'ぎ','グ':'ぐ','ゲ':'げ','ゴ':'ご','ザ':'ざ','ジ':'じ','ズ':'ず','ゼ':'ぜ','ゾ':'ぞ',
            'ダ':'だ','ヂ':'じ','ヅ':'ず','デ':'で','ド':'ど','バ':'ば','ビ':'び','ブ':'ぶ','ベ':'べ','ボ':'ぼ','パ':'ぱ','ピ':'ぴ','プ':'ぷ','ペ':'ぺ','ポ':'ぽ',
            'ァ':'a','ィ':'i','ゥ':'u','ェ':'e','ォ':'o','ャ':'や','ュ':'ゆ','ョ':'よ','ッ':'', 'ヴ':'vu'
        }
        small_tsu = {'っ','ッ'}
        result = []
        i = 0
        text = text or ''
        while i < len(text):
            if i + 1 < len(text):
                pair = text[i:i+2]
                if pair in combos:
                    result.append(combos[pair])
                    i += 2
                    continue
            char = text[i]
            if char in small_tsu:
                if i + 1 < len(text):
                    next_char = text[i+1]
                    romaji = ''
                    if i + 2 < len(text) and text[i+1:i+3] in combos:
                        romaji = combos[text[i+1:i+3]]
                    else:
                        romaji = kana_map.get(next_char, '')
                    consonant = ''
                    for c in romaji:
                        if c in 'bcdfghjklmnpqrstvwxyz':
                            consonant = c
                            break
                    if consonant:
                        result.append(consonant)
                i += 1
                continue
            if char == 'ー' and result:
                for c in reversed(result[-1]):
                    if c in 'aeiou':
                        result.append(c)
                        break
                i += 1
                continue
            romaji = kana_map.get(char)
            if romaji is not None:
                result.append(romaji)
            elif char.isascii():
                result.append(char)
            i += 1
        return ''.join(result)

    def _ensure_article_slug(self, slug_candidate: str, title: str, source_text: str = '') -> str:
        slug = self._sanitize_slug(slug_candidate or '')
        max_length = 60 if self.blog_type == 'gaming' else 50

        if not slug:
            slug = self._sanitize_slug(title)
        if not slug and source_text:
            keywords = self._extract_ascii_keywords(source_text)
            if keywords:
                slug = self._sanitize_slug('-'.join(keywords))
        if not slug:
            romanized = self._romanize_for_slug(title)
            slug = self._sanitize_slug(romanized)
        if not slug:
            prefix = 'gaming' if self.blog_type == 'gaming' else 'ai'
            slug = f"{prefix}-{datetime.now().strftime('%Y%m%d%H%M')}"
        return slug[:max_length]

    def _generate_simple_slug(self, title: str) -> str:
        """シンプルなスラッグ生成"""
        if not title:
            return 'gaming-device' if self.blog_type == 'gaming' else 'ai-article'

        slug = re.sub(r'[^a-zA-Z0-9\s-]', '', title.lower())
        slug = re.sub(r'\s+', '-', slug.strip())
        slug = re.sub(r'-+', '-', slug)
        slug = slug.strip('-')

        if not slug:
            return 'gaming-device' if self.blog_type == 'gaming' else 'ai-article'

        max_length = 60 if self.blog_type == 'gaming' else 50
        return slug[:max_length]

    def _build_excerpt_fallback(self, title: str, content: str) -> str:
        base = (title or '').strip()
        if len(base) < 50:
            content_text = re.sub(r'\s+', ' ', (content or '').strip())
            if content_text:
                base = f"{base} {content_text}".strip() if base else content_text
        return (base or '最新情報').strip()[:150]

    def _get_default_categories(self) -> List[str]:
        if self.blog_type == 'gaming':
            if self._gaming_category_fallbacks:
                return self._gaming_category_fallbacks[:2]
            return ['ゲーミングデバイス']
        return ['AI・テック']

    def _build_default_meta_description(self, title: str) -> str:
        safe_title = (title or '').strip()
        if self.blog_type == 'gaming':
            base = safe_title or 'ゲーミングデバイス最新情報'
            return f"{base}に関するゲーミングデバイスや周辺機器の最新情報をわかりやすく解説します。"
        base = safe_title or 'AI最新情報'
        return f"{base}に関するAI・テックの最新ニュースと活用ポイントをまとめました。"
    
    def _get_or_create_ids(self, endpoint: str, names: List[str]) -> List[int]:
        """共通のID取得・作成処理"""
        ids = []
        if not names:
            return ids
        
        try:
            existing_items_res = requests.get(urljoin(self.api_url, f'{endpoint}?per_page=100'), headers=self.headers, timeout=15)
            existing_items_res.raise_for_status()
            existing_items = {item['name']: item['id'] for item in existing_items_res.json()}
        except requests.RequestException as e:
            logger.error(f"既存の{endpoint}の取得に失敗: {e}")
            existing_items = {}

        for name in names:
            if name in existing_items:
                ids.append(existing_items[name])
                continue
            
            try:
                logger.info(f"新しい{endpoint}を作成します: {name}")
                create_data = {'name': name, 'slug': self._generate_simple_slug(name)}
                create_res = requests.post(urljoin(self.api_url, endpoint), json=create_data, headers=self.headers, timeout=10)
                
                if create_res.status_code == 201:
                    new_item = create_res.json()
                    ids.append(new_item['id'])
                    existing_items[name] = new_item['id']
                    logger.info(f"新しい{endpoint}作成成功: {name} (ID: {new_item['id']})")
                else:
                    logger.error(f"{endpoint}の作成に失敗: {name}, Status: {create_res.status_code}, Response: {create_res.text}")

            except requests.RequestException as e:
                logger.error(f"{endpoint}の作成中にエラー ({name}): {e}")

        return ids

    def _get_or_create_category_ids(self, category_names: List[str]) -> List[int]:
        """カテゴリ名からIDを取得・存在しない場合は作成"""
        ids = self._get_or_create_ids('categories', category_names)
        if ids:
            return ids

        env_keys: List[str] = []
        if self.blog_type == 'gaming':
            env_keys.extend(['WORDPRESS_GAMING_CATEGORY_ID', 'WORDPRESS_DEFAULT_CATEGORY_ID', 'WORDPRESS_AI_CATEGORY_ID'])
        else:
            env_keys.extend(['WORDPRESS_AI_CATEGORY_ID', 'WORDPRESS_DEFAULT_CATEGORY_ID'])

        default_cat_id = None
        for key in env_keys:
            value = os.getenv(key)
            if value:
                default_cat_id = value
                break

        if default_cat_id:
            try:
                ids.append(int(default_cat_id))
            except ValueError:
                logger.error(f"無効なデフォルトカテゴリID: {default_cat_id}")
        elif self.blog_type == 'gaming' and self._gaming_category_fallbacks:
            ids = self._get_or_create_ids('categories', self._gaming_category_fallbacks[:1])

        return ids
    def _get_or_create_tag_ids(self, tag_names: List[str]) -> List[int]:
        """タグ名からIDを取得、存在しない場合は作成"""
        return self._get_or_create_ids('tags', tag_names)

    def upload_image_from_file(self, image_path: str, alt_text: str = "", caption: str = "") -> Optional[Dict[str, Any]]:
        """
        画像ファイルをWordPressメディアライブラリにアップロード（ファイルパスから）
        
        Note: このメソッドは後方互換性のために残されています。
        新しいコードでは upload_image(image_data, filename, alt_text) を使用してください。
        """
        try:
            if not os.path.exists(image_path):
                logger.error(f"画像ファイルが見つかりません: {image_path}")
                return None
            original_filename = os.path.basename(image_path)
            safe_filename = self._sanitize_filename_for_upload(original_filename)
            mime_type = self._get_mime_type(image_path)
            with open(image_path, 'rb') as f:
                image_data = f.read()
            upload_headers = self.upload_headers.copy()
            upload_headers['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
            upload_headers['Content-Type'] = mime_type
            response = requests.post(urljoin(self.api_url, 'media'), headers=upload_headers, data=image_data, timeout=60)
            if response.status_code == 201:
                media_info = response.json()
                if alt_text or caption:
                    self._update_media_metadata(media_info['id'], alt_text, caption)
                logger.info(f"画像アップロード成功: {safe_filename} -> ID: {media_info['id']}")
                return media_info
            else:
                logger.error(f"画像アップロード失敗: {response.status_code} - {response.text}")
                return None
        except Exception as e:
            logger.error(f"画像アップロード中にエラー: {image_path} - {str(e)}")
            return None
    
    def _get_mime_type(self, file_path: str) -> str:
        """
        ファイルのMIMEタイプを取得
        """
        import mimetypes
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type:
            return mime_type
        ext = os.path.splitext(file_path)[1].lower()
        mime_types = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.gif': 'image/gif', '.webp': 'image/webp'}
        return mime_types.get(ext, 'image/jpeg')
    
    def _sanitize_filename_for_upload(self, filename: str) -> str:
        """
        アップロード用にファイル名を安全な英語文字列に変換
        """
        import hashlib
        name, ext = os.path.splitext(filename)
        safe_name = re.sub(r'[^\x00-\x7F]', '_', name)
        safe_name = re.sub(r'[^\w\-_]', '_', safe_name)
        safe_name = re.sub(r'_+', '_', safe_name)
        safe_name = safe_name.strip('_')
        if not safe_name or len(safe_name) < 3 or not safe_name.replace('_', '').isalnum():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            hash_part = hashlib.md5(filename.encode('utf-8')).hexdigest()[:8]
            safe_name = f"ai_generated_image_{timestamp}_{hash_part}"
        if len(safe_name) > 50:
            safe_name = safe_name[:50]
        try:
            safe_name.encode('ascii')
        except UnicodeEncodeError:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            hash_part = hashlib.md5(filename.encode('utf-8')).hexdigest()[:8]
            safe_name = f"ai_image_{timestamp}_{hash_part}"
        return safe_name + ext
    
    def _update_media_metadata(self, media_id: int, alt_text: str, caption: str):
        """
        メディアのメタデータを更新
        """
        try:
            update_data = {}
            if alt_text:
                update_data['alt_text'] = alt_text
            if caption:
                update_data['caption'] = {'rendered': caption}
            if update_data:
                response = requests.post(urljoin(self.api_url, f'media/{media_id}'), json=update_data, headers=self.headers, timeout=30)
                if response.status_code == 200:
                    logger.debug(f"メディアメタデータ更新成功: ID {media_id}")
                else:
                    logger.warning(f"メディアメタデータ更新失敗: {response.status_code}")
        except Exception as e:
            logger.warning(f"メディアメタデータ更新エラー: {e}")
    
    def publish_article_with_images(self, title: str, content: str, images: list, status: str = 'draft') -> Optional[Dict[str, Any]]:
        """
        記事と画像を統合してWordPressに投稿
        """
        try:
            print(f"🚀 WordPress画像統合投稿開始: {title}")
            print(f"📸 統合予定画像数: {len(images)}")
            uploaded_images = []
            for i, image in enumerate(images, 1):
                print(f"   📤 画像{i}アップロード中...")
                if hasattr(image, 'file_path'):
                    image_path = image.file_path
                    alt_text = image.alt_text
                    caption = image.caption
                    position = image.position
                else:
                    image_path = image.get('file_path', '')
                    alt_text = image.get('alt_text', '')
                    caption = image.get('caption', '')
                    position = image.get('position', f'image_{i}')
                media_info = self.upload_image(image_path, alt_text, caption)
                if media_info:
                    uploaded_images.append({'media_info': media_info, 'position': position, 'alt_text': alt_text, 'caption': caption})
                    print(f"   ✅ 画像{i}アップロード成功")
                else:
                    print(f"   ❌ 画像{i}アップロード失敗")
            enhanced_content = self._integrate_images_into_content(content, uploaded_images)
            post_info = self.create_post(title, enhanced_content, status)
            if post_info:
                print(f"✅ 画像付き記事投稿成功: WordPress ID {post_info['id']}")
                print(f"   統合画像数: {len(uploaded_images)}")
            return post_info
        except Exception as e:
            logger.error(f"画像付き記事投稿中にエラー: {str(e)}")
            return None
    
    def _integrate_images_into_content(self, content: str, uploaded_images: list) -> str:
        """
        記事内容に画像を統合
        """
        if not uploaded_images:
            return content
        lines = content.split('\n')
        enhanced_lines = []
        header_images = [img for img in uploaded_images if img['position'] == 'header']
        if header_images:
            first_heading_found = False
            for line in lines:
                enhanced_lines.append(line)
                if not first_heading_found and (line.startswith('#') or line.startswith('##')):
                    first_heading_found = True
                    for img in header_images:
                        media_info = img['media_info']
                        image_html = f'\n<img src="{media_info["source_url"]}" alt="{img["alt_text"]}" class="wp-image-{media_info["id"]}" />\n'
                        if img['caption']:
                            image_html += f'<p><em>{img["caption"]}</em></p>\n'
                        enhanced_lines.append(image_html)
        else:
            enhanced_lines = lines.copy()
        middle_images = [img for img in uploaded_images if img['position'] == 'middle']
        if middle_images:
            insert_position = int(len(enhanced_lines) * 0.6)
            for img in middle_images:
                media_info = img['media_info']
                image_html = f'\n<img src="{media_info["source_url"]}" alt="{img["alt_text"]}" class="wp-image-{media_info["id"]}" />\n'
                if img['caption']:
                    image_html += f'<p><em>{img["caption"]}</em></p>\n'
                enhanced_lines.insert(insert_position, image_html)
                insert_position += 1
        return '\n'.join(enhanced_lines)
    
    def _extract_first_image_id(self, html_content: str) -> Optional[int]:
        """
        HTML記事内の最初の画像IDを抽出してアイキャッチ画像として使用
        
        Args:
            html_content: HTML形式の記事コンテンツ
            
        Returns:
            最初の画像のメディアID、見つからない場合はNone
        """
        try:
            # wp-image-{ID} クラスを持つ画像を探す
            import re
            
            # パターン1: class="wp-image-{ID}" 形式
            pattern1 = r'class="[^"]*wp-image-(\d+)[^"]*"'
            match = re.search(pattern1, html_content)
            
            if match:
                image_id = int(match.group(1))
                logger.info(f"📸 記事内の最初の画像を検出: ID {image_id}")
                return image_id
            
            # パターン2: <img> タグのsrc属性からWordPressメディアURLを解析
            pattern2 = r'<img[^>]+src="[^"]*wp-content/uploads/[^"]*"[^>]*>'
            img_match = re.search(pattern2, html_content)
            
            if img_match:
                img_tag = img_match.group(0)
                # URLから画像ファイル名を抽出
                url_pattern = r'src="([^"]+)"'
                url_match = re.search(url_pattern, img_tag)
                
                if url_match:
                    image_url = url_match.group(1)
                    # WordPressメディアライブラリからIDを取得
                    media_id = self._get_media_id_by_url(image_url)
                    if media_id:
                        logger.info(f"📸 URLから画像IDを取得: ID {media_id}")
                        return media_id
            
            logger.debug("記事内に画像が見つかりませんでした")
            return None
            
        except Exception as e:
            logger.warning(f"画像ID抽出中にエラー: {e}")
            return None
    
    def _get_media_id_by_url(self, image_url: str) -> Optional[int]:
        """
        画像URLからWordPressメディアIDを取得
        
        Args:
            image_url: 画像のURL
            
        Returns:
            メディアID、見つからない場合はNone
        """
        try:
            # URLからファイル名を抽出
            filename = os.path.basename(image_url)
            
            # WordPressメディアライブラリを検索
            response = requests.get(
                urljoin(self.api_url, 'media'),
                headers=self.headers,
                params={'search': filename, 'per_page': 1},
                timeout=10
            )
            
            if response.status_code == 200:
                media_list = response.json()
                if media_list and len(media_list) > 0:
                    return media_list[0]['id']
            
            return None
            
        except Exception as e:
            logger.debug(f"メディアID取得エラー: {e}")
            return None
    
    def test_connection(self) -> bool:
        """WordPress接続テスト"""
        try:
            response = requests.get(urljoin(self.api_url, 'posts'), headers=self.headers, params={'per_page': 1}, timeout=10)
            if response.status_code == 200:
                logger.info("WordPress接続テスト成功")
                return True
            else:
                logger.error(f"WordPress接続テスト失敗: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"WordPress接続テスト中にエラー: {str(e)}")
            return False
    
    def publish_article(self, article_file_path: str, status: str = 'draft') -> Optional[Dict[str, Any]]:
        """
        記事ファイルをWordPressに投稿
        """
        try:
            with open(article_file_path, 'r', encoding='utf-8') as f:
                article_content = f.read()
            title, clean_content = self.clean_article_content(article_content)
            if title == "AI技術最新情報":
                title = self._extract_title_from_filename(article_file_path)
            post_info = self.create_post(title, clean_content, status)
            if post_info:
                logger.info(f"記事投稿成功: {article_file_path} -> WordPress ID: {post_info['id']}, タイトル: '{title}'")
            return post_info
        except Exception as e:
            logger.error(f"記事投稿中にエラー: {article_file_path} - {str(e)}")
            return None

if __name__ == "__main__":
    import logging
    logging.basicConfig(level=logging.INFO)
    print("WordPress Publisher テスト")
    print("環境変数を設定してください:")
    print("WORDPRESS_URL=https://yoursite.com")
    print("WORDPRESS_USERNAME=your_username")
    print("WORDPRESS_APP_PASSWORD=your_app_password")
    print("AMAZON_PARTNER_TAG=your_tag-22")
    try:
        publisher = WordPressPublisher()
        if publisher.test_connection():
            print("✅ WordPress接続成功")
            sample_markdown = '''
# テスト記事

これはテストです。

## おすすめAI関連ツール紹介

### **ツール1**
すごいツールです。
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール1)

### **ツール2**
もっとすごいツールです。
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール2&other_param=123)

### **ツール3**
タグ付きのツールです。
[Amazonで見る](https://www.amazon.co.jp/s?k=ツール3&tag=already-22)
'''
            print("\n--- アフィリエイトリンク変換テスト ---")
            converted_markdown = publisher.add_affiliate_links_to_markdown(sample_markdown)
            print(converted_markdown)
            
        else:
            print("❌ WordPress接続失敗")
    except ValueError as e:
        print(f"⚠️ 設定エラー: {e}")
    except Exception as e:
        print(f"❌ エラー: {e}")

