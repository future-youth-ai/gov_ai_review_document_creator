import os
import pytest
from src.config_loader import ConfigLoader, ConfigError

def test_load_config_from_file(tmp_path):
    config_file = tmp_path / "llm_api.yaml"
    config_file.write_text("""
providers:
  openai:
    api_key: "test-key-123"
    base_url: "https://api.openai.com/v1"
    models:
      default: "gpt-4o"
active_provider: "openai"
active_model: "default"
generation:
  temperature: 0.7
  max_tokens: 4000
  timeout: 60
  retry:
    max_attempts: 2
    backoff: 3
""")
    loader = ConfigLoader(str(config_file))
    config = loader.load()
    assert config["active_provider"] == "openai"
    assert config["active_model"] == "default"
    assert config["generation"]["temperature"] == 0.7
    assert config["generation"]["max_tokens"] == 4000

def test_env_variable_expansion(tmp_path, monkeypatch):
    config_file = tmp_path / "llm_api.yaml"
    config_file.write_text("""
providers:
  openai:
    api_key: "${MY_TEST_KEY}"
    base_url: "https://api.test.com"
    models:
      default: "test-model"
active_provider: "openai"
active_model: "default"
generation:
  temperature: 0.8
  max_tokens: 4000
  timeout: 60
  retry:
    max_attempts: 1
    backoff: 1
""")
    monkeypatch.setenv("MY_TEST_KEY", "secret-value")
    loader = ConfigLoader(str(config_file))
    config = loader.load()
    assert config["providers"]["openai"]["api_key"] == "secret-value"

def test_missing_config_file():
    with pytest.raises(ConfigError):
        loader = ConfigLoader("/nonexistent/path/config.yaml")
        loader.load()

def test_get_provider_config(tmp_path):
    config_file = tmp_path / "llm_api.yaml"
    config_file.write_text("""
providers:
  openai:
    api_key: "test-key"
    base_url: "https://api.openai.com/v1"
    models:
      default: "gpt-4o"
active_provider: "openai"
active_model: "default"
generation:
  temperature: 0.8
  max_tokens: 4000
  timeout: 60
  retry:
    max_attempts: 1
    backoff: 1
""")
    loader = ConfigLoader(str(config_file))
    config = loader.load()
    provider_config = loader.get_provider_config(config, "openai")
    assert provider_config["api_key"] == "test-key"
    assert provider_config["base_url"] == "https://api.openai.com/v1"
    assert provider_config["model"] == "gpt-4o"
