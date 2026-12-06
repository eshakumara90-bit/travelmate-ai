import React, { useEffect, useState } from 'react';

const API_BASE = import.meta.env.VITE_API_URL || '';

async function apiFetch(path, options = {}) {
  const token = localStorage.getItem('tm_token');
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

export default function App() {
  const [destinations, setDestinations] = useState([]);
  const [budget, setBudget] = useState(8000);
  const [days, setDays] = useState(3);
  const [recs, setRecs] = useState([]);
  const [status, setStatus] = useState('');

  useEffect(() => {
    apiFetch('/api/destinations').then((d) => setDestinations(d.items || [])).catch(() => {});
  }, []);

  const runRecommend = async () => {
    try {
      const res = await apiFetch('/api/destinations/recommend', {
        method: 'POST',
        body: JSON.stringify({ budget_inr: Number(budget), days: Number(days), algorithm: 'hybrid', top_k: 4 }),
      });
      setRecs(res.recommendations || []);
      setStatus(`Loaded ${res.recommendations?.length || 0} ML recommendations`);
    } catch (e) {
      setStatus(e.message);
    }
  };

  return (
    <div className="min-h-screen max-w-6xl mx-auto p-6 space-y-6">
      <header className="flex justify-between items-center border-b pb-4">
        <div>
          <h1 className="text-2xl font-bold text-brand-700">TravelMate AI – Advanced Edition</h1>
          <p className="text-sm text-slate-500">React + Tailwind CSS Vite Frontend</p>
        </div>
        <span className="text-xs px-3 py-1 rounded-full bg-brand-50 text-brand-700 font-semibold">v2.0.0</span>
      </header>

      <section className="bg-white dark:bg-slate-900 p-5 rounded-2xl border space-y-3">
        <h2 className="font-bold text-lg">Hybrid ML Destination Recommender</h2>
        <div className="flex flex-wrap gap-3">
          <input type="number" className="px-3 py-2 border rounded-lg" value={budget} onChange={(e) => setBudget(e.target.value)} />
          <input type="number" className="px-3 py-2 border rounded-lg" value={days} onChange={(e) => setDays(e.target.value)} />
          <button onClick={runRecommend} className="px-4 py-2 bg-brand-600 text-white rounded-lg font-semibold">Recommend</button>
        </div>
        {status && <p className="text-xs text-slate-500">{status}</p>}
        <div className="grid md:grid-cols-4 gap-3">
          {recs.map((r) => (
            <div key={r.id} className="p-3 rounded-xl border bg-slate-50 dark:bg-slate-800">
              <div className="font-bold">{r.name} ({r.match_score}%)</div>
              <div className="text-xs text-slate-500">Est: ₹{r.estimated_trip_cost_inr}</div>
            </div>
          ))}
        </div>
      </section>

      <section className="grid md:grid-cols-3 gap-4">
        {destinations.map((d) => (
          <div key={d.id} className="p-4 rounded-xl border bg-white dark:bg-slate-900">
            <h3 className="font-bold">{d.name}</h3>
            <p className="text-xs text-slate-500">{d.state_or_country} • ₹{d.avg_daily_cost_inr}/day</p>
            <p className="text-xs mt-2">{d.description}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
