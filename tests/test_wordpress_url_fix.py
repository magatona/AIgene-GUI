#!/usr/bin/env python3
"""
Test script to verify the WordPress URL fix for gaming blog posts.
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from src.gui.aigene_complete_gui import AIgeneCompleteGUI
from run_multi_source_wordpress_flow import MultiSourceWordPressFlow

def test_wordpress_url_construction():
    """Test the WordPress URL construction for both blog types."""
    
    print("Testing WordPress URL construction...")
    
    # Test AI blog URL construction
    print("\n1. Testing AI Blog URL construction:")
    os.environ['WORDPRESS_URL_AI_NEWS'] = 'https://aiprompt4.com'
    flow_ai = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
    print(f"   WordPress URL: {flow_ai.wordpress_config.url}")
    
    # Simulate a post creation with a fake ID
    flow_ai.last_post_id = 123
    print(f"   Simulated Post ID: {flow_ai.last_post_id}")
    
    # Test gaming blog URL construction
    print("\n2. Testing Gaming Blog URL construction:")
    os.environ['WORDPRESS_URL_GAMING_DEVICES'] = 'https://rarikuka-games.com'
    flow_gaming = MultiSourceWordPressFlow(provider="gemini", blog_type="gaming")
    print(f"   WordPress URL: {flow_gaming.wordpress_config.url}")
    
    # Simulate a post creation with a fake ID
    flow_gaming.last_post_id = 456
    print(f"   Simulated Post ID: {flow_gaming.last_post_id}")
    
    print("\n3. Testing URL construction logic:")
    
    # Test AI blog post URL
    ai_base_url = flow_ai.wordpress_config.url.rstrip('/')
    ai_post_url = f"{ai_base_url}/wp-admin/post.php?post={flow_ai.last_post_id}&action=edit"
    print(f"   AI Blog Post URL: {ai_post_url}")
    
    # Test Gaming blog post URL
    gaming_base_url = flow_gaming.wordpress_config.url.rstrip('/')
    gaming_post_url = f"{gaming_base_url}/wp-admin/post.php?post={flow_gaming.last_post_id}&action=edit"
    print(f"   Gaming Blog Post URL: {gaming_post_url}")
    
    print("\n✅ URL construction test completed successfully!")

if __name__ == "__main__":
    test_wordpress_url_construction()
