"""Structured schema for an extracted receipt.

These Pydantic models double as the JSON Schema handed to Claude's structured
outputs, so every field becomes part of the contract the model must satisfy.
Optional fields are modelled as `... | None` — the model emits `null` when a
value isn't present on the receipt rather than hallucinating one.
"""

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(description="The item or service as printed on the receipt")
    quantity: float | None = Field(default=None, description="Units purchased, if shown")
    unit_price: float | None = Field(default=None, description="Price per unit, if shown")
    total: float | None = Field(default=None, description="Line total for this item")


class Receipt(BaseModel):
    merchant: str | None = Field(default=None, description="Store or vendor name")
    date: str | None = Field(default=None, description="Purchase date in ISO 8601 (YYYY-MM-DD)")
    currency: str | None = Field(default=None, description="ISO 4217 currency code, e.g. USD, BRL")
    line_items: list[LineItem] = Field(default_factory=list, description="Itemised purchases")
    subtotal: float | None = Field(default=None, description="Sum before tax")
    tax: float | None = Field(default=None, description="Total tax")
    total: float | None = Field(default=None, description="Grand total paid")
    payment_method: str | None = Field(default=None, description="e.g. Visa ****1234, cash")
