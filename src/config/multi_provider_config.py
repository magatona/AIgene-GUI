#!/usr/bin/env python3
"""
Multi-Provider Configuration System

Extends the existing configuration system to support multiple AI providers
(Gemini, GPT-5, Claude Sonnet 4) with unified configuration management.
"""

import os
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

@dataclass
class ProviderConfig:
    """Individual AI provider configuration"""
    name: str
    api_key: str
    primary_model: str
    fallback_models: List[str]
    cost_per_1k_tokens: Dict[str, float]
    max_tokens: int
    temperature: float
    timeout: int
    enabled: bool = True
    
    def validate(self) -> bool:
        """Validate provider configuration"""
        if not self.api_key or self.api_key == f'your_{self.name.lower()}_api_key_here':
            return False
        if not self.primary_model:
            return False
        if not self.cost_per_1k_tokens:
            return False
        return True
    
    def get_cost_for_model(self, model_name: str) -> float:
        """Get cost per 1k tokens for specific model"""
        return self.cost_per_1k_tokens.get(model_name, 0.0)

@dataclass
class GCPConfig:
    """Google Cloud Platform settings for services like Vertex AI"""
    project_id: Optional[str]
    location: str

@dataclass
class MultiProviderConfig:
    """Multi-provider configuration container"""
    gemini: ProviderConfig
    gpt5: ProviderConfig
    claude4: ProviderConfig
    default_provider: str
    fallback_enabled: bool = True
    cost_optimization: bool = True
    
    def get_provider(self, provider_name: str) -> Optional[ProviderConfig]:
        """Get provider configuration by name"""
        providers = {
            'gemini': self.gemini,
            'gpt5': self.gpt5,
            'claude4': self.claude4
        }
        return providers.get(provider_name.lower())
    
    def get_enabled_providers(self) -> List[str]:
        """Get list of enabled provider names"""
        enabled = []
        for name, provider in [('gemini', self.gemini), ('gpt5', self.gpt5), ('claude4', self.claude4)]:
            if provider.enabled and provider.validate():
                enabled.append(name)
        return enabled
    
    def get_fallback_chain(self, primary_provider: str) -> List[str]:
        """Get fallback chain for a primary provider"""
        fallback_chains = {
            'gpt5': ['gpt-4o', 'claude-3-5-sonnet', 'gemini-2.5-pro'],
            'claude4': ['claude-3-5-sonnet', 'gpt-4o', 'gemini-2.5-pro'],
            'gemini': ['claude-3-5-sonnet', 'gpt-4o']
        }
        return fallback_chains.get(primary_provider, [])

class MultiProviderSystemConfig:
    """Extended system configuration with multi-provider support"""
    
    def __init__(self, genre: str = "ai_news"):
        """Initialize multi-provider configuration"""
        self.genre = genre
        
        # Initialize base configuration (existing functionality)
        self._init_base_config()

        # Initialize GCP configuration
        self.gcp = GCPConfig(
            project_id=os.getenv('GCP_PROJECT_ID'),
            location=os.getenv('GCP_LOCATION', 'us-central1')
        )
        
        # Initialize multi-provider configuration
        self._init_provider_configs()
        
        # Initialize provider-specific settings
        self._init_provider_settings()
    
    def _init_base_config(self):
        """Initialize base configuration (from existing config.py)"""
        # Import existing config directly to avoid circular imports
        import importlib.util
        import os
        
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config.py')
        if os.path.exists(config_path):
            try:
                spec = importlib.util.spec_from_file_location("config", config_path)
                config_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(config_module)
                SystemConfig = config_module.SystemConfig
                base_config = SystemConfig(self.genre)
            except Exception as e:
                logger.warning(f"Failed to load original config: {e}")
                base_config = self._create_minimal_base_config()
        else:
            # Fallback: create minimal config if original doesn't exist
            base_config = self._create_minimal_base_config()
        
        # Copy all existing configuration
        self.wordpress = base_config.wordpress
        self.quality = base_config.quality
        self.retry = base_config.retry
        self.cost = base_config.cost
        self.schedule = base_config.schedule
        self.articles_dir = base_config.articles_dir
        self.metrics_dir = base_config.metrics_dir
        self.log_level = base_config.log_level
        self.ai_content_focus = base_config.ai_content_focus
        self.ai_technical_level = base_config.ai_technical_level
        self.ai_categories_enabled = base_config.ai_categories_enabled
        self.enable_technical_diagrams = base_config.enable_technical_diagrams
        self.diagram_style = base_config.diagram_style
        self.diagram_count = base_config.diagram_count
        self.use_integrated_prompts = base_config.use_integrated_prompts
        self.enable_plantuml_diagrams = base_config.enable_plantuml_diagrams
        self.plantuml_diagram_types = base_config.plantuml_diagram_types
        self.plantuml_theme = base_config.plantuml_theme
        self.enable_mermaid_diagrams = base_config.enable_mermaid_diagrams
        self.mermaid_diagram_types = base_config.mermaid_diagram_types
        self.mermaid_style = base_config.mermaid_style
        self.system_prompt = base_config.system_prompt
        
        # Keep reference to base config for template access
        self._base_config = base_config
    
    def _create_minimal_base_config(self):
        """Create minimal base configuration when original config is not available"""
        from dataclasses import dataclass
        
        @dataclass
        class MinimalConfig:
            wordpress = None
            quality = type('Quality', (), {
                'min_length': 1000,
                'min_paragraphs': 3,
                'min_headings': 1,
                'relevance_threshold': 0.4
            })()
            retry = type('Retry', (), {
                'max_retries': 3,
                'base_delay': 2.0,
                'max_delay': 60.0,
                'exponential_base': 2.0,
                'jitter': True
            })()
            cost = type('Cost', (), {
                'flash_cost_per_1k_tokens': 0.000075,
                'pro_cost_per_1k_tokens': 0.00125,
                'openai_gpt5_cost_per_1k_tokens': 0.005,
                'monthly_budget': 50.0
            })()
            schedule = type('Schedule', (), {
                'interval_minutes': 30,
                'single_mode': False
            })()
            articles_dir = "articles"
            metrics_dir = "metrics"
            log_level = "INFO"
            ai_content_focus = True
            ai_technical_level = "intermediate"
            ai_categories_enabled = ['ml', 'genai', 'nlp', 'cv', 'tools']
            enable_technical_diagrams = True
            diagram_style = "genspark"
            diagram_count = 3
            use_integrated_prompts = False
            enable_plantuml_diagrams = False
            plantuml_diagram_types = ['sequence', 'component', 'class']
            plantuml_theme = "plain"
            enable_mermaid_diagrams = True
            mermaid_diagram_types = ['flowchart', 'mindmap', 'journey']
            mermaid_style = "colorful"
            system_prompt = "You are an AI assistant specialized in creating technical content."
            
            def get_prompt_template(self, template_name):
                return "Create an article about {query} with at least {min_length} characters."
        
        return MinimalConfig()
    
    def _init_provider_configs(self):
        """Initialize individual provider configurations"""
        
        # Gemini Provider Configuration
        self.gemini_config = ProviderConfig(
            name="gemini",
            api_key=os.getenv('GEMINI_API_KEY', ''),
            primary_model="gemini-2.5-pro",
            fallback_models=["gemini-2.0-flash-exp"],
            cost_per_1k_tokens={
                "gemini-2.5-pro": float(os.getenv('GEMINI_PRO_COST_PER_1K', '0.00125')),
                "gemini-2.0-flash-exp": float(os.getenv('GEMINI_FLASH_COST_PER_1K', '0.000075'))
            },
            max_tokens=int(os.getenv('GEMINI_MAX_TOKENS', '8192')),
            temperature=float(os.getenv('GEMINI_TEMPERATURE', '0.3')),
            timeout=int(os.getenv('GEMINI_TIMEOUT', '60')),
            enabled=os.getenv('GEMINI_ENABLED', 'true').lower() == 'true'
        )
        
        # GPT-5 Provider Configuration
        self.gpt5_config = ProviderConfig(
            name="gpt5",
            api_key=os.getenv('GPT5_API_KEY', os.getenv('OPENAI_API_KEY', '')),
            primary_model="gpt-5",  # GPT-5モデルを使用
            fallback_models=["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
            cost_per_1k_tokens={
                "gpt-5": float(os.getenv('GPT5_COST_PER_1K', '0.005')),  # GPT-5の推定コスト
                "gpt-4o": float(os.getenv('GPT4O_COST_PER_1K', '0.003')),
                "gpt-4o-mini": float(os.getenv('GPT4O_MINI_COST_PER_1K', '0.0001')),
                "gpt-4-turbo": float(os.getenv('GPT4_TURBO_COST_PER_1K', '0.001'))
            },
            max_tokens=int(os.getenv('GPT5_MAX_TOKENS', '8192')),  # GPT-5の推定最大トークン数
            temperature=float(os.getenv('GPT5_TEMPERATURE', '0.3')),
            timeout=int(os.getenv('GPT5_TIMEOUT', '60')),
            enabled=os.getenv('GPT5_ENABLED', 'true').lower() == 'true'
        )
        
        # Claude Sonnet 4 Provider Configuration
        self.claude4_config = ProviderConfig(
            name="claude4",
            api_key=os.getenv('CLAUDE4_API_KEY', os.getenv('CLAUDE_API_KEY', '')),
            primary_model="claude-sonnet-4-5-20250929",  # Updated to the new Claude Sonnet 4 model
            fallback_models=["claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022", "claude-3-haiku-20240307"],
            cost_per_1k_tokens={
                "claude-sonnet-4-5-20250929": float(os.getenv('CLAUDE4_COST_PER_1K', '0.003')),
                "claude-3-5-sonnet-20241022": float(os.getenv('CLAUDE35_COST_PER_1K', '0.003')),
                "claude-3-haiku-20240307": float(os.getenv('CLAUDE3_HAIKU_COST_PER_1K', '0.0005'))
            },
            max_tokens=int(os.getenv('CLAUDE4_MAX_TOKENS', '4096')),
            temperature=float(os.getenv('CLAUDE4_TEMPERATURE', '0.3')),
            timeout=int(os.getenv('CLAUDE4_TIMEOUT', '60')),
            enabled=os.getenv('CLAUDE4_ENABLED', 'true').lower() == 'true'
        )
        
        # Multi-Provider Configuration
        self.multi_provider = MultiProviderConfig(
            gemini=self.gemini_config,
            gpt5=self.gpt5_config,
            claude4=self.claude4_config,
            default_provider=os.getenv('DEFAULT_AI_PROVIDER', 'gemini'),
            fallback_enabled=os.getenv('FALLBACK_ENABLED', 'true').lower() == 'true',
            cost_optimization=os.getenv('COST_OPTIMIZATION', 'true').lower() == 'true'
        )
    
    def _init_provider_settings(self):
        """Initialize provider-specific settings"""
        
        # Provider selection preferences
        self.auto_provider_selection = os.getenv('AUTO_PROVIDER_SELECTION', 'false').lower() == 'true'
        self.cost_threshold_switch = float(os.getenv('COST_THRESHOLD_SWITCH', '0.01'))  # Switch provider if cost difference > $0.01
        
        # Provider-specific prompt templates
        self.provider_prompt_templates = {
            'gemini': 'search_grounding',
            'gpt5': 'openai_web_search', 
            'claude4': 'quality_focused'
        }
        
        # Provider-specific features
        self.provider_features = {
            'gemini': {
                'search_grounding': True,
                'multimodal': True,
                'code_generation': True
            },
            'gpt5': {
                'web_search': True,
                'multimodal': True,
                'code_generation': True,
                'advanced_reasoning': True
            },
            'claude4': {
                'advanced_reasoning': True,
                'long_context': True,
                'code_generation': True,
                'technical_writing': True
            }
        }
        
        # Metrics and monitoring
        self.provider_metrics_enabled = os.getenv('PROVIDER_METRICS_ENABLED', 'true').lower() == 'true'
        self.provider_comparison_enabled = os.getenv('PROVIDER_COMPARISON_ENABLED', 'true').lower() == 'true'
    
    def validate(self) -> Dict[str, Any]:
        """Validate multi-provider configuration"""
        validation_results = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'provider_status': {}
        }
        
        # Validate base configuration
        try:
            self._base_config.validate()
        except Exception as e:
            validation_results['valid'] = False
            validation_results['errors'].append(f"Base configuration error: {e}")
        
        # Validate each provider
        for provider_name, provider_config in [
            ('gemini', self.gemini_config),
            ('gpt5', self.gpt5_config),
            ('claude4', self.claude4_config)
        ]:
            is_valid = provider_config.validate()
            validation_results['provider_status'][provider_name] = {
                'valid': is_valid,
                'enabled': provider_config.enabled,
                'has_api_key': bool(provider_config.api_key and 
                                  provider_config.api_key != f'your_{provider_name}_api_key_here')
            }
            
            if provider_config.enabled and not is_valid:
                validation_results['warnings'].append(
                    f"{provider_name} is enabled but not properly configured"
                )
        
        # Check if at least one provider is available
        enabled_providers = self.multi_provider.get_enabled_providers()
        if not enabled_providers:
            validation_results['valid'] = False
            validation_results['errors'].append("No AI providers are properly configured and enabled")
        
        # Validate default provider
        if self.multi_provider.default_provider not in enabled_providers:
            validation_results['warnings'].append(
                f"Default provider '{self.multi_provider.default_provider}' is not available. "
                f"Available providers: {enabled_providers}"
            )
            if enabled_providers:
                self.multi_provider.default_provider = enabled_providers[0]
                validation_results['warnings'].append(
                    f"Switched default provider to '{self.multi_provider.default_provider}'"
                )
        
        return validation_results
    
    def get_provider_config(self, provider_name: str) -> Optional[ProviderConfig]:
        """Get configuration for specific provider"""
        return self.multi_provider.get_provider(provider_name)
    
    def get_optimal_provider(self, 
                           task_type: str = "article_generation",
                           cost_priority: bool = False) -> str:
        """Get optimal provider based on task type and preferences"""
        
        enabled_providers = self.multi_provider.get_enabled_providers()
        if not enabled_providers:
            raise ValueError("No AI providers are available")
        
        # If cost optimization is disabled, use default provider
        if not self.multi_provider.cost_optimization and not cost_priority:
            default = self.multi_provider.default_provider
            return default if default in enabled_providers else enabled_providers[0]
        
        # Task-specific provider recommendations
        task_preferences = {
            'article_generation': ['claude4', 'gpt5', 'gemini'],
            'metadata_generation': ['gpt5', 'claude4', 'gemini'],
            'diagram_generation': ['claude4', 'gemini', 'gpt5'],
            'trend_analysis': ['gpt5', 'claude4', 'gemini']
        }
        
        preferred_order = task_preferences.get(task_type, ['gemini', 'gpt5', 'claude4'])
        
        # Return first available provider from preferred order
        for provider in preferred_order:
            if provider in enabled_providers:
                return provider
        
        # Fallback to any available provider
        return enabled_providers[0]
    
    def get_prompt_template(self, template_name: str, provider_name: str = None) -> str:
        """Get prompt template, optionally provider-specific"""
        if provider_name:
            # Use provider-specific template if available
            provider_template = self.provider_prompt_templates.get(provider_name, template_name)
            return self._base_config.get_prompt_template(provider_template)
        
        return self._base_config.get_prompt_template(template_name)
    
    def get_provider_features(self, provider_name: str) -> Dict[str, Any]:
        """Get features available for specific provider"""
        return self.provider_features.get(provider_name, {})
    
    def get_cost_estimate(self, 
                         provider_name: str, 
                         model_name: str, 
                         token_count: int) -> float:
        """Get cost estimate for provider and model"""
        provider_config = self.get_provider_config(provider_name)
        if not provider_config:
            return 0.0
        
        cost_per_1k = provider_config.get_cost_for_model(model_name)
        return (token_count / 1000) * cost_per_1k
    
    def get_configuration_summary(self) -> Dict[str, Any]:
        """Get summary of current configuration"""
        enabled_providers = self.multi_provider.get_enabled_providers()
        
        return {
            'default_provider': self.multi_provider.default_provider,
            'enabled_providers': enabled_providers,
            'fallback_enabled': self.multi_provider.fallback_enabled,
            'cost_optimization': self.multi_provider.cost_optimization,
            'auto_provider_selection': self.auto_provider_selection,
            'provider_features': {
                provider: self.get_provider_features(provider) 
                for provider in enabled_providers
            },
            'validation_status': self.validate()
        }

# Global multi-provider configuration instance (lazy initialization)
multi_config = None

def get_multi_config():
    """Get or create multi-provider configuration instance"""
    global multi_config
    if multi_config is None:
        multi_config = MultiProviderSystemConfig()
    return multi_config

if __name__ == "__main__":
    # Test multi-provider configuration
    print("🔧 Multi-Provider Configuration Test")
    print("=" * 50)
    
    # Validate configuration
    validation = multi_config.validate()
    print(f"Configuration Valid: {'✅' if validation['valid'] else '❌'}")
    
    if validation['errors']:
        print("\n❌ Errors:")
        for error in validation['errors']:
            print(f"  - {error}")
    
    if validation['warnings']:
        print("\n⚠️ Warnings:")
        for warning in validation['warnings']:
            print(f"  - {warning}")
    
    # Show provider status
    print("\n🤖 Provider Status:")
    for provider, status in validation['provider_status'].items():
        status_icon = "✅" if status['valid'] and status['enabled'] else "❌"
        print(f"  {status_icon} {provider.upper()}: "
              f"Valid={status['valid']}, "
              f"Enabled={status['enabled']}, "
              f"API Key={'✅' if status['has_api_key'] else '❌'}")
    
    # Show configuration summary
    print("\n📊 Configuration Summary:")
    summary = multi_config.get_configuration_summary()
    print(f"  Default Provider: {summary['default_provider']}")
    print(f"  Enabled Providers: {', '.join(summary['enabled_providers'])}")
    print(f"  Fallback Enabled: {summary['fallback_enabled']}")
    print(f"  Cost Optimization: {summary['cost_optimization']}")
    
    # Test optimal provider selection
    print("\n🎯 Optimal Provider Selection:")
    for task in ['article_generation', 'metadata_generation', 'diagram_generation']:
        try:
            optimal = multi_config.get_optimal_provider(task)
            print(f"  {task}: {optimal}")
        except Exception as e:
            print(f"  {task}: Error - {e}")