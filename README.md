# Receipt Scanner — LLM Vision OCR

Upload a photo of a receipt and get back **structured JSON** — merchant, date, currency, line items, tax, and total — extracted by a Claude vision model. A full-stack reference for doing LLM extraction *properly*: the model is constrained to a typed schema, so the API returns validated data, never prose to regex over.

**Stack:** FastAPI · Anthropic Python SDK (vision + structured outputs) · Pydantic · React · TypeScript · Vite

```
┌──────────────────────┐   multipart    ┌───────────────────────────┐
│  React + TS (Vite)   │  image upload  │  FastAPI                  │
│  drag-drop, preview, │ ─────────────► │  POST /api/scan           │
│  renders the receipt │   Receipt JSON │    └─ ocr.py               │
│                      │ ◄───────────── │         base64 image block │
└──────────────────────┘                │         → Claude vision    │
                                         │         → messages.parse() │
                                         │           (Pydantic schema)│
                                         └───────────────────────────┘
```

## How the extraction works

The core is ~30 lines (`backend/app/ocr.py`). The receipt image is sent as a base64 block in the Messages API, and **structured outputs** (`client.messages.parse(..., output_format=Receipt)`) force the response to match the `Receipt` Pydantic model — the SDK validates it before it ever reaches the endpoint. Missing fields come back as `null` instead of guesses, and a refusal or truncation raises rather than returning garbage.

The schema *is* the contract (`backend/app/schema.py`):

```python
class Receipt(BaseModel):
    merchant: str | None
    date: str | None          # ISO 8601
    currency: str | None      # ISO 4217
    line_items: list[LineItem]
    subtotal: float | None
    tax: float | None
    total: float | None
    payment_method: str | None
```

Default model is `claude-opus-4-8`; set `ANTHROPIC_MODEL` to `claude-haiku-4-5` or `claude-sonnet-4-6` to trade accuracy for cost/speed.

## Run it

**Backend** (requires [`uv`](https://docs.astral.sh/uv/) and an Anthropic API key):

```bash
cd backend
uv sync
export ANTHROPIC_API_KEY=sk-ant-...      # or put it in backend/.env
uv run fastapi dev app/main.py           # http://localhost:8000/docs
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev                               # http://localhost:5173
```

Open the frontend, drop in a receipt image, and the structured result renders as a clean itemised table.

## Tests

Schema/contract tests run with no API key or network:

```bash
cd backend && uv run pytest
```

## Project layout

```
backend/
  app/
    main.py     # FastAPI app, POST /api/scan (upload validation, error mapping)
    ocr.py      # base64 image → Claude vision → structured Receipt
    schema.py   # Pydantic models = the extraction contract
  tests/        # schema tests (offline)
frontend/
  src/
    App.tsx     # drag-drop upload, preview, receipt renderer
    api.ts      # typed client for /api/scan
```

---

Built by [Guilherme Bilton](https://github.com/gbilton) — Full-Stack / AI Engineer (Python · React · LLM integration). Open to remote roles.
