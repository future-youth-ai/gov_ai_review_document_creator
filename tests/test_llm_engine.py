import pytest
from unittest.mock import patch, MagicMock
from src.generator.llm_engine import LLMEngine, LLMError


def test_llm_engine_init():
    provider_config = {
        "api_key": "test-key",
        "base_url": "https://api.test.com",
        "model": "test-model",
    }
    gen_params = {
        "temperature": 0.7,
        "max_tokens": 4000,
        "timeout": 60,
        "max_attempts": 2,
        "backoff": 3,
    }
    engine = LLMEngine(provider_config, gen_params)
    assert engine.model == "test-model"
    assert engine.temperature == 0.7

@patch("anthropic.Anthropic")
def test_generate_anthropic(mock_anthropic):
    mock_client = MagicMock()
    mock_anthropic.return_value = mock_client
    mock_response = MagicMock()
    mock_response.content[0].text = "# 测试内容\n\n这是生成的标书内容。"
    mock_client.messages.create.return_value = mock_response

    provider_config = {
        "api_key": "test-key",
        "base_url": "https://api.test.com",
        "model": "claude-sonnet-4-20250514",
    }
    gen_params = {
        "temperature": 0.7,
        "max_tokens": 4000,
        "timeout": 60,
        "max_attempts": 1,
        "backoff": 1,
    }
    engine = LLMEngine(provider_config, gen_params, provider="anthropic")
    result = engine.generate("测试prompt")
    assert "# 测试内容" in result
    mock_client.messages.create.assert_called_once()

@patch("openai.OpenAI")
def test_generate_openai(mock_openai):
    mock_client = MagicMock()
    mock_openai.return_value = mock_client
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "# 测试内容\n\n这是生成的标书内容。"
    mock_client.chat.completions.create.return_value = mock_response

    provider_config = {
        "api_key": "test-key",
        "base_url": "https://api.test.com",
        "model": "gpt-4o",
    }
    gen_params = {
        "temperature": 0.7,
        "max_tokens": 4000,
        "timeout": 60,
        "max_attempts": 1,
        "backoff": 1,
    }
    engine = LLMEngine(provider_config, gen_params, provider="openai")
    result = engine.generate("测试prompt")
    assert "# 测试内容" in result
    mock_client.chat.completions.create.assert_called_once()
