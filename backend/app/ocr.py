"""Receipt OCR via a Claude vision model.

The image is sent as a base64 block in the Messages API, and structured output
(`client.messages.parse` with a Pydantic `output_format`) constrains the reply
to the `Receipt` schema — so the endpoint returns validated data, never a blob
of prose to regex over.
"""

import base64
import os

import anthropic

from app.schema import Receipt

# Default to the most capable model; override with ANTHROPIC_MODEL
# (e.g. claude-haiku-4-5 for cheaper/faster, claude-sonnet-4-6 for a balance).
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-8")

SUPPORTED_MEDIA_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}

_SYSTEM = (
    "You are a precise receipt-parsing engine. Extract the structured fields "
    "from the receipt image. Use null for any field not present — never guess. "
    "Dates must be ISO 8601 (YYYY-MM-DD). Currency must be an ISO 4217 code, "
    "inferred from symbols or locale when not written explicitly."
)

# One client per process, created lazily so importing this module (e.g. in
# tests) doesn't require ANTHROPIC_API_KEY to be set.
_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the env
    return _client


def extract_receipt(image_bytes: bytes, media_type: str) -> Receipt:
    """Run OCR + structured extraction on a single receipt image."""
    if media_type not in SUPPORTED_MEDIA_TYPES:
        raise ValueError(
            f"Unsupported media type {media_type!r}; "
            f"expected one of {sorted(SUPPORTED_MEDIA_TYPES)}"
        )

    image_data = base64.standard_b64encode(image_bytes).decode("utf-8")

    response = _get_client().messages.parse(
        model=MODEL,
        max_tokens=4000,
        system=_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": image_data,
                        },
                    },
                    {"type": "text", "text": "Extract this receipt into the schema."},
                ],
            }
        ],
        output_format=Receipt,
    )

    receipt = response.parsed_output
    if receipt is None:
        # Happens on a safety refusal or a max_tokens truncation.
        raise RuntimeError(
            f"Model did not return a parseable receipt (stop_reason={response.stop_reason})"
        )
    return receipt
