from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


def _camel_to_snake(name: str) -> str:
    """Convert a camelCase string to snake_case."""
    s1 = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def _convert_keys(data: dict[str, Any]) -> dict[str, Any]:
    """Recursively convert camelCase dict keys to snake_case."""
    result: dict[str, Any] = {}
    for key, value in data.items():
        snake_key = _camel_to_snake(key)
        if isinstance(value, dict):
            value = _convert_keys(value)
        elif isinstance(value, list):
            value = [
                _convert_keys(item) if isinstance(item, dict) else item
                for item in value
            ]
        result[snake_key] = value
    return result


# ---------------------------------------------------------------------------
# Content Moderation
# ---------------------------------------------------------------------------


@dataclass
class ModerationCategory:
    label: str
    confidence: float
    flagged: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ModerationCategory:
        d = _convert_keys(data)
        return cls(
            label=d["label"],
            confidence=d["confidence"],
            flagged=d["flagged"],
        )


@dataclass
class ModerateResponse:
    safe: bool
    categories: list[ModerationCategory]
    overall_score: float

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ModerateResponse:
        d = _convert_keys(data)
        return cls(
            safe=d["safe"],
            categories=[
                ModerationCategory.from_dict(c) for c in d["categories"]
            ],
            overall_score=d["overall_score"],
        )


# ---------------------------------------------------------------------------
# PII Redaction
# ---------------------------------------------------------------------------


@dataclass
class RedactedEntity:
    type: str
    original: str
    start: int
    end: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RedactedEntity:
        d = _convert_keys(data)
        return cls(
            type=d["type"],
            original=d["original"],
            start=d["start"],
            end=d["end"],
        )


@dataclass
class RedactResponse:
    redacted: str
    entities: list[RedactedEntity]
    entity_count: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RedactResponse:
        d = _convert_keys(data)
        return cls(
            redacted=d["redacted"],
            entities=[RedactedEntity.from_dict(e) for e in d["entities"]],
            entity_count=d["entity_count"],
        )


# ---------------------------------------------------------------------------
# AI Gateway
# ---------------------------------------------------------------------------


@dataclass
class ChatMessage:
    role: str  # "system" | "user" | "assistant"
    content: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChatMessage:
        d = _convert_keys(data)
        return cls(role=d["role"], content=d["content"])


@dataclass
class ChatChoice:
    message: ChatMessage
    finish_reason: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChatChoice:
        d = _convert_keys(data)
        return cls(
            message=ChatMessage.from_dict(d["message"]),
            finish_reason=d.get("finish_reason"),
        )


@dataclass
class ChatUsage:
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChatUsage:
        d = _convert_keys(data)
        return cls(
            prompt_tokens=d["prompt_tokens"],
            completion_tokens=d["completion_tokens"],
            total_tokens=d["total_tokens"],
        )


@dataclass
class ChatResponse:
    id: str
    model: str
    provider: str
    choices: list[ChatChoice]
    usage: ChatUsage

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ChatResponse:
        d = _convert_keys(data)
        return cls(
            id=d["id"],
            model=d["model"],
            provider=d["provider"],
            choices=[ChatChoice.from_dict(c) for c in d["choices"]],
            usage=ChatUsage.from_dict(d["usage"]),
        )


@dataclass
class ChatRequest:
    model: str
    messages: list[ChatMessage]
    provider: str | None = None
    temperature: float | None = None
    max_tokens: int | None = None
    stream: bool = False
    gateway_mode: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a dict suitable for the API request body."""
        d: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": m.role, "content": m.content} for m in self.messages
            ],
        }
        if self.provider is not None:
            d["provider"] = self.provider
        if self.temperature is not None:
            d["temperature"] = self.temperature
        if self.max_tokens is not None:
            d["max_tokens"] = self.max_tokens
        if self.stream:
            d["stream"] = self.stream
        if self.gateway_mode is not None:
            d["gateway_mode"] = self.gateway_mode
        return d


# ---------------------------------------------------------------------------
# Prompt Sanitizer
# ---------------------------------------------------------------------------


@dataclass
class SanitizeThreat:
    type: str
    pattern: str
    confidence: float
    span: dict[str, Any] | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SanitizeThreat:
        d = _convert_keys(data)
        return cls(
            type=d["type"],
            pattern=d["pattern"],
            confidence=d["confidence"],
            span=d.get("span"),
        )


@dataclass
class SanitizeResponse:
    clean: bool
    sanitized: str
    threat_score: float
    threats: list[SanitizeThreat]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SanitizeResponse:
        d = _convert_keys(data)
        return cls(
            clean=d["clean"],
            sanitized=d["sanitized"],
            threat_score=d["threat_score"],
            threats=[SanitizeThreat.from_dict(t) for t in d["threats"]],
        )


# ---------------------------------------------------------------------------
# URL Shortener
# ---------------------------------------------------------------------------


@dataclass
class ShortenResponse:
    code: str
    short_url: str
    target_url: str
    qr_code: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ShortenResponse:
        d = _convert_keys(data)
        return cls(
            code=d["code"],
            short_url=d["short_url"],
            target_url=d["target_url"],
            qr_code=d.get("qr_code"),
        )


@dataclass
class ShortUrlStats:
    code: str
    target_url: str
    clicks: int
    created_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ShortUrlStats:
        d = _convert_keys(data)
        return cls(
            code=d["code"],
            target_url=d["target_url"],
            clicks=d["clicks"],
            created_at=d["created_at"],
        )


# ---------------------------------------------------------------------------
# Roast
# ---------------------------------------------------------------------------


@dataclass
class RoastResponse:
    roast: str
    type: str
    severity: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoastResponse:
        d = _convert_keys(data)
        return cls(
            roast=d["roast"],
            type=d["type"],
            severity=d["severity"],
        )


# ---------------------------------------------------------------------------
# Credits / Billing
# ---------------------------------------------------------------------------


@dataclass
class CreditBalance:
    balance_cents: int
    lifetime_purchased_cents: int
    lifetime_used_cents: int
    last_topped_up: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CreditBalance:
        d = _convert_keys(data)
        return cls(
            balance_cents=d["balance_cents"],
            lifetime_purchased_cents=d["lifetime_purchased_cents"],
            lifetime_used_cents=d["lifetime_used_cents"],
            last_topped_up=d.get("last_topped_up"),
        )


@dataclass
class CreditTransaction:
    id: str
    type: str
    amount_cents: int
    balance_after_cents: int
    description: str
    ai_provider: str | None
    model: str | None
    tokens_used: int | None
    created_at: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CreditTransaction:
        d = _convert_keys(data)
        return cls(
            id=d["id"],
            type=d["type"],
            amount_cents=d["amount_cents"],
            balance_after_cents=d["balance_after_cents"],
            description=d["description"],
            ai_provider=d.get("ai_provider"),
            model=d.get("model"),
            tokens_used=d.get("tokens_used"),
            created_at=d["created_at"],
        )


# ---------------------------------------------------------------------------
# Validate
# ---------------------------------------------------------------------------


@dataclass
class ValidateResponse:
    valid: bool
    errors: list[str]
    warnings: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ValidateResponse:
        d = _convert_keys(data)
        return cls(
            valid=d["valid"],
            errors=d.get("errors", []),
            warnings=d.get("warnings", []),
        )


# ---------------------------------------------------------------------------
# OCR
# ---------------------------------------------------------------------------


@dataclass
class OcrResponse:
    text: str
    confidence: float
    language: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> OcrResponse:
        d = _convert_keys(data)
        return cls(
            text=d["text"],
            confidence=d["confidence"],
            language=d.get("language"),
        )


# ---------------------------------------------------------------------------
# Translate
# ---------------------------------------------------------------------------


@dataclass
class TranslateResponse:
    translated: str
    source_language: str
    target_language: str
    model: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TranslateResponse:
        d = _convert_keys(data)
        return cls(
            translated=d["translated"],
            source_language=d["source_language"],
            target_language=d["target_language"],
            model=d.get("model"),
        )


# ---------------------------------------------------------------------------
# Screenshot
# ---------------------------------------------------------------------------


@dataclass
class ScreenshotResponse:
    image: str
    format: str
    width: int
    height: int
    url: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ScreenshotResponse:
        d = _convert_keys(data)
        return cls(
            image=d["image"],
            format=d["format"],
            width=d["width"],
            height=d["height"],
            url=d["url"],
        )


# ---------------------------------------------------------------------------
# Sentiment
# ---------------------------------------------------------------------------


@dataclass
class SentimentResponse:
    sentiment: str
    score: float
    granularity: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SentimentResponse:
        d = _convert_keys(data)
        return cls(
            sentiment=d["sentiment"],
            score=d["score"],
            granularity=d.get("granularity"),
        )


# ---------------------------------------------------------------------------
# Summarize
# ---------------------------------------------------------------------------


@dataclass
class SummarizeResponse:
    summary: str
    word_count: int
    format: str | None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SummarizeResponse:
        d = _convert_keys(data)
        return cls(
            summary=d["summary"],
            word_count=d["word_count"],
            format=d.get("format"),
        )
