#!/usr/bin/env python3
"""
SNS自動営業・リサイクル投稿スクリプト

過去のWordPress記事をランダムに取得し、新しい切り口で紹介文を生成してSNSに投稿します。
これによりブログのインプレッションとCTRを最大化します。
"""

import os
import sys
import logging
import argparse
import random
import requests
import base64
from typing import Optional, Dict, List
from dotenv import load_dotenv
from bs4 import BeautifulSoup

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.publishers.sns_publisher import SNSPublisher
from src.marketing.marketing_assistant import MarketingAssistant

# 環境変数を読み込み
load_dotenv()

# ロガー設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SNSRecycleMarketer:
    def __init__(self, blog_type: str = 'ai', dry_run: bool = False):
        self.blog_type = blog_type
        self.dry_run = dry_run

        # WordPress設定
        self.wp_url = os.getenv('WORDPRESS_URL') or os.getenv('WP_URL')
        self.wp_username = os.getenv('WORDPRESS_USERNAME') or os.getenv('WP_USERNAME')
        self.wp_password = os.getenv('WORDPRESS_APP_PASSWORD') or os.getenv('WP_PASSWORD')

        if not all([self.wp_url, self.wp_username, self.wp_password]):
            logger.warning("WordPress credentials missing. Fetching posts might fail.")
            self.api_url = None
            self.headers = {}
        else:
            self.api_url = f"{self.wp_url.rstrip('/')}/wp-json/wp/v2/posts"

            # Auth Header
            credentials = f"{self.wp_username}:{self.wp_password}"
            token = base64.b64encode(credentials.encode()).decode()
            self.headers = {
                'Authorization': f'Basic {token}',
                'Content-Type': 'application/json'
            }

        # モジュール初期化
        self.sns_publisher = SNSPublisher(dry_run=dry_run)
        self.marketing_assistant = MarketingAssistant()

    def fetch_random_post(self) -> Optional[Dict]:
        """過去の記事をランダムに取得する"""
        if not self.api_url:
            logger.error("API URL is not configured.")
            return None

        try:
            # 最新100件からランダムに取得（ページネーションは考慮せずシンプルに）
            params = {
                'per_page': 50,
                'status': 'publish',
                'orderby': 'date', # ランダム性を持たせるため、日付順で取得してPython側でランダム選択
            }

            # カテゴリ指定があれば追加（未実装だが拡張性のため）

            response = requests.get(self.api_url, headers=self.headers, params=params, timeout=30)

            if response.status_code == 200:
                posts = response.json()
                if not posts:
                    logger.warning("記事が見つかりませんでした")
                    return None

                selected_post = random.choice(posts)
                logger.info(f"記事を選択しました: {selected_post['title']['rendered']}")
                return selected_post
            else:
                logger.error(f"記事取得失敗: {response.status_code} {response.text}")
                return None

        except Exception as e:
            logger.error(f"記事取得エラー: {e}")
            return None

    def clean_content(self, html_content: str) -> str:
        """HTMLからテキストを抽出"""
        soup = BeautifulSoup(html_content, 'html.parser')
        text = soup.get_text(separator="\n")
        # 長すぎる場合は切り詰める（AIの入力制限考慮）
        return text[:3000]

    def promote_post(self, post: Dict):
        """記事を宣伝する"""
        title = post['title']['rendered']
        link = post['link']
        content_html = post['content']['rendered']
        content_text = self.clean_content(content_html)

        logger.info(f"宣伝文を生成中... タイトル: {title}")

        # マーケティングアシスタントで新しい切り口を生成
        # price=0 としているが、有料記事ならカスタムフィールド等から取得するロジックが必要（今回は簡易化）
        try:
            marketing_result = self.marketing_assistant.generate_marketing_assistance(
                content=content_text,
                title=title,
                price=0,
                platform="twitter" # SNS向けに最適化
            )

            # Twitterコンテンツを取得
            twitter_content = next((c for c in marketing_result.social_media_content if c.platform == 'twitter'), None)

            if twitter_content:
                # 投稿文を構築
                # リサイクル投稿なので、「過去の人気記事」「再注目」などのニュアンスを入れたいが
                # MarketingAssistant側でそれを指示するのは難しいので、AI生成文をそのまま使う

                hashtags = " ".join(twitter_content.hashtags)
                post_text = f"{twitter_content.post_text}\n\n{hashtags}\n\n{link}"

                logger.info("投稿予定テキスト:\n" + "-"*20 + f"\n{post_text}\n" + "-"*20)

                # 投稿
                self.sns_publisher.post_text(post_text)

            else:
                logger.warning("Twitter用コンテンツ生成に失敗しました")

        except Exception as e:
            logger.error(f"プロモーション実行エラー: {e}")

    def run(self):
        """実行フロー"""
        logger.info("自動営業（リサイクル投稿）を開始します")
        post = self.fetch_random_post()
        if post:
            self.promote_post(post)
        else:
            logger.error("投稿対象の記事が取得できませんでした")

def main():
    parser = argparse.ArgumentParser(description='過去記事SNSリサイクル投稿ツール')
    parser.add_argument('--dry-run', action='store_true', help='実際の投稿を行わずログのみ出力')
    parser.add_argument('--blog-type', default='ai', help='ブログタイプ')

    args = parser.parse_args()

    marketer = SNSRecycleMarketer(blog_type=args.blog_type, dry_run=args.dry_run)
    marketer.run()

if __name__ == "__main__":
    main()
