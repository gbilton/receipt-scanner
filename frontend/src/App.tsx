import { useCallback, useRef, useState } from "react";
import { scanReceipt, type Receipt } from "./api";

function money(value: number | null, currency: string | null): string {
  if (value === null) return "—";
  try {
    return new Intl.NumberFormat(undefined, {
      style: "currency",
      currency: currency ?? "USD",
    }).format(value);
  } catch {
    return value.toFixed(2);
  }
}

export default function App() {
  const [preview, setPreview] = useState<string | null>(null);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(async (file: File) => {
    setError(null);
    setReceipt(null);
    setPreview(URL.createObjectURL(file));
    setLoading(true);
    try {
      setReceipt(await scanReceipt(file));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, []);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files?.[0];
      if (file) void handleFile(file);
    },
    [handleFile],
  );

  return (
    <main className="wrap">
      <header className="head">
        <h1>Receipt&nbsp;Scanner</h1>
        <p>Drop a receipt photo — a vision model extracts the structured data.</p>
      </header>

      <section
        className={`drop ${dragging ? "drop--active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        onClick={() => inputRef.current?.click()}
      >
        <input
          ref={inputRef}
          type="file"
          accept="image/png,image/jpeg,image/webp,image/gif"
          hidden
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) void handleFile(file);
          }}
        />
        {preview ? (
          <img className="preview" src={preview} alt="Receipt preview" />
        ) : (
          <span className="drop__hint">Click or drag an image here</span>
        )}
      </section>

      {loading && <p className="status">Reading the receipt…</p>}
      {error && <p className="status status--error">{error}</p>}

      {receipt && (
        <section className="card">
          <div className="card__top">
            <div>
              <span className="label">Merchant</span>
              <strong>{receipt.merchant ?? "—"}</strong>
            </div>
            <div>
              <span className="label">Date</span>
              <strong>{receipt.date ?? "—"}</strong>
            </div>
            <div>
              <span className="label">Payment</span>
              <strong>{receipt.payment_method ?? "—"}</strong>
            </div>
          </div>

          <table className="items">
            <thead>
              <tr>
                <th>Item</th>
                <th className="num">Qty</th>
                <th className="num">Unit</th>
                <th className="num">Total</th>
              </tr>
            </thead>
            <tbody>
              {receipt.line_items.length === 0 ? (
                <tr>
                  <td colSpan={4} className="muted">
                    No line items detected
                  </td>
                </tr>
              ) : (
                receipt.line_items.map((it, i) => (
                  <tr key={i}>
                    <td>{it.description}</td>
                    <td className="num">{it.quantity ?? "—"}</td>
                    <td className="num">{money(it.unit_price, receipt.currency)}</td>
                    <td className="num">{money(it.total, receipt.currency)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>

          <dl className="totals">
            <div>
              <dt>Subtotal</dt>
              <dd>{money(receipt.subtotal, receipt.currency)}</dd>
            </div>
            <div>
              <dt>Tax</dt>
              <dd>{money(receipt.tax, receipt.currency)}</dd>
            </div>
            <div className="totals__grand">
              <dt>Total</dt>
              <dd>{money(receipt.total, receipt.currency)}</dd>
            </div>
          </dl>
        </section>
      )}
    </main>
  );
}
