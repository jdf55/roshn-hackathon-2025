type Props = {
  city: string;
  setCity: (v: string) => void;
  budget?: number;
  setBudget: (n: number | undefined) => void;
};

export default function Filters({ city, setCity, budget, setBudget }: Props) {
  return (
    <div className="flex flex-wrap items-center gap-3">
      <input
        className="border rounded-lg px-3 py-2"
        placeholder="المدينة"
        value={city}
        onChange={(e) => setCity(e.target.value)}
      />
      <input
        className="border rounded-lg px-3 py-2"
        placeholder="الميزانية (ريال)"
        type="number"
        value={budget ?? ""}
        onChange={(e) =>
          setBudget(e.target.value ? Number(e.target.value) : undefined)
        }
      />
    </div>
  );
}
