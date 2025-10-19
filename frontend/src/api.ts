// frontend/src/api.ts
export type Listing = {
  id?: number;
  ext_id?: string | null;
  title: string;
  price: number;
  city?: string | null;
  bedrooms?: number | null;
  type?: string | null;
  url: string;
  source?: string | null;
};

export type Filters = {
  city?: string;
  budget?: number;
  // ممكن تضيف حقول ثانية لاحقًا
};

export type SearchParams = {
  q: string;
  city?: string;
  budget?: number;
};

export type SearchResponse = {
  filters: Filters;
  results: Listing[];
};

export async function searchListings(params: SearchParams): Promise<Listing[]> {
  // اضبط عنوان الـ API من .env (frontend/.env) أو استخدم الافتراضي
  const base = (import.meta as any).env?.VITE_API_BASE || "http://127.0.0.1:8000";

  const res = await fetch(`${base.replace(/\/+$/, "")}/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });

  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`API error ${res.status}: ${text}`);
  }

  const data = (await res.json()) as SearchResponse;
  // نعيد بس النتائج لأن App.tsx يتوقع مصفوفة عناصر
  return data.results ?? [];
}
