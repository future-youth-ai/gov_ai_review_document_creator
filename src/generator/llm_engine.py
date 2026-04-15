"""LLM engine - calls OpenAI/Anthropic API to generate content."""

import time


class LLMError(Exception):
    """LLM generation error."""
    pass


class LLMEngine:
    """Calls LLM API to generate bid document content."""

    def __init__(self, provider_config: dict, gen_params: dict, provider: str = None):
        self.api_key = provider_config["api_key"]
        self.base_url = provider_config["base_url"]
        self.model = provider_config["model"]
        self.temperature = gen_params["temperature"]
        self.max_tokens = gen_params["max_tokens"]
        self.timeout = gen_params["timeout"]
        self.max_attempts = gen_params["max_attempts"]
        self.backoff = gen_params["backoff"]
        self.provider = provider or "openai"

    def generate(self, prompt: str) -> str:
        """Generate content from prompt with retry logic."""
        last_error = None
        for attempt in range(self.max_attempts):
            try:
                if self.provider == "anthropic":
                    return self._call_anthropic(prompt)
                else:
                    return self._call_openai(prompt)
            except Exception as e:
                last_error = e
                if attempt < self.max_attempts - 1:
                    wait_time = self.backoff ** (attempt + 1)
                    print(f"LLM API call failed (attempt {attempt+1}/{self.max_attempts}): {e}")
                    print(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
        raise LLMError(f"LLM API call failed after {self.max_attempts} attempts: {last_error}")

    def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic (Claude) API."""
        from anthropic import Anthropic

        client = Anthropic(api_key=self.api_key, base_url=self.base_url)
        response = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system="你是一个专业的政府采购标书生成专家。",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API."""
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=self.temperature,
            max_tokens=self.max_tokens,
        )
        return response.choices[0].message.content
