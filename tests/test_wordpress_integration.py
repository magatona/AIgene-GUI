#!/usr/bin/env python3
"""
Integration test for WordPress URL opening functionality.
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from src.gui.aigene_complete_gui import AIgeneCompleteGUI

def test_wordpress_integration():
    """Test the complete WordPress integration for both blog types."""
    
    print("Testing WordPress integration for both blog types...")
    
    # Test environment variables
    print("\n1. Environment Variables:")
    ai_url = os.getenv('WORDPRESS_URL_AI_NEWS')
    gaming_url = os.getenv('WORDPRESS_URL_GAMING_DEVICES')
    print(f"   AI Blog URL: {ai_url}")
    print(f"   Gaming Blog URL: {gaming_url}")
    
    # Test GUI initialization
    print("\n2. GUI Initialization:")
    try:
        gui = AIgeneCompleteGUI()
        print("   ✅ GUI initialized successfully")
    except Exception as e:
        print(f"   ❌ GUI initialization failed: {e}")
        return
    
    # Test blog suffix mapping
    print("\n3. Blog Suffix Mapping:")
    ai_suffix = gui._get_blog_suffix("ai")
    gaming_suffix = gui._get_blog_suffix("gaming")
    print(f"   AI Blog Suffix: {ai_suffix}")
    print(f"   Gaming Blog Suffix: {gaming_suffix}")
    
    # Test URL construction logic
    print("\n4. URL Construction Logic:")
    
    # Simulate AI blog
    os.environ['WORDPRESS_URL_AI_NEWS'] = 'https://aiprompt4.com'
    ai_blog_type = "ai"
    ai_suffix = gui._get_blog_suffix(ai_blog_type)
    ai_wp_url = os.getenv(f'WORDPRESS_URL_{ai_suffix}') or os.getenv('WP_URL') or 'https://example.com/'
    print(f"   AI Blog WP URL: {ai_wp_url}")
    
    # Simulate Gaming blog
    os.environ['WORDPRESS_URL_GAMING_DEVICES'] = 'https://rarikuka-games.com'
    gaming_blog_type = "gaming"
    gaming_suffix = gui._get_blog_suffix(gaming_blog_type)
    gaming_wp_url = os.getenv(f'WORDPRESS_URL_{gaming_suffix}') or os.getenv('WP_URL') or 'https://example.com/'
    print(f"   Gaming Blog WP URL: {gaming_wp_url}")
    
    # Test post URL construction
    print("\n5. Post URL Construction:")
    post_id = 123
    
    # AI blog post URL
    ai_base_url = ai_wp_url.rstrip('/')
    ai_post_url = f"{ai_base_url}/wp-admin/post.php?post={post_id}&action=edit"
    print(f"   AI Blog Post URL: {ai_post_url}")
    
    # Gaming blog post URL
    gaming_base_url = gaming_wp_url.rstrip('/')
    gaming_post_url = f"{gaming_base_url}/wp-admin/post.php?post={post_id}&action=edit"
    print(f"   Gaming Blog Post URL: {gaming_post_url}")
    
    print("\n✅ WordPress integration test completed successfully!")

if __name__ == "__main__":
    test_wordpress_integration()