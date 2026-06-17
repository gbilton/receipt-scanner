export interface LineItem {
  description: string;
  quantity: number | null;
  unit_price: number | null;
  total: number | null;
}

export interface Receipt {
  merchant: string | null;
  date: string | null;
  currency: string | null;
  line_items: LineItem[];
  subtotal: number | null;
  tax: number | null;
  total: number | null;
  payment_method: string | null;
}

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function scanReceipt(file: File): Promise<Receipt> {
  const form = new FormData();
  form.append("file", file);

  const res = await fetch(`${API_URL}/api/scan`, {
    method: "POST",
    body: form,
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = body.detail;
    } catch {
      /* non-JSON error body */
    }
    throw new Error(detail);
  }

  return res.json();
}
