#!/usr/bin/env python3
"""
有料コンテンツGUI使用例

有料コンテンツ機能を含むGUIの使用方法を示すサンプルコード。
"""

import os
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def show_premium_content_gui_features():
    """有料コンテンツGUI機能の説明"""
    print("💎 有料コンテンツGUI機能ガイド")
    print("="*50)
    
    print("\n📋 基本的な使用手順:")
    print("1. 投稿先で「💎 有料コンテンツ」を選択")
    print("2. 配信先プラットフォーム（note/ココナラ/Brain）を選択")
    print("3. 記事トピックを入力")
    print("4. 「🚀 記事生成開始」をクリック")
    print("5. 生成完了後、右パネルで品質情報を確認")
    print("6. 「📈 マーケティング素材」で販売戦略を確認")
    
    print("\n🎯 有料コンテンツ専用機能:")
    print("✅ 品質評価システム（0-100点）")
    print("✅ 価格推奨システム（100-1000円）")
    print("✅ プラットフォーム別最適化")
    print("✅ マーケティング素材自動生成")
    print("✅ 競合分析・価格戦略")
    print("✅ SNS投稿コンテンツ生成")
    
    print("\n📊 品質評価の見方:")
    print("• 90-100点: 最高品質（1000円推奨）")
    print("• 80-89点: 高品質（700-900円推奨）")
    print("• 70-79点: 良品質（500-700円推奨）")
    print("• 60-69点: 標準品質（300-500円推奨）")
    print("• 60点未満: 改善推奨")
    
    print("\n💰 価格推奨システム:")
    print("• 文字数: 3000文字以上で高評価")
    print("• 独自性: 70%以上で高評価")
    print("• 実用性: 具体的な手順・事例で高評価")
    print("• 専門性: 深い知識・洞察で高評価")
    
    print("\n📱 プラットフォーム別最適化:")
    print("• note: Markdown形式、読みやすい構成")
    print("• ココナラ: サービス説明文、FAQ自動生成")
    print("• Brain: 章立て構造、有料部分区切り")
    
    print("\n📈 マーケティング素材:")
    print("• キャッチコピー（メイン・サブ）")
    print("• 価値提案・ベネフィット")
    print("• SNS投稿文（Twitter/Instagram/YouTube）")
    print("• ハッシュタグ・投稿時間推奨")
    print("• 競合分析・差別化戦略")
    
    print("\n📁 ファイル出力:")
    print("• メインコンテンツ（Markdown）")
    print("• プラットフォーム最適化版")
    print("• 詳細レポート（JSON）")
    print("• マーケティング素材一式")


def show_gui_integration_details():
    """GUI統合の詳細説明"""
    print("\n🔧 GUI統合の詳細")
    print("="*50)
    
    print("\n📋 新しいUI要素:")
    print("• 「💎 有料コンテンツ」投稿先オプション")
    print("• プラットフォーム選択ラジオボタン")
    print("• 品質情報表示パネル")
    print("• マーケティング素材ボタン")
    print("• 有料コンテンツフォルダボタン")
    
    print("\n⚙️ 自動設定:")
    print("• 有料コンテンツ選択時:")
    print("  - AI画像生成: OFF（テキスト重視）")
    print("  - HTML図解: ON（価値向上）")
    print("  - プラットフォーム選択UI: 表示")
    print("  - 品質情報パネル: 表示")
    
    print("\n📊 リアルタイム表示:")
    print("• 品質評価スコア")
    print("• 推奨価格")
    print("• 最適化スコア")
    print("• 生成進捗状況")
    
    print("\n🎯 マーケティング素材ビューア:")
    print("• タブ1: マーケティングコピー")
    print("• タブ2: SNS投稿コンテンツ")
    print("• タブ3: マーケティング戦略")
    print("• 各タブで詳細情報を表示")


def show_file_structure():
    """ファイル構造の説明"""
    print("\n📁 出力ファイル構造")
    print("="*50)
    
    print("\noutput/premium_content/")
    print("├── 20241014_225500_AIブログ記事作成術_有料コンテンツ.md")
    print("├── 20241014_225500_AIブログ記事作成術_詳細レポート.json")
    print("├── 20241014_225500_AIブログ記事作成術_note最適化.md")
    print("└── ...")
    
    print("\n📄 ファイル内容:")
    print("• メインコンテンツ: 販売用記事本文")
    print("• 詳細レポート: 品質・価格・マーケティング情報")
    print("• 最適化版: プラットフォーム別フォーマット")
    
    print("\n💡 活用方法:")
    print("1. メインコンテンツをプラットフォームにアップロード")
    print("2. 詳細レポートで価格・戦略を確認")
    print("3. マーケティング素材でプロモーション")
    print("4. 最適化版で各プラットフォームに最適化")


def show_troubleshooting():
    """トラブルシューティング"""
    print("\n🔧 トラブルシューティング")
    print("="*50)
    
    print("\n❓ よくある問題と解決方法:")
    
    print("\n1. 品質スコアが低い場合:")
    print("   • より具体的なトピックを選択")
    print("   • 専門性の高い内容を指定")
    print("   • 実用的な手順を含むテーマを選択")
    
    print("\n2. 価格推奨が低い場合:")
    print("   • 文字数を増やす（3000文字以上推奨）")
    print("   • 独自性を高める")
    print("   • より専門的な内容にする")
    
    print("\n3. マーケティング素材が表示されない:")
    print("   • 有料コンテンツ生成が完了しているか確認")
    print("   • エラーログを確認")
    print("   • 再生成を試す")
    
    print("\n4. ファイルが保存されない:")
    print("   • output/premium_content/フォルダの権限確認")
    print("   • ディスク容量を確認")
    print("   • ファイル名の文字制限を確認")
    
    print("\n5. プラットフォーム最適化が動作しない:")
    print("   • 選択したプラットフォームを確認")
    print("   • 最適化機能の実装状況を確認")
    print("   • ログでエラーメッセージを確認")


def main():
    """メイン関数"""
    print("🚀 有料コンテンツGUI使用例ガイド")
    print("="*60)
    
    # 各セクションを表示
    show_premium_content_gui_features()
    show_gui_integration_details()
    show_file_structure()
    show_troubleshooting()
    
    print("\n" + "="*60)
    print("🎉 有料コンテンツGUI機能の説明完了")
    print("\n💡 次のステップ:")
    print("1. python src/gui/aigene_complete_gui.py でGUIを起動")
    print("2. 「💎 有料コンテンツ」を選択して実際に試す")
    print("3. 生成された素材を使って販売開始")
    print("\n📖 詳細な使用方法は実際のGUIで確認してください。")


if __name__ == "__main__":
    main()