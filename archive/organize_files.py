#!/usr/bin/env python3
"""
ファイル整理スクリプト

ルートディレクトリのテストファイルとドキュメントをarchiveフォルダに移動します。
"""

import os
import shutil
from pathlib import Path

# 移動するファイルのリスト
files_to_archive = [
    # テストファイル
    "test_affiliate_diversity_20251001.py",
    "test_affiliate_section_links.py",
    "test_amazon_link_generation.py",
    "test_article_content_verification.py",
    "test_article_generator_integration.py",
    "test_article_params.py",
    "test_blog_type_flow_integration.py",
    "test_claude_api.py",
    "test_claude_blog_type.py",
    "test_claude_model.py",
    "test_diagram_generation.py",
    "test_diagram_to_wordpress.py",
    "test_e2e_blog_type_demonstration.py",
    "test_e2e_inline_links.py",
    "test_error_cases_inline_links.py",
    "test_final_tone_verification.py",
    "test_final_verification.py",
    "test_friendly_ai_prompt.py",
    "test_full_article.py",
    "test_full_flow_with_affiliate_links.py",
    "test_gemini_article_generation.py",
    "test_gemini_blog_type.py",
    "test_gemini_product_recommendation.py",
    "test_github_collection.py",
    "test_gui_inline_links_integration.py",
    "test_image_upload_implementation.py",
    "test_improved_collection.py",
    "test_inline_link_application.py",
    "test_inline_product_linker_50_brands.py",
    "test_inline_product_linker_logicool.py",
    "test_mcp_enhanced_claude.py",
    "test_metadata_integration.py",
    "test_metadata_optimizer.py",
    "test_mid_article_affiliate.py",
    "test_model_info_integration.py",
    "test_task4_comprehensive_verification.py",
    "test_upload_image_method.py",
    "test_wordpress_image_upload.py",
    
    # 実装レポート
    "AFFILIATE_LINK_IN_PROMPT_IMPLEMENTATION.md",
    "BLOG_TYPE_OPTIMIZATION_COMPLETE.md",
    "IMPLEMENTATION_COMPLETE_FINAL_REPORT.md",
    "INLINE_PRODUCT_LINKER_TEST_SUMMARY.md",
    "METADATA_OPTIMIZATION_COMPLETE.md",
    "RAW_CODE_FIX_IMPLEMENTATION_COMPLETE.md",
    "WORDPRESS_METADATA_OPTIMIZER_IMPLEMENTATION.md",
    
    # タスク完了レポート
    "TASK_2_IMPLEMENTATION_SUMMARY.md",
    "TASK_2.1_IMPLEMENTATION_SUMMARY.md",
    "TASK_3_IMPLEMENTATION_SUMMARY.md",
    "TASK_4_IMPLEMENTATION_SUMMARY.md",
    "TASK_4_VERIFICATION_SUMMARY.md",
    "TASK_5_IMPLEMENTATION_SUMMARY.md",
    "TASK_6_IMPLEMENTATION_SUMMARY.md",
    "TASK_7_IMPLEMENTATION_SUMMARY.md",
    "TASK_10_IMPLEMENTATION_SUMMARY.md",
    "TASK_COMPLETION_VERIFICATION.md",
    
    # その他のドキュメント
    "DIAGRAM_FEATURE.md",
    "ENV_VAR_AND_MODEL_FIX.md",
    "FACT_CHECK_VS_GOOGLE_SEARCH.md",
    "gui_affiliate_overview.md",
    "GUI_HELP_FEATURE_SUMMARY.md",
    "MID_ARTICLE_AFFILIATE.md",
    "october_2025_updates.md",
    "Platform_Expansion_Proposal.md",
    "PROMPT_UNIFICATION_AND_INLINE_FIX.md",
    "TITLE_PARSING_FIX_SUMMARY.md",
    
    # 一時ファイル・データファイル
    "analyze_github_collection.py",
    "article_ai_gemini_20251006_192922.md",
    "article_gaming_gemini_20251006_193034.md",
    "check_claude_models.py",
    "check_tkinter.py",
    "gemini_product_recommendation_20250930_150501.json",
    "gemini_product_recommendation_20250930_150827.json",
    "github_collection_detailed_analysis.json",
    "github_collection_results.json",
    "improved_collection_results.json",
    "improved_github_collector.py",
    "list_gemini_models.py",
    "mcp_enhanced_article_20250930_132517.json",
    "mcp_enhanced_article_20250930_133032.json",
    "mcp_enhanced_article_20250930_133236.json",
    "product_history.json",
    "save_test_article.py",
    "set_claude_api_key.py",
    "wp_post_ai_gemini_20251006_192922.json",
    "wp_post_gaming_gemini_20251006_193034.json",
]

def main():
    """ファイルを整理"""
    root_dir = Path(".")
    archive_dir = Path("archive")
    
    # archiveディレクトリが存在することを確認
    archive_dir.mkdir(exist_ok=True)
    
    moved_count = 0
    not_found_count = 0
    
    print("ファイル整理を開始します...")
    print(f"移動先: {archive_dir.absolute()}")
    print()
    
    for filename in files_to_archive:
        source = root_dir / filename
        destination = archive_dir / filename
        
        if source.exists():
            try:
                shutil.move(str(source), str(destination))
                print(f"✅ 移動: {filename}")
                moved_count += 1
            except Exception as e:
                print(f"❌ エラー: {filename} - {e}")
        else:
            not_found_count += 1
    
    print()
    print("="*80)
    print(f"完了: {moved_count}個のファイルを移動しました")
    if not_found_count > 0:
        print(f"スキップ: {not_found_count}個のファイルが見つかりませんでした")
    print("="*80)
    
    # ルートディレクトリに残るべき重要なファイルを表示
    print()
    print("ルートディレクトリに残る重要なファイル:")
    important_files = [
        "README.md",
        "requirements.txt",
        ".env",
        ".env.example",
        "run_multi_source_wordpress_flow.py",
        "start_aigene_gui.bat",
        "start_monitoring_dashboard.bat",
        "ARTICLE_GENERATION_FLOW_DIAGRAM.md",
        "AIgene_Complete_GUI_Flow_Specifications.md",
        "AIgene_Complete_GUI_User_Guide.md",
    ]
    
    for filename in important_files:
        if (root_dir / filename).exists():
            print(f"  ✅ {filename}")
        else:
            print(f"  ⚠️ {filename} (見つかりません)")

if __name__ == "__main__":
    main()
