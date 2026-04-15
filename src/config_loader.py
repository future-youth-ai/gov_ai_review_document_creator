"""LLM API configuration loader with environment variable expansion."""

import os
import re
import yaml


class ConfigError(Exception):
    """Configuration loading error."""
    pass


class ConfigLoader:
    """Loads and parses llm_api.yaml configuration."""

    def __init__(self, config_path: str):
        self.config_path = config_path

    def load(self) -> dict:
        """Load configuration from YAML file."""
        if not os.path.exists(self.config_path):
            raise ConfigError(f"Config file not found: {self.config_path}")

        with open(self.config_path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        # Expand environment variables in api_key fields
        self._expand_env_vars(raw)

        # Validate required fields
        self._validate(raw)

        return raw

    def _expand_env_vars(self, config: dict):
        """Recursively expand ${ENV_VAR} references in string values."""
        for key, value in config.items():
            if isinstance(value, dict):
                self._expand_env_vars(value)
            elif isinstance(value, str):
                match = re.match(r"^\$\{(\w+)\}$", value)
                if match:
                    env_var = match.group(1)
                    env_value = os.environ.get(env_var, "")
                    if not env_value:
                        print(f"Warning: Environment variable {env_var} is not set")
                    config[key] = env_value

    def _validate(self, config: dict):
        """Validate required configuration fields."""
        required = ["providers", "active_provider", "active_model", "generation"]
        for field in required:
            if field not in config:
                raise ConfigError(f"Missing required config field: {field}")

        provider = config["active_provider"]
        if provider not in config["providers"]:
            raise ConfigError(f"Active provider '{provider}' not found in providers")

        gen = config["generation"]
        for gen_field in ["temperature", "max_tokens", "timeout", "retry"]:
            if gen_field not in gen:
                raise ConfigError(f"Missing generation field: {gen_field}")

    def get_provider_config(self, config: dict, provider_name: str) -> dict:
        """Get resolved configuration for a specific provider."""
        if provider_name not in config["providers"]:
            raise ConfigError(f"Provider '{provider_name}' not found")

        provider = config["providers"][provider_name]
        model_key = config.get("active_model", "default")
        model = provider.get("models", {}).get(model_key, provider.get("models", {}).get("default", ""))

        return {
            "api_key": provider["api_key"],
            "base_url": provider["base_url"],
            "model": model,
        }

    def get_generation_params(self, config: dict) -> dict:
        """Get generation parameters."""
        gen = config["generation"]
        return {
            "temperature": gen["temperature"],
            "max_tokens": gen["max_tokens"],
            "timeout": gen["timeout"],
            "max_attempts": gen["retry"]["max_attempts"],
            "backoff": gen["retry"]["backoff"],
        }
