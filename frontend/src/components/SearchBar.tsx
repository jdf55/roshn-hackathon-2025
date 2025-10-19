import React from "react";

type Props = {
  value: string;
  onChange: (v: string) => void;
  onSearch: () => void;
  loading?: boolean;
};

export default function SearchBar({ value, onChange, onSearch, loading }: Props) {
  return (
    <div className="flex gap-2">
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && onSearch()}
        placeholder="مثال: شقة ٣ غرف بالرياض قريبة من الخدمات"
        className="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-right focus:outline-none focus:ring-2 focus:ring-blue-500"
      />

      <button
        onClick={onSearch}
        disabled={loading}
        className="px-5 py-2 rounded-lg bg-blue-600 text-white font-semibold hover:bg-blue-700 disabled:opacity-60 transition-all"
      >
        {loading ? "جاري البحث…" : "ابحث"}
      </button>
    </div>
  );
}
