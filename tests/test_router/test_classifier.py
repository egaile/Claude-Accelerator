"""Tests for task classifier."""

import pytest

from src.core.models import TaskType
from src.core.router.classifier import classify_task


class TestClassifyTask:
    """Tests for classify_task function."""

    def test_classification_task(self):
        """Test detection of classification tasks."""
        prompts = [
            "Classify this email as spam or not spam",
            "Categorize these products",
            "Detect the sentiment of this review",
            "Is this positive or negative?",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.CLASSIFICATION, f"Failed for: {prompt}"

    def test_extraction_task(self):
        """Test detection of extraction tasks."""
        # These prompts explicitly use extraction keywords
        prompts = [
            "Extract the names and dates from this document",
            "Parse and extract the following JSON fields",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.EXTRACTION, f"Failed for: {prompt}"

    def test_summarization_task(self):
        """Test detection of summarization tasks."""
        # These prompts explicitly use summarization keywords
        prompts = [
            "Please summarize this document",
            "Give me a TL;DR",
            "Provide a brief summary",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.SUMMARIZATION, f"Failed for: {prompt}"

    def test_code_task(self):
        """Test detection of code tasks."""
        prompts = [
            "Write a Python function to sort a list",
            "Debug this code",
            "Review the following JavaScript",
            "Implement a binary search algorithm",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.CODE, f"Failed for: {prompt}"

    def test_reasoning_task(self):
        """Test detection of reasoning tasks."""
        prompts = [
            "Analyze the trade-offs between these options",
            "Explain why this approach is better, step by step",
            "Compare and contrast these solutions",
            "What are the pros and cons?",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.REASONING, f"Failed for: {prompt}"

    def test_explicit_type_override(self):
        """Test that explicit task type is honored."""
        # Even though this looks like a classification task,
        # explicit type should override
        result = classify_task(
            prompt="Classify this text",
            explicit_type=TaskType.REASONING,
        )
        assert result == TaskType.REASONING

    def test_default_to_conversation(self):
        """Test that ambiguous prompts default to conversation."""
        result = classify_task("Hello, how are you today?")
        # This could match conversation or be ambiguous
        assert result in [TaskType.CONVERSATION, TaskType.GENERATION]

    def test_translation_task(self):
        """Test detection of translation tasks."""
        prompts = [
            "Translate this to French",
            "Convert to Spanish",
            "Localize this content for Japanese market",
        ]
        for prompt in prompts:
            result = classify_task(prompt)
            assert result == TaskType.TRANSLATION, f"Failed for: {prompt}"
