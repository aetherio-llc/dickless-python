from __future__ import annotations

from typing import Any

import httpx

from dickless.exceptions import DicklessError
from dickless.types import (
    ChatRequest,
    ChatResponse,
    CreditBalance,
    CreditTransaction,
    ModerateResponse,
    OcrResponse,
    RedactResponse,
    RoastResponse,
    SanitizeResponse,
    ScreenshotResponse,
    SentimentResponse,
    ShortenResponse,
    ShortUrlStats,
    SummarizeResponse,
    TranslateResponse,
    ValidateResponse,
)


class DicklessClient:
    """Synchronous client for the dickless.io API platform.

    Usage::

        with DicklessClient(api_key="dk_...") as client:
            result = client.moderate_text("hello world")
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://dickless.io",
        default_gateway_mode: str | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.default_gateway_mode = default_gateway_mode
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

    # -- Context manager --------------------------------------------------

    def __enter__(self) -> DicklessClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()

    # -- Internal ---------------------------------------------------------

    def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> Any:
        """Send a request and return the ``data`` field from the response."""
        response = self._client.request(method, path, json=body)
        payload: dict[str, Any] = response.json()

        if not payload.get("success") or "data" not in payload:
            error = payload.get("error", {})
            raise DicklessError(
                code=error.get("code", "UNKNOWN"),
                message=error.get("message", f"API error: {response.status_code}"),
            )

        return payload["data"]

    # -- Content Moderation -----------------------------------------------

    def moderate_text(self, text: str) -> ModerateResponse:
        """Analyze text for toxicity, hate speech, violence, and other harmful content."""
        data = self._request("POST", "/api/v1/moderate/text", {"text": text})
        return ModerateResponse.from_dict(data)

    def moderate_image(
        self, image: str, format: str | None = None
    ) -> ModerateResponse:
        """Analyze an image for NSFW content."""
        body: dict[str, Any] = {"image": image}
        if format is not None:
            body["format"] = format
        data = self._request("POST", "/api/v1/moderate/image", body)
        return ModerateResponse.from_dict(data)

    # -- PII Redaction ----------------------------------------------------

    def redact(
        self, text: str, entities: list[str] | None = None
    ) -> RedactResponse:
        """Strip personally identifiable information from text."""
        body: dict[str, Any] = {"text": text}
        if entities is not None:
            body["entities"] = entities
        data = self._request("POST", "/api/v1/redact", body)
        return RedactResponse.from_dict(data)

    # -- AI Gateway -------------------------------------------------------

    def chat(self, request: ChatRequest | dict[str, Any]) -> ChatResponse:
        """Send a chat completion request through the unified AI gateway."""
        if isinstance(request, ChatRequest):
            body = request.to_dict()
        else:
            body = dict(request)

        if not body.get("gateway_mode") and self.default_gateway_mode:
            body["gateway_mode"] = self.default_gateway_mode

        data = self._request("POST", "/api/v1/ai/chat", body)
        return ChatResponse.from_dict(data)

    def get_credit_balance(self) -> CreditBalance:
        """Get current credit balance for dedicated mode."""
        data = self._request("GET", "/api/v1/ai/manage/credits/balance")
        return CreditBalance.from_dict(data)

    def get_credit_transactions(self) -> list[CreditTransaction]:
        """Get credit transaction history."""
        data = self._request("GET", "/api/v1/ai/manage/credits/transactions")
        return [CreditTransaction.from_dict(t) for t in data]

    # -- Prompt Sanitizer -------------------------------------------------

    def sanitize(self, prompt: str, strict: bool = False) -> SanitizeResponse:
        """Detect and neutralize prompt injection attacks."""
        data = self._request(
            "POST", "/api/v1/sanitize", {"prompt": prompt, "strict": strict}
        )
        return SanitizeResponse.from_dict(data)

    # -- URL Shortener ----------------------------------------------------

    def shorten(
        self, url: str, custom_code: str | None = None
    ) -> ShortenResponse:
        """Create a short URL with QR code."""
        body: dict[str, Any] = {"url": url}
        if custom_code is not None:
            body["customCode"] = custom_code
        data = self._request("POST", "/api/v1/shorten", body)
        return ShortenResponse.from_dict(data)

    def get_short_url_stats(self, code: str) -> ShortUrlStats:
        """Get click analytics for a short URL."""
        data = self._request("GET", f"/api/v1/shorten/{code}/stats")
        return ShortUrlStats.from_dict(data)

    # -- Roast ------------------------------------------------------------

    def roast(
        self,
        text: str,
        type: str = "general",
        severity: str = "brutal",
    ) -> RoastResponse:
        """Generate an AI roast for text content."""
        data = self._request(
            "POST",
            "/api/v1/roast",
            {"text": text, "type": type, "severity": severity},
        )
        return RoastResponse.from_dict(data)

    # -- Validate ---------------------------------------------------------

    def validate(
        self, type: str, value: str, deep: bool | None = None
    ) -> ValidateResponse:
        """Validate a value against a given type."""
        body: dict[str, Any] = {"type": type, "value": value}
        if deep is not None:
            body["deep"] = deep
        data = self._request("POST", "/api/v1/validate", body)
        return ValidateResponse.from_dict(data)

    # -- OCR --------------------------------------------------------------

    def ocr(
        self,
        image: str,
        format: str | None = None,
        language: str | None = None,
    ) -> OcrResponse:
        """Extract text from an image using OCR."""
        body: dict[str, Any] = {"image": image}
        if format is not None:
            body["format"] = format
        if language is not None:
            body["language"] = language
        data = self._request("POST", "/api/v1/ocr", body)
        return OcrResponse.from_dict(data)

    # -- Translate --------------------------------------------------------

    def translate(
        self,
        text: str,
        to: str,
        from_lang: str | None = None,
        model: str | None = None,
    ) -> TranslateResponse:
        """Translate text to a target language."""
        body: dict[str, Any] = {"text": text, "to": to}
        if from_lang is not None:
            body["from"] = from_lang
        if model is not None:
            body["model"] = model
        data = self._request("POST", "/api/v1/translate", body)
        return TranslateResponse.from_dict(data)

    # -- Screenshot -------------------------------------------------------

    def screenshot(
        self,
        url: str,
        format: str | None = None,
        width: int | None = None,
        height: int | None = None,
        full_page: bool | None = None,
        wait_for: str | None = None,
    ) -> ScreenshotResponse:
        """Capture a screenshot of a web page."""
        body: dict[str, Any] = {"url": url}
        if format is not None:
            body["format"] = format
        if width is not None:
            body["width"] = width
        if height is not None:
            body["height"] = height
        if full_page is not None:
            body["fullPage"] = full_page
        if wait_for is not None:
            body["waitFor"] = wait_for
        data = self._request("POST", "/api/v1/screenshot", body)
        return ScreenshotResponse.from_dict(data)

    # -- Sentiment --------------------------------------------------------

    def sentiment(
        self, text: str, granularity: str | None = None
    ) -> SentimentResponse:
        """Analyze the sentiment of text."""
        body: dict[str, Any] = {"text": text}
        if granularity is not None:
            body["granularity"] = granularity
        data = self._request("POST", "/api/v1/sentiment", body)
        return SentimentResponse.from_dict(data)

    # -- Summarize --------------------------------------------------------

    def summarize(
        self,
        text: str | None = None,
        url: str | None = None,
        max_length: int | None = None,
        format: str | None = None,
    ) -> SummarizeResponse:
        """Summarize text or a web page."""
        body: dict[str, Any] = {}
        if text is not None:
            body["text"] = text
        if url is not None:
            body["url"] = url
        if max_length is not None:
            body["maxLength"] = max_length
        if format is not None:
            body["format"] = format
        data = self._request("POST", "/api/v1/summarize", body)
        return SummarizeResponse.from_dict(data)


class AsyncDicklessClient:
    """Asynchronous client for the dickless.io API platform.

    Usage::

        async with AsyncDicklessClient(api_key="dk_...") as client:
            result = await client.moderate_text("hello world")
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://dickless.io",
        default_gateway_mode: str | None = None,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.default_gateway_mode = default_gateway_mode
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
        )

    # -- Context manager --------------------------------------------------

    async def __aenter__(self) -> AsyncDicklessClient:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._client.aclose()

    # -- Internal ---------------------------------------------------------

    async def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> Any:
        """Send a request and return the ``data`` field from the response."""
        response = await self._client.request(method, path, json=body)
        payload: dict[str, Any] = response.json()

        if not payload.get("success") or "data" not in payload:
            error = payload.get("error", {})
            raise DicklessError(
                code=error.get("code", "UNKNOWN"),
                message=error.get("message", f"API error: {response.status_code}"),
            )

        return payload["data"]

    # -- Content Moderation -----------------------------------------------

    async def moderate_text(self, text: str) -> ModerateResponse:
        """Analyze text for toxicity, hate speech, violence, and other harmful content."""
        data = await self._request("POST", "/api/v1/moderate/text", {"text": text})
        return ModerateResponse.from_dict(data)

    async def moderate_image(
        self, image: str, format: str | None = None
    ) -> ModerateResponse:
        """Analyze an image for NSFW content."""
        body: dict[str, Any] = {"image": image}
        if format is not None:
            body["format"] = format
        data = await self._request("POST", "/api/v1/moderate/image", body)
        return ModerateResponse.from_dict(data)

    # -- PII Redaction ----------------------------------------------------

    async def redact(
        self, text: str, entities: list[str] | None = None
    ) -> RedactResponse:
        """Strip personally identifiable information from text."""
        body: dict[str, Any] = {"text": text}
        if entities is not None:
            body["entities"] = entities
        data = await self._request("POST", "/api/v1/redact", body)
        return RedactResponse.from_dict(data)

    # -- AI Gateway -------------------------------------------------------

    async def chat(self, request: ChatRequest | dict[str, Any]) -> ChatResponse:
        """Send a chat completion request through the unified AI gateway."""
        if isinstance(request, ChatRequest):
            body = request.to_dict()
        else:
            body = dict(request)

        if not body.get("gateway_mode") and self.default_gateway_mode:
            body["gateway_mode"] = self.default_gateway_mode

        data = await self._request("POST", "/api/v1/ai/chat", body)
        return ChatResponse.from_dict(data)

    async def get_credit_balance(self) -> CreditBalance:
        """Get current credit balance for dedicated mode."""
        data = await self._request("GET", "/api/v1/ai/manage/credits/balance")
        return CreditBalance.from_dict(data)

    async def get_credit_transactions(self) -> list[CreditTransaction]:
        """Get credit transaction history."""
        data = await self._request("GET", "/api/v1/ai/manage/credits/transactions")
        return [CreditTransaction.from_dict(t) for t in data]

    # -- Prompt Sanitizer -------------------------------------------------

    async def sanitize(
        self, prompt: str, strict: bool = False
    ) -> SanitizeResponse:
        """Detect and neutralize prompt injection attacks."""
        data = await self._request(
            "POST", "/api/v1/sanitize", {"prompt": prompt, "strict": strict}
        )
        return SanitizeResponse.from_dict(data)

    # -- URL Shortener ----------------------------------------------------

    async def shorten(
        self, url: str, custom_code: str | None = None
    ) -> ShortenResponse:
        """Create a short URL with QR code."""
        body: dict[str, Any] = {"url": url}
        if custom_code is not None:
            body["customCode"] = custom_code
        data = await self._request("POST", "/api/v1/shorten", body)
        return ShortenResponse.from_dict(data)

    async def get_short_url_stats(self, code: str) -> ShortUrlStats:
        """Get click analytics for a short URL."""
        data = await self._request("GET", f"/api/v1/shorten/{code}/stats")
        return ShortUrlStats.from_dict(data)

    # -- Roast ------------------------------------------------------------

    async def roast(
        self,
        text: str,
        type: str = "general",
        severity: str = "brutal",
    ) -> RoastResponse:
        """Generate an AI roast for text content."""
        data = await self._request(
            "POST",
            "/api/v1/roast",
            {"text": text, "type": type, "severity": severity},
        )
        return RoastResponse.from_dict(data)

    # -- Validate ---------------------------------------------------------

    async def validate(
        self, type: str, value: str, deep: bool | None = None
    ) -> ValidateResponse:
        """Validate a value against a given type."""
        body: dict[str, Any] = {"type": type, "value": value}
        if deep is not None:
            body["deep"] = deep
        data = await self._request("POST", "/api/v1/validate", body)
        return ValidateResponse.from_dict(data)

    # -- OCR --------------------------------------------------------------

    async def ocr(
        self,
        image: str,
        format: str | None = None,
        language: str | None = None,
    ) -> OcrResponse:
        """Extract text from an image using OCR."""
        body: dict[str, Any] = {"image": image}
        if format is not None:
            body["format"] = format
        if language is not None:
            body["language"] = language
        data = await self._request("POST", "/api/v1/ocr", body)
        return OcrResponse.from_dict(data)

    # -- Translate --------------------------------------------------------

    async def translate(
        self,
        text: str,
        to: str,
        from_lang: str | None = None,
        model: str | None = None,
    ) -> TranslateResponse:
        """Translate text to a target language."""
        body: dict[str, Any] = {"text": text, "to": to}
        if from_lang is not None:
            body["from"] = from_lang
        if model is not None:
            body["model"] = model
        data = await self._request("POST", "/api/v1/translate", body)
        return TranslateResponse.from_dict(data)

    # -- Screenshot -------------------------------------------------------

    async def screenshot(
        self,
        url: str,
        format: str | None = None,
        width: int | None = None,
        height: int | None = None,
        full_page: bool | None = None,
        wait_for: str | None = None,
    ) -> ScreenshotResponse:
        """Capture a screenshot of a web page."""
        body: dict[str, Any] = {"url": url}
        if format is not None:
            body["format"] = format
        if width is not None:
            body["width"] = width
        if height is not None:
            body["height"] = height
        if full_page is not None:
            body["fullPage"] = full_page
        if wait_for is not None:
            body["waitFor"] = wait_for
        data = await self._request("POST", "/api/v1/screenshot", body)
        return ScreenshotResponse.from_dict(data)

    # -- Sentiment --------------------------------------------------------

    async def sentiment(
        self, text: str, granularity: str | None = None
    ) -> SentimentResponse:
        """Analyze the sentiment of text."""
        body: dict[str, Any] = {"text": text}
        if granularity is not None:
            body["granularity"] = granularity
        data = await self._request("POST", "/api/v1/sentiment", body)
        return SentimentResponse.from_dict(data)

    # -- Summarize --------------------------------------------------------

    async def summarize(
        self,
        text: str | None = None,
        url: str | None = None,
        max_length: int | None = None,
        format: str | None = None,
    ) -> SummarizeResponse:
        """Summarize text or a web page."""
        body: dict[str, Any] = {}
        if text is not None:
            body["text"] = text
        if url is not None:
            body["url"] = url
        if max_length is not None:
            body["maxLength"] = max_length
        if format is not None:
            body["format"] = format
        data = await self._request("POST", "/api/v1/summarize", body)
        return SummarizeResponse.from_dict(data)
