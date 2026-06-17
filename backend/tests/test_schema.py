"""Schema tests — these run without an API key or network.

They lock down the contract the OCR layer must satisfy: nullable fields,
nested line items, and rejection of malformed totals.
"""

import pytest
from pydantic import ValidationError

from app.schema import LineItem, Receipt


def test_minimal_receipt_all_nullable():
    r = Receipt()
    assert r.merchant is None
    assert r.line_items == []
    assert r.total is None


def test_full_receipt_round_trips():
    r = Receipt(
        merchant="Padaria Dois Irmãos",
        date="2026-06-10",
        currency="BRL",
        line_items=[
            LineItem(description="Pão francês", quantity=10, unit_price=0.75, total=7.5),
            LineItem(description="Café 250g", quantity=1, unit_price=18.0, total=18.0),
        ],
        subtotal=25.5,
        tax=0.0,
        total=25.5,
        payment_method="Pix",
    )
    dumped = r.model_dump()
    assert dumped["currency"] == "BRL"
    assert len(dumped["line_items"]) == 2
    assert Receipt.model_validate(dumped) == r


def test_total_must_be_numeric():
    with pytest.raises(ValidationError):
        Receipt(total="not a number")
