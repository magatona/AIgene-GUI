"""
Configuration module for AIgene multi-provider system.

Provides unified configuration management for multiple AI providers
while maintaining backward compatibility with existing single-provider setup.
"""

# Dynamically import from the sibling config.py file to resolve naming conflict
import importlib.util
import os
import sys

try:
    # Path to the sibling config.py file
    _config_py_path = os.path.join(os.path.dirname(__file__), '..', 'config.py')

    # Load the module
    _spec = importlib.util.spec_from_file_location("config_file", _config_py_path)
    _config_module = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_config_module)

    # Import the necessary classes from the loaded module
    WordPressConfig = _config_module.WordPressConfig
    WordPressMetadata = _config_module.WordPressMetadata
except (FileNotFoundError, AttributeError) as e:
    print(f"Could not load WordPress config classes from src/config.py: {e}")
    # Define dummy classes to avoid crashing
    from dataclasses import dataclass
    from typing import Optional, List
    @dataclass
    class WordPressConfig:
        url: Optional[str] = None
        username: Optional[str] = None
        password: Optional[str] = None
        post_status: str = 'draft'
        blog_type: str = 'ai'
    
    @dataclass
    class WordPressMetadata:
        title: str = ""
        slug: str = ""
        excerpt: str = ""
        tags: List[str] = lambda: []
        categories: List[str] = lambda: []
        meta_description: str = ""


from .multi_provider_config import (
    ProviderConfig,
    MultiProviderConfig, 
    MultiProviderSystemConfig,
    get_multi_config
)

# Backward compatibility - expose the multi-provider config as default
def get_config():
    """Get the multi-provider configuration instance"""
    return get_multi_config()

# For immediate access (lazy loaded)
config = None

def initialize_config(genre: str = "ai_news"):
    """Initialize configuration with specific genre"""
    global config
    config = MultiProviderSystemConfig(genre)
    return config

def get_provider_config(provider_name: str):
    """Get configuration for specific provider"""
    if config is None:
        initialize_config()
    return config.get_provider_config(provider_name)

def validate_configuration():
    """Validate current configuration"""
    if config is None:
        initialize_config()
    return config.validate()

def get_optimal_provider(task_type: str = "article_generation", cost_priority: bool = False):
    """Get optimal provider for specific task"""
    if config is None:
        initialize_config()
    return config.get_optimal_provider(task_type, cost_priority)

__all__ = [
    'WordPressConfig',
    'WordPressMetadata',
    'ProviderConfig',
    'MultiProviderConfig',
    'MultiProviderSystemConfig',
    'get_multi_config',
    'get_config',
    'initialize_config',
    'get_provider_config',
    'validate_configuration',
    'get_optimal_provider',
    'config'
]