    #!/usr/bin/env python3
"""
AI画像生成システム

記事内容に基づいて自動的にAI画像を生成し、WordPressに最適化して挿入します。
"""

import os
import logging
import requests
import base64
from typing import List, Dict, Any, Optional
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class AIImageGenerator:
    """AI画像生成クラス"""
    
    def __init__(self):
        """初期化"""
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY環境変数が設定されていません")
        
        genai.configure(api_key=self.gemini_api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
        # 画像生成API設定（複数のサービスに対応）
        self.image_services = {
            'gemini': {
                'api_key': os.getenv('GEMINI_API_KEY'),
                'model': 'gemini-2.5-flash-image-preview'
            },
            'stability': {
                'api_key': os.getenv('STABILITY_API_KEY'),
                'url': 'https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image'
            },
            'openai': {
                'api_key': os.getenv('OPENAI_API_KEY'),
                'url': 'https://api.openai.com/v1/images/generations'
            }
        }
        
        # 利用可能なサービスを確認（Gemini優先）
        available_services = []
        service_priority = ['gemini', 'openai', 'stability']
        preferred_service = os.getenv('IMAGE_GENERATION_SERVICE', '').strip().lower()

        for service in service_priority:
            if service in self.image_services:
                config = self.image_services[service]
                api_key = config.get('api_key')
                if api_key and api_key not in {'', 'your_stability_api_key_here'}:
                    available_services.append(service)

        if preferred_service and preferred_service not in available_services:
            logger.warning("Requested image service '%s' is unavailable. Available: %s", preferred_service, available_services)
            preferred_service = ''

        if preferred_service:
            self.default_service = preferred_service
            logger.info("AI image service (preferred): %s", self.default_service)
        elif available_services:
            self.default_service = available_services[0]
            logger.info("AI image service: %s", self.default_service)
        else:
            logger.warning('AI image generation API key not configured. Image feature disabled.')
            self.default_service = None

        
        for service in service_priority:
            if service in self.image_services:
                config = self.image_services[service]
                if config['api_key'] and config['api_key'] != 'your_stability_api_key_here':
                    available_services.append(service)
        
        if not available_services:
            logger.warning("AI画像生成APIキーが設定されていません。画像生成機能は無効化されます。")
            self.default_service = None
        else:
            self.default_service = available_services[0]
            logger.info(f"AI画像生成サービス: {self.default_service}")
        
    def generate_image_prompts(self, article_title: str, article_content: str, num_images: int = 3) -> List[Dict[str, str]]:
        """記事内容からAI画像生成用のプロンプトを生成（改良版 - 記事内容に基づく具体的なプロンプト）"""
        try:
            # 記事の主要な見出しとキーワードを抽出
            sections = self._extract_key_sections(article_content)
            keywords = self._extract_keywords(article_title, article_content)
            
            # より詳細な記事内容を使用（最大5000文字）
            content_sample = article_content[:5000]
            
            prompt = f"""
あなたは記事内容に基づいて、具体的で魅力的な画像プロンプトを作成する専門家です。

記事タイトル: {article_title}

主要なキーワード: {', '.join(keywords[:10])}

記事の主要セクション:
{sections}

記事内容（抜粋）:
{content_sample}

上記の記事内容に基づいて、{num_images}個の具体的な画像プロンプトを作成してください。

【重要な指示】
1. 記事の具体的な内容やテーマを反映した画像プロンプトを作成
2. 汎用的な「技術革新」「未来」などではなく、記事で扱っている具体的な対象を描写
3. キャラクター名、製品名、具体的なシーンなど、記事の固有名詞を活用
4. プロンプトは英語で、シンプルかつ具体的に（50-80文字程度）
5. 各画像は記事の異なる部分を視覚化すること
6. **ポケモンキャラクターが登場する場合は、必ず "Pokemon" または具体的なポケモン名を英語プロンプトに含めること**
   例: "Pikachu", "Charizard", "Lapras", "Pokemon battle scene" など

出力形式:
1. タイトル: [記事内容に基づく具体的な画像タイトル]
   プロンプト: [記事の具体的な内容を反映した英語プロンプト]
   説明: [この画像が記事のどの部分を表現しているか]

2. タイトル: [記事内容に基づく具体的な画像タイトル]
   プロンプト: [記事の具体的な内容を反映した英語プロンプト]
   説明: [この画像が記事のどの部分を表現しているか]

3. タイトル: [記事内容に基づく具体的な画像タイトル]
   プロンプト: [記事の具体的な内容を反映した英語プロンプト]
   説明: [この画像が記事のどの部分を表現しているか]

例（ゲームキャラクター対決記事の場合）:
タイトル: ピカチュウとソニックのスピード対決
プロンプト: Pikachu Pokemon and Sonic the Hedgehog racing at high speed, electric sparks, motion blur, dynamic action
説明: 記事のメインテーマであるスピードキャラクター同士の対決を視覚化。ポケモン名を明記。
"""
            
            response = self.model.generate_content(prompt)
            
            if not response or not response.text:
                logger.error("画像プロンプト生成に失敗しました")
                return self._get_fallback_prompts(article_title, article_content, num_images)
            
            # レスポンスを解析してプロンプトリストを作成
            prompts = self._parse_image_prompts(response.text)
            
            if len(prompts) < num_images:
                logger.warning(f"生成されたプロンプト数が不足: {len(prompts)}/{num_images}")
                prompts.extend(self._get_fallback_prompts(article_title, article_content, num_images - len(prompts)))
            
            return prompts[:num_images]
            
        except Exception as e:
            logger.error(f"画像プロンプト生成エラー: {e}")
            return self._get_fallback_prompts(article_title, article_content, num_images)
    
    def _extract_key_sections(self, article_content: str) -> str:
        """記事の主要セクションを抽出（改良版）"""
        lines = article_content.split('\n')
        sections = []
        
        for line in lines:
            line = line.strip()
            # ## または ### で始まる見出しを抽出
            if line.startswith('##'):
                section_title = line.replace('###', '').replace('##', '').strip()
                if section_title and len(section_title) > 3:
                    sections.append(f"- {section_title}")
        
        if not sections:
            # 見出しが見つからない場合は最初の段落を使用
            paragraphs = [p.strip() for p in article_content.split('\n\n') if p.strip() and len(p.strip()) > 50]
            if paragraphs:
                sections = [f"- {paragraphs[0][:100]}..."]
            else:
                sections = ["- 記事全体の内容"]
        
        return '\n'.join(sections[:10])  # 最大10セクション
    
    def _extract_keywords(self, title: str, content: str) -> List[str]:
        """記事からキーワードを抽出"""
        import re
        
        # タイトルと本文を結合
        text = f"{title} {content[:3000]}"
        
        # 日本語の単語を抽出（カタカナ、漢字、ひらがなの組み合わせ）
        japanese_words = re.findall(r'[ァ-ヴー]+|[一-龯ぁ-ん]+', text)
        
        # 英単語を抽出
        english_words = re.findall(r'\b[A-Za-z]{3,}\b', text)
        
        # 頻出単語をカウント
        from collections import Counter
        word_freq = Counter(japanese_words + english_words)
        
        # ストップワードを除外
        stop_words = {'です', 'ます', 'ある', 'いる', 'する', 'なる', 'れる', 'られる', 'この', 'その', 'あの', 'どの', 'こと', 'もの', 'ため', 'よう', 'など'}
        keywords = [word for word, count in word_freq.most_common(30) if word not in stop_words and len(word) > 1]
        
        return keywords[:15]
    
    def _analyze_article_sections(self, article_content: str) -> str:
        """記事の章構成を分析（後方互換性のため残す）"""
        return self._extract_key_sections(article_content)
    
    def _parse_image_prompts(self, response_text: str) -> List[Dict[str, str]]:
        """AIレスポンスから画像プロンプトを解析（改良版）"""
        prompts = []
        lines = response_text.split('\n')
        
        current_prompt = {}
        for line in lines:
            line = line.strip()
            if line.startswith('タイトル:') or line.startswith('1.') or line.startswith('2.') or line.startswith('3.'):
                if current_prompt and 'title' in current_prompt:
                    prompts.append(current_prompt)
                
                # タイトル抽出
                if 'タイトル:' in line:
                    title = line.split('タイトル:')[1].strip()
                else:
                    title = line.split('.', 1)[1].strip() if '.' in line else line.strip()
                
                current_prompt = {'title': title}
                
            elif line.startswith('章:'):
                if 'title' in current_prompt:
                    current_prompt['section'] = line.replace('章:', '').strip()
            elif line.startswith('プロンプト:'):
                if 'title' in current_prompt:
                    current_prompt['prompt'] = line.replace('プロンプト:', '').strip()
            elif line.startswith('説明:'):
                if 'title' in current_prompt:
                    current_prompt['description'] = line.replace('説明:', '').strip()
        
        if current_prompt and 'title' in current_prompt:
            prompts.append(current_prompt)
        
        # シンプルで効果的なプロンプトに最適化
        for prompt in prompts:
            if 'prompt' not in prompt or not prompt['prompt']:
                # シンプルで効果的なフォールバックプロンプト
                prompt['prompt'] = f"{prompt['title']}, professional"
            else:
                # 冗長なキーワードを削除し、シンプルに最適化
                clean_prompt = prompt['prompt']
                # 重複する品質キーワードを削除
                redundant_keywords = [
                    "high quality", "masterpiece", "detailed", "8k resolution", 
                    "perfect lighting", "cinematic composition", "photorealistic", 
                    "ultra detailed", "sharp focus", "professional photography",
                    "award-winning", "commercial-grade", "studio-quality"
                ]
                
                # 重複キーワードを削除
                for keyword in redundant_keywords:
                    if clean_prompt.lower().count(keyword.lower()) > 1:
                        # 最初の出現以外を削除
                        clean_prompt = clean_prompt.replace(f", {keyword}", "", clean_prompt.lower().count(keyword.lower()) - 1)
                
                # プロンプトを80文字以内に制限
                if len(clean_prompt) > 80:
                    # 長すぎる場合は要点のみ抽出
                    words = clean_prompt.split()
                    clean_prompt = ' '.join(words[:10])  # 最初の10単語のみ
                
                # 最小限の品質キーワードのみ追加
                if not any(keyword in clean_prompt.lower() for keyword in ['professional', 'high quality', 'detailed']):
                    if len(clean_prompt) < 70:  # 余裕がある場合のみ追加
                        clean_prompt += ", professional"
                
                prompt['prompt'] = clean_prompt
            
            if 'description' not in prompt:
                prompt['description'] = prompt['title']
            if 'section' not in prompt:
                prompt['section'] = '記事全体'
        
        return prompts
    
    def _get_fallback_prompts(self, article_title: str, article_content: str = "", num_images: int = 3) -> List[Dict[str, str]]:
        """フォールバック用のプロンプト（記事内容に基づく）"""
        # 記事タイトルとコンテンツから基本的なテーマを抽出
        title_lower = article_title.lower()
        content_lower = article_content.lower() if article_content else ""
        combined_text = f"{article_title} {article_content[:1000]}"
        
        base_quality = "professional, high quality"
        
        # キーワードベースでテーマを判定（優先順位順）
        
        # ゲーム・アニメ・バトル系
        if any(keyword in combined_text for keyword in ['vs', '対決', 'バトル', '戦い', 'キャラクター', 'アニメ', 'ゲーム', '能力']):
            theme_prompts = [
                {
                    'title': '異能力バトルシーン',
                    'prompt': f'epic anime battle scene, two powerful characters facing each other, dramatic lighting, energy effects, {base_quality}',
                    'description': '異能力を持つキャラクター同士の対決'
                },
                {
                    'title': 'キャラクター対決',
                    'prompt': f'anime characters confrontation, intense atmosphere, special abilities visualization, dynamic composition, {base_quality}',
                    'description': 'キャラクター同士の緊張感ある対峙'
                },
                {
                    'title': '能力の発動',
                    'prompt': f'anime character using special power, glowing effects, dramatic pose, action scene, {base_quality}',
                    'description': '特殊能力を発動する瞬間'
                }
            ]
        # AI・テクノロジー系
        elif 'ai' in title_lower or '人工知能' in article_title or 'ai' in content_lower:
            theme_prompts = [
                {
                    'title': 'AI技術の革新',
                    'prompt': f'futuristic AI neural network visualization, glowing data streams, holographic interface, modern tech laboratory, {base_quality}',
                    'description': 'AI技術の革新的な進歩を視覚化'
                },
                {
                    'title': 'スマートテクノロジー',
                    'prompt': f'sleek modern smartphone with AI hologram, minimalist design, soft blue lighting, tech innovation concept, {base_quality}',
                    'description': 'スマートデバイスとAIの融合'
                },
                {
                    'title': 'デジタル未来',
                    'prompt': f'digital transformation workspace, floating data visualizations, modern office environment, innovation atmosphere, {base_quality}',
                    'description': 'デジタル変革がもたらす未来'
                }
            ]
        # ライフスタイル・生活系
        elif any(keyword in combined_text for keyword in ['生活', 'お得', '節約', '便利', 'おすすめ', '商品']):
            theme_prompts = [
                {
                    'title': '快適な生活空間',
                    'prompt': f'modern comfortable living room, stylish interior design, natural lighting, cozy atmosphere, {base_quality}',
                    'description': '快適で洗練された生活空間'
                },
                {
                    'title': '便利な商品',
                    'prompt': f'useful lifestyle products on clean background, minimalist product photography, soft lighting, {base_quality}',
                    'description': '生活を便利にする商品'
                },
                {
                    'title': 'お得なショッピング',
                    'prompt': f'online shopping concept, smartphone with shopping app, happy customer, modern lifestyle, {base_quality}',
                    'description': 'お得なショッピング体験'
                }
            ]
        else:
            # シンプルで効果的な汎用プロンプト
            theme_prompts = [
                {
                    'title': '技術革新',
                    'prompt': f'modern technology concept, innovation visualization, {base_quality}',
                    'description': '最新技術の革新的な側面'
                },
                {
                    'title': '未来のライフスタイル',
                    'prompt': f'futuristic lifestyle, modern living space, advanced technology, {base_quality}',
                    'description': '技術が変える未来の生活'
                },
                {
                    'title': 'イノベーション',
                    'prompt': f'innovation concept, creative workspace, modern design, {base_quality}',
                    'description': 'イノベーションの創造的な表現'
                }
            ]
        
        return theme_prompts[:num_images]
    
    def generate_images(self, prompts: List[Dict[str, str]], service: str = None) -> List[Dict[str, Any]]:
        """AI画像を生成"""
        if not service:
            service = self.default_service
        
        if not service:
            logger.warning("AI画像生成サービスが利用できません")
            return []
        
        generated_images = []
        
        for i, prompt_data in enumerate(prompts):
            try:
                logger.info(f"AI画像生成中 ({i+1}/{len(prompts)}): {prompt_data['title']}")
                
                image_data = None
                
                # メインサービスで試行
                if service == 'gemini':
                    image_data = self._generate_with_gemini(prompt_data['prompt'])
                elif service == 'stability':
                    image_data = self._generate_with_stability(prompt_data['prompt'])
                elif service == 'openai':
                    image_data = self._generate_with_openai(prompt_data['prompt'])
                else:
                    logger.error(f"未対応の画像生成サービス: {service}")
                    continue
                
                # メインサービスが失敗した場合のフォールバック
                if not image_data and service != 'openai':
                    logger.warning(f"{service}での画像生成に失敗、OpenAIにフォールバック")
                    image_data = self._generate_with_openai(prompt_data['prompt'])
                
                if image_data:
                    generated_images.append({
                        'title': prompt_data['title'],
                        'description': prompt_data['description'],
                        'prompt': prompt_data['prompt'],
                        'image_data': image_data,
                        'filename': f"ai_generated_{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    })
                    logger.info(f"✅ 画像生成成功: {prompt_data['title']}")
                else:
                    logger.error(f"❌ 画像生成失敗: {prompt_data['title']}")
                    
            except Exception as e:
                logger.error(f"画像生成エラー ({prompt_data['title']}): {e}")
                continue
        
        logger.info(f"AI画像生成完了: {len(generated_images)}/{len(prompts)}個成功")
        return generated_images
    
    def _generate_with_stability(self, prompt: str) -> Optional[bytes]:
        """Stability AI で画像生成"""
        api_key = self.image_services['stability']['api_key']
        if not api_key:
            logger.error("STABILITY_API_KEY が設定されていません")
            return None
        
        try:
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'text_prompts': [{'text': prompt}],
                'cfg_scale': 8,        # より高い品質設定
                'height': 1024,        # より高解像度
                'width': 1024,         # より高解像度
                'samples': 1,
                'steps': 40,           # より詳細な生成
                'style_preset': 'photographic'  # フォトリアリスティック
            }
            
            response = requests.post(
                self.image_services['stability']['url'],
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'artifacts' in result and len(result['artifacts']) > 0:
                    image_base64 = result['artifacts'][0]['base64']
                    return base64.b64decode(image_base64)
            else:
                logger.error(f"Stability AI API エラー: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Stability AI 画像生成エラー: {e}")
        
        return None
    
    def _sanitize_prompt_for_openai(self, prompt: str) -> str:
        """OpenAI安全システム対応のプロンプト浄化"""
        # 問題となりやすいキーワードを安全な表現に置換
        replacements = {
            'ArtisticMind X': 'AI art transformation',
            'specific brand names': 'AI technology',
            'proprietary names': 'advanced AI system',
            'X': 'advanced',
            'Mind': 'intelligence'
        }
        
        sanitized = prompt
        for old, new in replacements.items():
            sanitized = sanitized.replace(old, new)
        
        # 安全性を高めるキーワードを追加
        safe_keywords = "digital art, creative technology, artistic transformation"
        if safe_keywords not in sanitized:
            sanitized = f"{sanitized}, {safe_keywords}"
        
        return sanitized
    
    def _generate_with_openai(self, prompt: str) -> Optional[bytes]:
        """OpenAI DALL-E で画像生成"""
        api_key = self.image_services['openai']['api_key']
        if not api_key:
            logger.error("OPENAI_API_KEY が設定されていません")
            return None
        
        try:
            # プロンプトを安全化
            safe_prompt = self._sanitize_prompt_for_openai(prompt)
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'dall-e-3',  # 最新のDALL-E 3を明示的に指定
                'prompt': safe_prompt,  # 安全化されたプロンプトを使用
                'n': 1,
                'size': '1024x1024',  # より高解像度に変更
                'quality': 'hd',      # HD品質を指定
                'response_format': 'b64_json'
            }
            
            response = requests.post(
                self.image_services['openai']['url'],
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'data' in result and len(result['data']) > 0:
                    image_base64 = result['data'][0]['b64_json']
                    return base64.b64decode(image_base64)
            else:
                logger.error(f"OpenAI API エラー: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"OpenAI 画像生成エラー: {e}")
        
        return None
    
    def _generate_with_gemini(self, prompt: str) -> Optional[bytes]:
        """Google Gemini 2.5 Flash Image Preview で画像生成"""
        api_key = self.image_services['gemini']['api_key']
        if not api_key:
            logger.error("GEMINI_API_KEY が設定されていません")
            return None
        
        try:
            from google import genai
            from google.genai import types
            import mimetypes
            
            # Gemini クライアント初期化
            client = genai.Client(api_key=api_key)
            model = self.image_services['gemini']['model']
            
            # 高品質な画像生成のためのプロンプト強化
            enhanced_prompt = f"{prompt}, highly detailed, professional quality, sharp focus, vibrant colors, cinematic lighting, 4k resolution"
            
            contents = [
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(text=enhanced_prompt),
                    ],
                ),
            ]
            
            generate_content_config = types.GenerateContentConfig(
                response_modalities=["IMAGE", "TEXT"],
            )
            
            # 画像生成実行
            for chunk in client.models.generate_content_stream(
                model=model,
                contents=contents,
                config=generate_content_config,
            ):
                if (chunk.candidates is None
                    or chunk.candidates[0].content is None
                    or chunk.candidates[0].content.parts is None):
                    continue
                
                # 画像データを取得
                if (chunk.candidates[0].content.parts[0].inline_data 
                    and chunk.candidates[0].content.parts[0].inline_data.data):
                    
                    inline_data = chunk.candidates[0].content.parts[0].inline_data
                    image_data = inline_data.data
                    
                    logger.info(f"Gemini画像生成成功: {inline_data.mime_type}")
                    return image_data
                else:
                    # テキスト応答がある場合はログに記録
                    if hasattr(chunk, 'text') and chunk.text:
                        logger.info(f"Gemini応答: {chunk.text}")
            
            logger.warning("Gemini画像生成: 画像データが見つかりませんでした")
            return None
            
        except ImportError:
            logger.error("google-genai ライブラリがインストールされていません: pip install google-genai")
            return None
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                logger.error(f"🚨 Gemini API制限に達しました: {e}")
                logger.info("💡 解決方法:")
                logger.info("   1. Google Cloud Console (https://console.cloud.google.com/) で有料プランを有効化")
                logger.info("   2. Billing account をプロジェクトにリンク")
                logger.info("   3. AI Studio (https://aistudio.google.com/) でクォータを確認")
                logger.info("   4. 有料プランでは1000+ requests/minute まで利用可能")
            elif "quota" in error_str.lower():
                logger.error(f"🚨 Gemini APIクォータ制限: {e}")
                logger.info("💡 有料プランでクォータを増加させてください")
            elif "403" in error_str:
                logger.error(f"🚨 Gemini API認証エラー: {e}")
                logger.info("💡 APIキーと権限を確認してください")
            else:
                logger.error(f"Gemini 画像生成エラー: {e}")
            return None
    
    def insert_images_into_content(self, content: str, images: List[Dict[str, Any]], wordpress_uploader=None) -> str:
        """生成された画像を記事コンテンツに挿入（WordPress Media Library対応版）
        
        Args:
            content: 記事コンテンツ
            images: 生成された画像のリスト
            wordpress_uploader: WordPressPublisherインスタンス（画像アップロード用）
        
        Returns:
            画像が挿入された記事コンテンツ
        """
        if not images:
            return content
        
        # 記事を段落に分割
        paragraphs = content.split('\n\n')
        
        # 画像挿入位置を計算（記事を均等に分割）
        insert_positions = []
        if len(paragraphs) > 3:
            step = len(paragraphs) // (len(images) + 1)
            for i in range(len(images)):
                pos = step * (i + 1)
                if pos < len(paragraphs):
                    insert_positions.append(pos)
        
        # WordPress uploaderが利用可能な場合は画像をアップロード
        if wordpress_uploader and hasattr(wordpress_uploader, 'upload_image'):
            logger.info("WordPress Media Libraryに画像をアップロード中...")
            
            for i, (pos, image) in enumerate(zip(insert_positions, images)):
                try:
                    # WordPressにアップロード
                    uploaded_url = wordpress_uploader.upload_image(
                        image['image_data'],
                        image['filename'],
                        image['description']
                    )
                    
                    if uploaded_url:
                        # URLで参照（Base64ではない）
                        image_markdown = f"""
![{image['description']}]({uploaded_url})
*{image['description']}*

"""
                        paragraphs.insert(pos + i, image_markdown)
                        logger.info(f"✅ 画像を挿入: {image['description']}")
                    else:
                        # アップロード失敗時はスキップ
                        logger.warning(f"⚠️ 画像アップロード失敗、スキップ: {image['filename']}")
                        continue
                        
                except Exception as e:
                    logger.error(f"画像アップロードエラー: {e}")
                    continue
            
            logger.info("✅ WordPress Media Libraryへの画像アップロード完了")
        else:
            # WordPress uploaderが利用できない場合はプレースホルダーを使用
            logger.warning("WordPress uploaderが利用できません。プレースホルダーを使用します。")
            
            for i, (pos, image) in enumerate(zip(insert_positions, images)):
                # プレースホルダーを挿入
                image_markdown = f"""
[画像: {image['description']}]

"""
                paragraphs.insert(pos + i, image_markdown)
                logger.info(f"画像プレースホルダーを挿入: {image['description']}")
        
        return '\n\n'.join(paragraphs)
