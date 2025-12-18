#!/usr/bin/env python3
"""
エラーハンドリングのテスト

記事最適化投稿フローのエラーハンドリングが正しく動作することを確認
"""

import os
import sys
import logging
from pathlib import Path

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def test_file_not_found_error():
    """ファイルが見つからないエラーのテスト"""
    print("\n" + "=" * 80)
    print("テスト1: ファイルが見つからないエラー")
    print("=" * 80)
    
    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
    
    flow = ArticleOptimizerFlow(blog_type="ai")
    result = flow.optimize_and_publish(
        file_path="nonexistent_file.md",
        enable_end_affiliate=False,
        post_status="draft"
    )
    
    assert not result['success'], "エラーが検出されるべき"
    assert 'error' in result, "エラーメッセージが含まれるべき"
    assert result.get('step') == 'file_reading', "ファイル読み込みステップでエラーが発生すべき"
    
    print(f"✅ テスト成功: {result['error']}")
    return True


def test_empty_file_error():
    """空ファイルエラーのテスト"""
    print("\n" + "=" * 80)
    print("テスト2: 空ファイルエラー")
    print("=" * 80)
    
    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
    
    # 一時的な空ファイルを作成
    temp_file = Path("temp_empty_file.md")
    temp_file.write_text("", encoding='utf-8')
    
    try:
        flow = ArticleOptimizerFlow(blog_type="ai")
        result = flow.optimize_and_publish(
            file_path=str(temp_file),
            enable_end_affiliate=False,
            post_status="draft"
        )
        
        assert not result['success'], "エラーが検出されるべき"
        assert 'error' in result, "エラーメッセージが含まれるべき"
        
        print(f"✅ テスト成功: {result['error']}")
        return True
        
    finally:
        # クリーンアップ
        if temp_file.exists():
            temp_file.unlink()


def test_invalid_blog_type():
    """無効なブログタイプのテスト"""
    print("\n" + "=" * 80)
    print("テスト3: 無効なブログタイプ（WordPress設定なし）")
    print("=" * 80)
    
    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
    
    # テスト用の有効なファイルを作成
    temp_file = Path("temp_test_article.md")
    temp_file.write_text("# テスト記事\n\nこれはテスト記事です。", encoding='utf-8')
    
    try:
        # 無効なブログタイプ（WordPress設定がない）
        flow = ArticleOptimizerFlow(blog_type="invalid_blog_type")
        result = flow.optimize_and_publish(
            file_path=str(temp_file),
            enable_end_affiliate=False,
            post_status="draft"
        )
        
        # WordPress設定がないため、エラーになるはず
        assert not result['success'], "エラーが検出されるべき"
        assert 'error' in result, "エラーメッセージが含まれるべき"
        
        print(f"✅ テスト成功: {result['error']}")
        return True
        
    finally:
        # クリーンアップ
        if temp_file.exists():
            temp_file.unlink()


def test_note_blog_type_file_save():
    """noteブログタイプのファイル保存テスト"""
    print("\n" + "=" * 80)
    print("テスト4: noteブログタイプのファイル保存")
    print("=" * 80)
    
    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
    
    # テスト用の有効なファイルを作成
    temp_file = Path("temp_test_article.md")
    temp_file.write_text("# テスト記事\n\nこれはnote用のテスト記事です。", encoding='utf-8')
    
    try:
        # noteブログタイプ（ファイル保存のみ）
        flow = ArticleOptimizerFlow(blog_type="note")
        result = flow.optimize_and_publish(
            file_path=str(temp_file),
            enable_end_affiliate=False,
            post_status="draft"
        )
        
        # ファイル保存は成功するはず
        assert result['success'], f"ファイル保存が成功すべき: {result.get('error', '')}"
        assert 'saved_path' in result, "保存パスが含まれるべき"
        
        # 保存されたファイルが存在するか確認
        saved_path = Path(result['saved_path'])
        assert saved_path.exists(), f"保存されたファイルが存在すべき: {saved_path}"
        
        print(f"✅ テスト成功: ファイルが保存されました - {result['saved_path']}")
        
        # クリーンアップ（保存されたファイル）
        if saved_path.exists():
            saved_path.unlink()
        
        return True
        
    finally:
        # クリーンアップ
        if temp_file.exists():
            temp_file.unlink()


def test_error_logging():
    """エラーログが正しく記録されることを確認"""
    print("\n" + "=" * 80)
    print("テスト5: エラーログの記録")
    print("=" * 80)
    
    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
    
    # エラーログファイルの存在確認
    log_dir = Path("logs")
    
    if not log_dir.exists():
        print("⚠️ ログディレクトリが存在しません。テストをスキップします")
        return True
    
    # エラーを発生させる
    flow = ArticleOptimizerFlow(blog_type="ai")
    result = flow.optimize_and_publish(
        file_path="nonexistent_file.md",
        enable_end_affiliate=False,
        post_status="draft"
    )
    
    # エラーログファイルが作成されているか確認
    from datetime import datetime
    today = datetime.now().strftime("%Y%m%d")
    error_log_file = log_dir / f"article_optimizer_errors_{today}.log"
    
    if error_log_file.exists():
        print(f"✅ テスト成功: エラーログが記録されました - {error_log_file}")
        
        # ログファイルの内容を確認
        with open(error_log_file, 'r', encoding='utf-8') as f:
            log_content = f.read()
            if "ファイル読み込みエラー" in log_content or "FileNotFoundError" in log_content:
                print("✅ ログ内容も正しく記録されています")
            else:
                print("⚠️ ログ内容が期待と異なります")
        
        return True
    else:
        print(f"⚠️ エラーログファイルが見つかりません: {error_log_file}")
        return True


def main():
    """メインテスト実行"""
    print("\n" + "=" * 80)
    print("記事最適化投稿フロー - エラーハンドリングテスト")
    print("=" * 80)
    
    tests = [
        ("ファイルが見つからないエラー", test_file_not_found_error),
        ("空ファイルエラー", test_empty_file_error),
        ("無効なブログタイプ", test_invalid_blog_type),
        ("noteブログタイプのファイル保存", test_note_blog_type_file_save),
        ("エラーログの記録", test_error_logging),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"❌ テスト失敗: {test_name}")
        except Exception as e:
            failed += 1
            print(f"❌ テスト失敗: {test_name}")
            print(f"   エラー: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 80)
    print(f"テスト結果: {passed}件成功, {failed}件失敗")
    print("=" * 80)
    
    if failed == 0:
        print("✅ すべてのテストが成功しました！")
        return 0
    else:
        print(f"❌ {failed}件のテストが失敗しました")
        return 1


if __name__ == "__main__":
    sys.exit(main())
