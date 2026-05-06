from __future__ import annotations


class ApplicationError(Exception):
    """Base class for application-specific exceptions."""


class AIProviderError(ApplicationError):
    """Raised when the configured AI provider fails after retries."""

    def __init__(self, message: str, *, provider: str | None = None, retries: int | None = None) -> None:
        super().__init__(message)
        self.provider = provider
        self.retries = retries


class PromptTooLongError(ApplicationError):
    """Raised when the user prompt exceeds the configured maximum length."""

    def __init__(self, prompt_length: int, max_length: int) -> None:
        super().__init__(f"Prompt length {prompt_length} exceeds limit of {max_length} characters.")
        self.prompt_length = prompt_length
        self.max_length = max_length


class SchemaValidationError(ApplicationError):
    """Raised when the generated schema fails validation."""

    def __init__(self, message: str, *, raw_output: str | None = None) -> None:
        super().__init__(message)
        self.raw_output = raw_output
