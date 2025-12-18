#!/usr/bin/env python3
"""
Claude APIキー設定スクリプト

環境変数にClaude APIキーを設定します。
"""

import os
import sys

def set_claude_api_key():
    """Claude APIキーを環境変数に設定"""
    print("Claude APIキー設定ツール")
    print("=" * 30)
    
    # 現在のAPIキーを表示（あれば）
    current_key = os.getenv('CLAUDE_API_KEY')
    if current_key:
        print(f"現在のAPIキー: {current_key[:8]}{'*' * (len(current_key) - 8) if len(current_key) > 8 else ''}")
    else:
        print("APIキーは現在設定されていません。")
    
    # 新しいAPIキーの入力
    new_key = input("\n新しいClaude APIキーを入力してください (空白で変更しない): ").strip()
    
    if not new_key:
        print("APIキーの変更をキャンセルしました。")
        return
    
    # 環境変数に設定
    os.environ['CLAUDE_API_KEY'] = new_key
    
    # .envファイルの更新を提案
    print("\nAPIキーを環境変数に設定しました。")
    update_env = input("プロジェクトの.envファイルも更新しますか？ (y/N): ").strip().lower()
    
    if update_env == 'y':
        env_path = os.path.join(os.path.dirname(__file__), '.env')
        try:
            # 既存の.envファイルを読み込み
            lines = []
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
            
            # CLAUDE_API_KEY行を更新または追加
            claude_line_found = False
            for i, line in enumerate(lines):
                if line.startswith('CLAUDE_API_KEY='):
                    lines[i] = f'CLAUDE_API_KEY={new_key}\n'
                    claude_line_found = True
                    break
            
            if not claude_line_found:
                lines.append(f'CLAUDE_API_KEY={new_key}\n')
            
            # .envファイルに書き込み
            with open(env_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            print(f".envファイルを更新しました: {env_path}")
        except Exception as e:
            print(f".envファイルの更新中にエラーが発生しました: {e}")
    
    print("\nAPIキーの設定が完了しました。")
    print("新しいClaudeモデルのテストを実行できます。")

if __name__ == "__main__":
    set_claude_api_key()