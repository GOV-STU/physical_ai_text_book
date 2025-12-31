"""
Module for handling configuration management.
"""
import os
from typing import Dict, Any, Optional
import logging
from dotenv import load_dotenv
import yaml


class ConfigManager:
    """
    Handles environment variables and configuration settings.
    """

    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the configuration manager.

        Args:
            config_file: Optional path to a YAML config file
        """
        # Load environment variables from .env file
        load_dotenv()

        # Load configuration from file if provided
        self.config = self._load_config_from_file(config_file) if config_file else {}

        # Set up logging
        self.logger = logging.getLogger(__name__)

        # Load configuration from environment variables
        self._load_from_environment()

    def _load_config_from_file(self, config_file: str) -> Dict[str, Any]:
        """
        Load configuration from a YAML file.

        Args:
            config_file: Path to the configuration file

        Returns:
            Dictionary with configuration settings
        """
        try:
            with open(config_file, 'r') as f:
                return yaml.safe_load(f) or {}
        except FileNotFoundError:
            self.logger.warning(f"Config file {config_file} not found, using environment variables only")
            return {}
        except yaml.YAMLError as e:
            self.logger.error(f"Error parsing config file {config_file}: {str(e)}")
            return {}

    def _load_from_environment(self):
        """
        Load configuration from environment variables.
        """
        # Cohere configuration
        self.config['cohere'] = self.config.get('cohere', {})
        self.config['cohere']['api_key'] = (
            os.getenv('COHERE_API_KEY') or
            self.config['cohere'].get('api_key')
        )
        self.config['cohere']['model'] = (
            os.getenv('COHERE_MODEL', 'embed-multilingual-v2.0') or
            self.config['cohere'].get('model', 'embed-multilingual-v2.0')
        )

        # Qdrant configuration
        self.config['qdrant'] = self.config.get('qdrant', {})
        self.config['qdrant']['url'] = (
            os.getenv('QDRANT_URL') or
            self.config['qdrant'].get('url')
        )
        self.config['qdrant']['api_key'] = (
            os.getenv('QDRANT_API_KEY') or
            self.config['qdrant'].get('api_key')
        )
        self.config['qdrant']['collection_name'] = (
            os.getenv('QDRANT_COLLECTION_NAME', 'document_embeddings') or
            self.config['qdrant'].get('collection_name', 'document_embeddings')
        )

        # Processing configuration
        self.config['processing'] = self.config.get('processing', {})
        self.config['processing']['chunk_size'] = int(
            os.getenv('CHUNK_SIZE', '512') or
            str(self.config['processing'].get('chunk_size', 512))
        )
        self.config['processing']['chunk_overlap'] = int(
            os.getenv('CHUNK_OVERLAP', '50') or
            str(self.config['processing'].get('chunk_overlap', 50))
        )
        self.config['processing']['max_retries'] = int(
            os.getenv('MAX_RETRIES', '3') or
            str(self.config['processing'].get('max_retries', 3))
        )
        self.config['processing']['request_timeout'] = int(
            os.getenv('REQUEST_TIMEOUT', '30') or
            str(self.config['processing'].get('request_timeout', 30))
        )
        self.config['processing']['batch_size'] = int(
            os.getenv('BATCH_SIZE', '10') or
            str(self.config['processing'].get('batch_size', 10))
        )
        self.config['processing']['rate_limit_delay'] = float(
            os.getenv('RATE_LIMIT_DELAY', '1.0') or
            str(self.config['processing'].get('rate_limit_delay', 1.0))
        )

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key using dot notation (e.g., 'cohere.api_key')
            default: Default value if key is not found

        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """
        Set a configuration value using dot notation.

        Args:
            key: Configuration key using dot notation
            value: Value to set
        """
        keys = key.split('.')
        config = self.config

        for k in keys[:-1]:
            if k not in config or not isinstance(config[k], dict):
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    def validate(self) -> Dict[str, bool]:
        """
        Validate required configuration values.

        Returns:
            Dictionary with validation results for each required field
        """
        required_fields = {
            'cohere.api_key': self.get('cohere.api_key'),
            'qdrant.url': self.get('qdrant.url'),
            'qdrant.api_key': self.get('qdrant.api_key')
        }

        validation_results = {}
        for field, value in required_fields.items():
            validation_results[field] = bool(value and value.strip())

        return validation_results

    def get_all(self) -> Dict[str, Any]:
        """
        Get all configuration values.

        Returns:
            Dictionary with all configuration values
        """
        return self.config

    def update_from_dict(self, config_dict: Dict[str, Any]):
        """
        Update configuration from a dictionary.

        Args:
            config_dict: Dictionary with configuration values to update
        """
        def deep_update(target: Dict, source: Dict):
            for key, value in source.items():
                if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                    deep_update(target[key], value)
                else:
                    target[key] = value

        deep_update(self.config, config_dict)

    def get_cohere_config(self) -> Dict[str, Any]:
        """
        Get Cohere-specific configuration.

        Returns:
            Dictionary with Cohere configuration
        """
        return self.config.get('cohere', {})

    def get_qdrant_config(self) -> Dict[str, Any]:
        """
        Get Qdrant-specific configuration.

        Returns:
            Dictionary with Qdrant configuration
        """
        return self.config.get('qdrant', {})

    def get_processing_config(self) -> Dict[str, Any]:
        """
        Get processing-specific configuration.

        Returns:
            Dictionary with processing configuration
        """
        return self.config.get('processing', {})