import React from "react";

type ListingItem = {
  id?: number | string;
  title?: string;
  price?: number | string | null;
  city?: string | null;
  type?: string | null;
  bedrooms?: number | null;
  bathrooms?: number | null;
  area_m2?: number | null;
  ext_id?: string | null;
  source?: string | null;
  url?: string | null;
  image?: string | null;
  thumbnail?: string | null;
  score?: number | null;
};

type Props = { item: ListingItem };

const formatPrice = (p: ListingItem["price"]) => {
  if (p === null || p === undefined) return null;
  if (typeof p === "number") return p.toLocaleString();
  const t = String(p).trim();
  return t.length ? t : null;
};

export default function ResultCard({ item }: Props) {
  const priceText = formatPrice(item?.price);
  const hasLink = !!item?.url;
  const img = item?.image || item?.thumbnail || null;

  const Wrapper: React.ElementType = hasLink ? "a" : "div";
  const wrapperProps = hasLink
    ? { href: item?.url!, target: "_blank", rel: "noreferrer" }
    : {};

  return (
    <Wrapper
      {...wrapperProps}
      className="block rounded-xl border bg-white shadow-card p-4 hover:-translate-y-0.5 hover:shadow-md transition"
      dir="rtl"
      aria-label={item?.title || "إعلان عقاري"}
    >
      {/* صورة (اختياري) */}
      {img ? (
        <div className="mb-3 overflow-hidden rounded-lg">
          <img
            src={img}
            alt={item?.title || "listing"}
            className="w-full h-44 object-cover"
            loading="lazy"
          />
        </div>
      ) : null}

      {/* العنوان + شارة المصدر */}
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold leading-6 text-gray-900">
          {item?.title || "إعلان عقاري"}
        </h3>
        <span className="shrink-0 text-[11px] px-2 py-1 rounded bg-brand-100 text-brand-600">
          {item?.source || "غير معروف"}
        </span>
      </div>

      {/* تفاصيل سريعة */}
      <div className="mt-3 grid grid-cols-2 gap-y-1 text-sm text-gray-600">
        <div>📍 {item?.city || "غير محدد"}</div>
        <div>🏷️ {item?.type || "-"}</div>
        <div>🛏️ {item?.bedrooms ?? "-"}</div>
        <div>🛁 {item?.bathrooms ?? "-"}</div>
        {item?.area_m2 ? <div>📐 {item.area_m2} م²</div> : <div />}
        {item?.ext_id ? <div>🆔 {item.ext_id}</div> : <div />}
      </div>

      {/* السعر */}
      <div className="mt-4 text-left">
        <span className="text-brand-600 font-bold text-lg">
          {priceText ? `${priceText} ر.س` : "السعر غير مذكور"}
        </span>
      </div>

      {/* السكور (اختياري) */}
      {typeof item?.score === "number" && (
        <div className="mt-2 text-xs text-gray-500">
          Score: {item.score.toFixed(1)}
        </div>
      )}

      {/* تلميح وجود رابط */}
      {hasLink && (
        <div className="mt-2 text-xs text-gray-500">
          الانتقال إلى المصدر ↗
        </div>
      )}
    </Wrapper>
  );
}
