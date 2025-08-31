import unittest
from unittest.mock import Mock, patch
from src.models.llm_client import OpenAIClient, AnthropicClient


class TestLLMClients(unittest.TestCase):
    def setUp(self):
        self.openai_client = OpenAIClient("test_key", "gpt-3.5-turbo")
        self.anthropic_client = AnthropicClient("test_key", "claude-3-sonnet")
    
    def test_openai_client_init(self):
        self.assertEqual(self.openai_client.api_key, "test_key")
        self.assertEqual(self.openai_client.model, "gpt-3.5-turbo")
    
    def test_anthropic_client_init(self):
        self.assertEqual(self.anthropic_client.api_key, "test_key")
        self.assertEqual(self.anthropic_client.model, "claude-3-sonnet")


if __name__ == '__main__':
    unittest.main()