import os
import logging
import json
from typing import Optional, List, Dict, Any, Union
import requests
from requests_oauthlib import OAuth1

logger = logging.getLogger(__name__)

class SNSPublisher:
    """SNS（Twitter/Xなど）への自動投稿を管理するクラス"""

    def __init__(self, dry_run: bool = False):
        """
        初期化

        Args:
            dry_run: Trueの場合、実際のAPI呼び出しを行わずログ出力のみ行う
        """
        self.dry_run = dry_run

        # Twitter API Credentials
        self.consumer_key = os.getenv("TWITTER_API_KEY")
        self.consumer_secret = os.getenv("TWITTER_API_SECRET")
        self.access_token = os.getenv("TWITTER_ACCESS_TOKEN")
        self.access_token_secret = os.getenv("TWITTER_ACCESS_TOKEN_SECRET")

        self.api_v2_url = "https://api.twitter.com/2/tweets"
        self.upload_url = "https://upload.twitter.com/1.1/media/upload.json"

        # 認証オブジェクトの作成
        if all([self.consumer_key, self.consumer_secret, self.access_token, self.access_token_secret]):
            self.auth = OAuth1(
                self.consumer_key,
                self.consumer_secret,
                self.access_token,
                self.access_token_secret
            )
            self.is_configured = True
        else:
            if not self.dry_run:
                logger.warning("Twitter API credentials are missing. SNS publishing will be disabled or limited.")
            self.auth = None
            self.is_configured = False

    def post_text(self, text: str) -> bool:
        """
        テキストのみを投稿する（Twitter v2 API）

        Args:
            text: 投稿するテキスト

        Returns:
            成功した場合True
        """
        if self.dry_run:
            logger.info(f"[DRY RUN] SNS Post: {text}")
            return True

        if not self.is_configured:
            logger.error("Cannot post to SNS: API credentials missing.")
            return False

        payload = {"text": text}

        try:
            response = requests.post(
                self.api_v2_url,
                auth=self.auth,
                json=payload,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 201:
                data = response.json()
                logger.info(f"✅ SNS Posted successfully. ID: {data['data']['id']}")
                return True
            else:
                logger.error(f"❌ SNS Post failed: {response.status_code} {response.text}")
                return False

        except Exception as e:
            logger.error(f"SNS Post error: {e}")
            return False

    def post_with_media(self, text: str, media_paths: List[str]) -> bool:
        """
        画像付きで投稿する
        Note: v2 APIで画像付き投稿をするには、まずv1.1 APIで画像をアップロードし、media_idを取得する必要がある。

        Args:
            text: 投稿テキスト
            media_paths: 画像ファイルのパスのリスト（最大4枚）

        Returns:
            成功した場合True
        """
        if self.dry_run:
            logger.info(f"[DRY RUN] SNS Post with Media ({len(media_paths)} files): {text}")
            return True

        if not self.is_configured:
            logger.error("Cannot post to SNS: API credentials missing.")
            return False

        if not media_paths:
            return self.post_text(text)

        media_ids = []

        # 画像アップロード (v1.1)
        for path in media_paths[:4]: # Twitter limit is 4 images
            media_id = self._upload_media(path)
            if media_id:
                media_ids.append(media_id)

        if not media_ids:
            logger.warning("No media could be uploaded. Posting text only.")
            return self.post_text(text)

        # ツイート投稿 (v2)
        payload = {
            "text": text,
            "media": {
                "media_ids": media_ids
            }
        }

        try:
            response = requests.post(
                self.api_v2_url,
                auth=self.auth,
                json=payload,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 201:
                data = response.json()
                logger.info(f"✅ SNS Posted with media successfully. ID: {data['data']['id']}")
                return True
            else:
                logger.error(f"❌ SNS Post with media failed: {response.status_code} {response.text}")
                return False

        except Exception as e:
            logger.error(f"SNS Post with media error: {e}")
            return False

    def _upload_media(self, file_path: str) -> Optional[str]:
        """
        画像をアップロードしてmedia_idを取得する (v1.1 API)
        """
        if not os.path.exists(file_path):
            logger.error(f"Media file not found: {file_path}")
            return None

        try:
            with open(file_path, 'rb') as f:
                files = {'media': f}
                response = requests.post(
                    self.upload_url,
                    auth=self.auth,
                    files=files
                )

            if response.status_code in (200, 201):
                media_id = response.json()['media_id_string']
                logger.debug(f"Media uploaded: {media_id}")
                return media_id
            else:
                logger.error(f"Media upload failed: {response.status_code} {response.text}")
                return None

        except Exception as e:
            logger.error(f"Media upload error: {e}")
            return None
