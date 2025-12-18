#!/usr/bin/env python3
"""
最も確実なWordPress投稿フロー

区切り文字形式 + WordPress投稿の組み合わせで、最も安定した記事生成・投稿を実現します。
"""

import os
import logging
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_reliable_flow():
    """最も確実な記事生成→WordPress投稿フロー"""
    print("🚀 最も確実なWordPress投稿フローテスト")
    
    # 1. 環境変数チェック
    required_vars = [
        'GEMINI_API_KEY',
        'WORDPRESS_URL',
        'WORDPRESS_USERNAME',
        'WORDPRESS_APP_PASSWORD'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    if missing_vars:
        print(f"❌ 必要な環境変数が不足: {missing_vars}")
        return False
    
    print("✅ 環境変数チェック完了")
    
    # 2. 区切り文字形式での記事生成（モック）
    print("\n📝 記事生成テスト（区切り文字形式）")
    
    # モック記事データ
    mock_article = {
        'title': 'AIが変える2025年のビジネス戦略',
        'slug': 'ai-business-strategy-2025',
        'meta_description': '2025年のAIトレンドとビジネスへの影響について詳しく解説します。最新技術と実践的な活用法を紹介。',
        'content': '''# AIが変える2025年のビジネス戦略

## はじめに

2025年、AI技術はビジネスの根幹を変えようとしています。この記事では、最新のAIトレンドとその実践的な活用法について詳しく解説します。

## AI技術の最新動向

### 1. 生成AI技術の進化

生成AI技術は2025年に入ってさらなる進化を遂げています。特に注目すべきは以下の点です：

- **マルチモーダル処理の向上**: テキスト、画像、音声を統合的に処理
- **リアルタイム処理の実現**: より高速で正確な応答
- **専門分野への特化**: 業界特化型AIの登場

### 2. ビジネスへの実践的活用

AIをビジネスに活用する際の重要なポイントを見ていきましょう。

#### カスタマーサービスの革新

AIチャットボットの進化により、24時間365日の高品質なカスタマーサポートが実現できます。

#### データ分析の自動化

大量のデータを瞬時に分析し、ビジネスインサイトを提供するAIツールが普及しています。

## 導入時の注意点

### セキュリティ対策

AI導入時には以下のセキュリティ対策が重要です：

1. データの暗号化
2. アクセス権限の管理
3. 定期的なセキュリティ監査

### コスト管理

AI導入には初期投資が必要ですが、長期的なROIを考慮した計画が重要です。

## 今後の展望

2025年以降、AIはさらに身近な存在となり、ビジネスの標準的なツールとして定着していくでしょう。

### 期待される変化

- **業務効率の大幅向上**: 単純作業の自動化
- **新しいビジネスモデル**: AI活用による新サービス創出
- **働き方の変革**: より創造的な業務への集中

## まとめ

AIが変える2025年のビジネス戦略について解説しました。重要なのは、技術の進歩に合わせて柔軟に対応し、自社のビジネスに最適なAI活用法を見つけることです。

今後もAI技術の動向を注視し、ビジネスへの実践的な活用を進めていきましょう。'''
    }
    
    print(f"✅ 記事生成完了:")
    print(f"   タイトル: {mock_article['title']}")
    print(f"   スラッグ: {mock_article['slug']}")
    print(f"   本文文字数: {len(mock_article['content']):,}文字")
    
    # 3. WordPress投稿テスト
    print("\n📤 WordPress投稿テスト")
    
    try:
        from src.publishers.wordpress_publisher import WordPressPublisher
        
        # WordPressパブリッシャーを初期化
        publisher = WordPressPublisher()
        
        # 投稿ステータスの設定
        post_status = os.getenv('WORDPRESS_POST_STATUS', 'draft')
        print(f"📝 投稿ステータス: {post_status}")
        
        # 下書きとして投稿
        print("📝 下書きとして投稿中...")
        draft_result = publisher.create_post(
            title=mock_article['title'],
            content=mock_article['content'],
            status='draft',  # 必ず下書きから開始
            use_ai_metadata=True
        )
        
        if draft_result:
            post_id = draft_result['id']
            post_link = draft_result.get('link', 'N/A')
            print(f"✅ 下書き投稿成功:")
            print(f"   WordPress ID: {post_id}")
            print(f"   リンク: {post_link}")
            
            # 即座に公開する場合のテスト
            if input("\n🔄 この記事を即座に公開しますか？ (y/N): ").lower() == 'y':
                print("📢 記事を公開中...")
                
                # 記事を公開状態に更新
                import requests
                import base64
                
                credentials = f"{publisher.wp_username}:{publisher.wp_password}"
                token = base64.b64encode(credentials.encode()).decode()
                headers = {
                    'Authorization': f'Basic {token}',
                    'Content-Type': 'application/json'
                }
                
                update_data = {'status': 'publish'}
                response = requests.post(
                    f"{publisher.api_url}posts/{post_id}",
                    json=update_data,
                    headers=headers,
                    timeout=30
                )
                
                if response.status_code == 200:
                    updated_post = response.json()
                    print(f"✅ 記事公開成功:")
                    print(f"   公開リンク: {updated_post.get('link', 'N/A')}")
                    return True
                else:
                    print(f"❌ 記事公開失敗: {response.status_code} - {response.text}")
                    return False
            else:
                print("ℹ️ 記事は下書きのまま保存されました")
                return True
        else:
            print("❌ 下書き投稿失敗")
            return False
            
    except Exception as e:
        print(f"❌ WordPress投稿エラー: {e}")
        return False

def test_status_options():
    """投稿ステータスオプションのテスト"""
    print("\n📋 投稿ステータスオプション")
    
    options = {
        'draft': '下書き（安全、後で確認可能）',
        'publish': '即座に公開（注意が必要）',
        'private': 'プライベート（管理者のみ閲覧可能）',
        'pending': 'レビュー待ち（承認が必要）'
    }
    
    print("利用可能な投稿ステータス:")
    for status, description in options.items():
        print(f"  {status}: {description}")
    
    current_status = os.getenv('WORDPRESS_POST_STATUS', 'draft')
    print(f"\n現在の設定: {current_status} ({options.get(current_status, '不明')})")
    
    print("\n💡 推奨設定:")
    print("  1. 安全重視: draft（下書き）→ 手動で公開")
    print("  2. 効率重視: publish（即座に公開）")
    print("  3. チーム運用: pending（レビュー後公開）")

def main():
    """メインテスト関数"""
    print("🎯 最も確実なWordPress投稿フロー")
    print("=" * 50)
    
    # 1. ステータスオプション説明
    test_status_options()
    
    # 2. 実際の投稿フローテスト
    success = test_reliable_flow()
    
    # 3. 結果とおすすめ設定
    print("\n🎯 結果とおすすめ設定")
    if success:
        print("✅ 投稿フローは正常に動作しています")
        print("\n💡 おすすめの運用方法:")
        print("  1. 【安全重視】WORDPRESS_POST_STATUS=draft")
        print("     → 下書き投稿 → 内容確認 → 手動公開")
        print("  2. 【効率重視】WORDPRESS_POST_STATUS=publish")
        print("     → 即座に公開（品質に自信がある場合）")
        print("  3. 【バランス重視】下書き投稿 → プログラムで即座に公開")
        print("     → 今回のテストで実装した方法")
    else:
        print("❌ 投稿フローに問題があります")
        print("設定を確認してください")

if __name__ == "__main__":
    main()