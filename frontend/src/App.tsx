// frontend/src/App.tsx
import { useState } from "react";
import SearchBar from "./components/SearchBar";
import Filters from "./components/Filters";
import ResultCard from "./components/ResultCard";
import { searchListings } from "./api";

function App() {
  const [q, setQ] = useState("");
  const [city, setCity] = useState("");
  const [budget, setBudget] = useState<number | undefined>(undefined);
  const [results, setResults] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  const onSearch = async () => {
    setLoading(true);
    try {
      const data = await searchListings({
        q: q || "",
        city: city || undefined,
        budget: budget || undefined,
      });
      setResults(data || []);
    } catch (e) {
      console.error(e);
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-brand-50 to-white">
      {/* هيدر / هيرو واضح */}
      <header className="bg-white/70 backdrop-blur border-b">
        <div className="max-w-6xl mx-auto px-4 py-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-800">
            ROSHN PropTech AI
          </h1>
          <p className="text-gray-500 mt-1">
            ابحث بالعربي عن عقار، وحدّد المدينة والميزانية… ثم اضغط “ابحث”.
          </p>

          {/* شريط البحث */}
          <div className="mt-4">
            <SearchBar
              value={q}
              onChange={setQ}
              onSearch={onSearch}
              loading={loading}
            />
          </div>

          {/* أمثلة سريعة بنقرة واحدة */}
          <div className="mt-3 flex flex-wrap gap-2 text-sm">
            {[
              { label: "شقة بالرياض", q: "شقة بالرياض", city: "الرياض", budget: 500000 },
              { label: "فلة بجدة", q: "فلة بجدة", city: "جدة", budget: 1500000 },
              { label: "شقة غرفتين بالدمام", q: "شقة غرفتين", city: "الدمام", budget: 700000 },
            ].map((ex) => (
              <button
                key={ex.label}
                onClick={() => {
                  setQ(ex.q);
                  setCity(ex.city);
                  setBudget(ex.budget);
                  onSearch();
                }}
                className="px-3 py-1 rounded-full bg-brand-50 text-gray-700 hover:bg-brand-100 border"
              >
                {ex.label}
              </button>
            ))}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6">
        <div className="bg-white rounded-2xl shadow-card p-5 mb-6">
          <Filters
            city={city}
            setCity={setCity}
            budget={budget}
            setBudget={setBudget}
          />
        </div>

        {loading && (
          <div className="text-center text-gray-500 py-12">جاري البحث…</div>
        )}

        {!loading && results.length === 0 && (
          <div className="text-center text-gray-500 py-12">
            <div className="text-4xl mb-3">🔎</div>
            <div className="font-semibold">لا توجد نتائج</div>
            <div className="text-sm mt-1">
              جرّب تقليل الميزانية، أو تغيير المدينة، أو كتابة وصف أبسط (مثال: "شقة بالرياض").
            </div>
          </div>
        )}

        {!loading &&
          results.map((item, i) => <ResultCard key={item.id ?? i} item={item} />)}
      </main>
    </div>
  );
}

export default App;
