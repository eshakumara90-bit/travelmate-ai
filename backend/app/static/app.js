const { useState, useEffect, useRef } = React;

const API = async (path, options = {}) => {
  const token = localStorage.getItem('tm_token');
  const headers = { ...(options.headers || {}) };
  if (token) headers['Authorization'] = `Bearer ${token}`;
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  const res = await fetch(path, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Request failed (${res.status})`);
  return data;
};

function App() {
  const [dark, setDark] = useState(false);
  const [user, setUser] = useState(() => {
    try { return JSON.parse(localStorage.getItem('tm_user')); } catch { return null; }
  });
  const [tab, setTab] = useState('discover');
  const [toast, setToast] = useState('');
  const [destinations, setDestinations] = useState([]);
  const [selectedDest, setSelectedDest] = useState(null);
  const [notifications, setNotifications] = useState([]);
  const [showNotifs, setShowNotifs] = useState(false);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
  }, [dark]);

  useEffect(() => {
    API('/api/destinations').then(d => {
      setDestinations(d.items || []);
      if (d.items?.length) setSelectedDest(d.items[0]);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    if (!user) { setNotifications([]); return; }
    API('/api/notifications').then(d => setNotifications(d.notifications || [])).catch(() => {});
  }, [user, tab]);

  const markRead = async (id) => {
    await API(`/api/notifications/${id}/read`, { method: 'POST' }).catch(() => {});
    setNotifications(n => n.map(x => x.id === id ? { ...x, is_read: true } : x));
  };

  const notify = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(''), 3500);
  };

  const logout = () => {
    localStorage.removeItem('tm_token');
    localStorage.removeItem('tm_user');
    setUser(null);
    notify('Signed out');
  };

  const navItems = [
    { id: 'discover', label: 'Discover & ML' },
    { id: 'planner', label: 'Trip Planner' },
    { id: 'agent', label: 'AI Agent & Chat' },
    { id: 'rag', label: 'RAG Docs' },
    { id: 'budget', label: 'Budget & Expenses' },
    { id: 'weather', label: 'Weather & Safety' },
    { id: 'groups', label: 'Group Trips' },
    { id: 'analytics', label: 'Analytics' },
    ...(user?.role === 'admin' ? [{ id: 'admin', label: 'Admin' }] : []),
  ];

  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-30 bg-white/90 dark:bg-slate-900/90 backdrop-blur border-b border-slate-200 dark:border-slate-800">
        <div className="max-w-7xl mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <div className="w-9 h-9 rounded-xl bg-brand-600 text-white flex items-center justify-center font-bold">TM</div>
            <div>
              <h1 className="font-bold text-lg leading-tight">TravelMate AI</h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">Advanced Intelligent Travel Platform</p>
            </div>
          </div>
          <nav className="flex flex-wrap gap-1">
            {navItems.map(n => (
              <button
                key={n.id}
                onClick={() => setTab(n.id)}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition ${
                  tab === n.id
                    ? 'bg-brand-600 text-white'
                    : 'hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
                }`}
              >
                {n.label}
              </button>
            ))}
          </nav>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setDark(!dark)}
              className="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 text-xs"
            >
              {dark ? 'Light' : 'Dark'}
            </button>
            {user ? (
              <div className="flex items-center gap-2 relative">
                <button
                  onClick={() => setShowNotifs(!showNotifs)}
                  className="px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 text-xs"
                >
                  Alerts ({notifications.filter(n => !n.is_read).length})
                </button>
                {showNotifs && (
                  <div className="absolute right-0 top-10 w-80 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl shadow-xl p-3 z-50 space-y-2">
                    <div className="font-bold text-xs">Smart Alerts</div>
                    {notifications.length === 0 ? (
                      <div className="text-xs text-slate-500">No alerts yet.</div>
                    ) : notifications.map(n => (
                      <div key={n.id} className={`p-2 rounded-lg text-xs ${n.is_read ? 'opacity-60 bg-slate-50 dark:bg-slate-800' : 'bg-amber-50 dark:bg-amber-950/30 border border-amber-200'}`}>
                        <div className="font-semibold">{n.title}</div>
                        <div className="text-slate-600 dark:text-slate-300">{n.message}</div>
                        {!n.is_read && <button onClick={() => markRead(n.id)} className="text-brand-600 underline mt-1">Mark read</button>}
                      </div>
                    ))}
                  </div>
                )}
                <span className="text-xs font-medium px-2 py-1 rounded bg-brand-50 dark:bg-slate-800 text-brand-700 dark:text-brand-500">
                  {user.full_name} ({user.role})
                </span>
                <button onClick={logout} className="text-xs text-rose-600 hover:underline">Logout</button>
              </div>
            ) : (
              <button onClick={() => setTab('auth')} className="px-3 py-1.5 rounded-lg bg-slate-900 dark:bg-white text-white dark:text-slate-900 text-xs font-semibold">
                Sign In / Register
              </button>
            )}
          </div>
        </div>
      </header>

      {toast && (
        <div className="fixed bottom-4 right-4 z-50 bg-slate-900 text-white px-4 py-2.5 rounded-xl shadow-lg text-sm">
          {toast}
        </div>
      )}

      <main className="max-w-7xl w-full mx-auto px-4 py-6 flex-1">
        {tab === 'auth' && <AuthPanel onAuth={(u) => { setUser(u); setTab('discover'); notify(`Welcome, ${u.full_name}!`); }} />}
        {tab === 'discover' && <DiscoverPanel destinations={destinations} selectedDest={selectedDest} setSelectedDest={setSelectedDest} notify={notify} />}
        {tab === 'planner' && <PlannerPanel destinations={destinations} user={user} notify={notify} onNeedAuth={() => setTab('auth')} />}
        {tab === 'agent' && <AgentChatPanel user={user} notify={notify} onNeedAuth={() => setTab('auth')} />}
        {tab === 'rag' && <RagPanel user={user} notify={notify} onNeedAuth={() => setTab('auth')} />}
        {tab === 'budget' && <BudgetExpensePanel destinations={destinations} user={user} notify={notify} onNeedAuth={() => setTab('auth')} />}
        {tab === 'weather' && <WeatherSafetyPanel destinations={destinations} />}
        {tab === 'groups' && <GroupTripsPanel user={user} notify={notify} onNeedAuth={() => setTab('auth')} />}
        {tab === 'analytics' && <AnalyticsPanel user={user} onNeedAuth={() => setTab('auth')} />}
        {tab === 'admin' && <AdminPanel notify={notify} />}
      </main>
    </div>
  );
}

function AuthPanel({ onAuth }) {
  const [isReg, setIsReg] = useState(false);
  const [email, setEmail] = useState('demo@travelmate.ai');
  const [password, setPassword] = useState('Demo@123');
  const [fullName, setFullName] = useState('');
  const [homeCity, setHomeCity] = useState('Bengaluru');
  const [lang, setLang] = useState('en');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);

  const performLogin = async (loginEmail, loginPassword) => {
    setErr('');
    setLoading(true);
    try {
      const res = await API('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email: loginEmail, password: loginPassword })
      });
      localStorage.setItem('tm_token', res.access_token);
      localStorage.setItem('tm_user', JSON.stringify(res.user));
      onAuth(res.user);
    } catch (ex) {
      setErr(ex.message);
    } finally {
      setLoading(false);
    }
  };

  const submit = async (e) => {
    e.preventDefault();
    setErr('');
    if (isReg && fullName.trim().length < 2) return setErr('Full Name must be at least 2 characters.');
    if (password.length < 6) return setErr('Password must be at least 6 characters.');
    if (!isReg) return performLogin(email, password);

    setLoading(true);
    try {
      const res = await API('/api/auth/register', {
        method: 'POST',
        body: JSON.stringify({
          email,
          password,
          full_name: fullName.trim(),
          home_city: homeCity.trim() || 'Bengaluru',
          preferred_language: lang,
        })
      });
      localStorage.setItem('tm_token', res.access_token);
      localStorage.setItem('tm_user', JSON.stringify(res.user));
      onAuth(res.user);
    } catch (ex) {
      setErr(ex.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
      <div>
        <h2 className="text-xl font-bold mb-1">{isReg ? 'Create TravelMate Account' : 'Sign In to TravelMate AI'}</h2>
        <p className="text-xs text-slate-500">Secured with Argon2id hashing, JWT authentication & role-based access.</p>
      </div>

      {!isReg && (
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            disabled={loading}
            onClick={() => performLogin('demo@travelmate.ai', 'Demo@123')}
            className="py-2 px-3 rounded-lg bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
          >
            1-Click Demo User
          </button>
          <button
            type="button"
            disabled={loading}
            onClick={() => performLogin('admin@travelmate.ai', 'Admin@123')}
            className="py-2 px-3 rounded-lg bg-slate-800 text-white text-xs font-semibold hover:bg-slate-900"
          >
            1-Click Admin Login
          </button>
        </div>
      )}

      {err && <div className="p-2.5 rounded-lg bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 text-xs">{err}</div>}

      <form onSubmit={submit} className="space-y-3">
        {isReg && (
          <>
            <input className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="Full Name (min 2 chars)" value={fullName} onChange={e => setFullName(e.target.value)} minLength={2} required />
            <div className="grid grid-cols-2 gap-2">
              <input className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="Home City" value={homeCity} onChange={e => setHomeCity(e.target.value)} required />
              <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" value={lang} onChange={e => setLang(e.target.value)}>
                <option value="en">English</option><option value="kn">Kannada</option><option value="hi">Hindi</option>
                <option value="ta">Tamil</option><option value="te">Telugu</option>
              </select>
            </div>
          </>
        )}
        <input className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" type="email" placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} required />
        <input className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" type="password" placeholder="Password (min 6 chars)" value={password} onChange={e => setPassword(e.target.value)} minLength={6} required />
        <button disabled={loading} className="w-full py-2.5 rounded-lg bg-brand-600 text-white font-semibold hover:bg-brand-700 text-sm">
          {loading ? 'Please wait...' : (isReg ? 'Create Account' : 'Sign In')}
        </button>
      </form>
      <button onClick={() => { setIsReg(!isReg); setErr(''); }} className="text-xs text-brand-600 hover:underline">
        {isReg ? 'Already have an account? Sign In' : 'New here? Create an account'}
      </button>
    </div>
  );
}

function DiscoverPanel({ destinations, selectedDest, setSelectedDest, notify }) {
  const [budget, setBudget] = useState(8000);
  const [days, setDays] = useState(3);
  const [category, setCategory] = useState('nature');
  const [algo, setAlgo] = useState('hybrid');
  const [recs, setRecs] = useState([]);
  const [hotels, setHotels] = useState([]);
  const [transport, setTransport] = useState([]);
  const [attractions, setAttractions] = useState([]);
  const [destWeather, setDestWeather] = useState(null);
  const [regionFilter, setRegionFilter] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [fromLoc, setFromLoc] = useState('Bengaluru');
  const [toLoc, setToLoc] = useState('Mysuru');
  const [routeDays, setRouteDays] = useState(3);
  const [routeTravelers, setRouteTravelers] = useState(1);
  const [routeStay, setRouteStay] = useState('hotel');
  const [routeEst, setRouteEst] = useState(null);
  const mapRef = useRef(null);
  const mapInst = useRef(null);

  const runRouteModel = async () => {
    try {
      const res = await API(`/api/travel-options/route-estimate?origin=${encodeURIComponent(fromLoc)}&destination=${encodeURIComponent(toLoc)}&days=${routeDays}&travelers=${routeTravelers}&accommodation_type=${routeStay}`);
      setRouteEst(res);
      notify(`Calculated route & Bus/Train/Flight expenses: ${fromLoc} → ${toLoc}`);
    } catch (e) { notify(e.message); }
  };

  const filteredDests = destinations.filter(d => {
    const matchRegion = regionFilter === 'All' || d.region === regionFilter;
    const q = searchQuery.trim().toLowerCase();
    const matchSearch = !q || d.name.toLowerCase().includes(q) || d.state_or_country.toLowerCase().includes(q);
    return matchRegion && matchSearch;
  });

  const runML = async () => {
    try {
      const res = await API('/api/destinations/recommend', {
        method: 'POST',
        body: JSON.stringify({ budget_inr: Number(budget), days: Number(days), preferred_category: category, algorithm: algo, top_k: 4 })
      });
      setRecs(res.recommendations || []);
      notify(`ML (${algo.toUpperCase()}) generated ${res.recommendations.length} recommendations`);
    } catch (e) { notify(e.message); }
  };

  useEffect(() => {
    if (!selectedDest) return;
    API(`/api/destinations/${selectedDest.id}`).then(d => {
      const attrs = d.attractions || [];
      setAttractions(attrs);
      if (mapRef.current && window.L) {
        if (mapInst.current) mapInst.current.remove();
        const map = window.L.map(mapRef.current).setView([selectedDest.latitude, selectedDest.longitude], 10);
        window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap' }).addTo(map);
        const gLink = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(selectedDest.name + ' tourist places')}`;
        window.L.marker([selectedDest.latitude, selectedDest.longitude]).addTo(map)
          .bindPopup(`<b>${selectedDest.name}</b><br/>Avg Rent: ₹${Math.round(selectedDest.avg_daily_cost_inr * 0.55)}/day<br/><a href="${gLink}" target="_blank">Google Maps & Photos</a>`).openPopup();
        attrs.forEach(a => {
          if (a.latitude && a.longitude) {
            window.L.circleMarker([a.latitude, a.longitude], { radius: 6, color: '#0d9488' }).addTo(map)
              .bindPopup(`<b>${a.name}</b> (${a.category})<br/>Entry: ${a.entry_fee_inr > 0 ? '₹' + a.entry_fee_inr : 'Free'}`);
          }
        });
        mapInst.current = map;
      }
    }).catch(() => {});
    API(`/api/intelligence/weather/${selectedDest.id}`).then(setDestWeather).catch(() => {});
    API(`/api/travel-options/hotels/${selectedDest.id}`).then(d => setHotels(d.hotels || [])).catch(() => {});
    API(`/api/travel-options/transport?destination_name=${encodeURIComponent(selectedDest.name)}`).then(d => setTransport(d.options || [])).catch(() => {});
  }, [selectedDest]);

  return (
    <div className="space-y-6">
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800">
        <h2 className="text-lg font-bold mb-3">ML Destination Recommendation Engine (KNN • Cosine • K-Means • Hybrid)</h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <input type="number" className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={budget} onChange={e => setBudget(e.target.value)} placeholder="Budget ₹" />
          <input type="number" className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={days} onChange={e => setDays(e.target.value)} placeholder="Days" />
          <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={category} onChange={e => setCategory(e.target.value)}>
            <option value="nature">Nature</option><option value="hill_station">Hill Station</option>
            <option value="beach">Beach</option><option value="heritage">Heritage</option><option value="adventure">Adventure</option>
          </select>
          <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={algo} onChange={e => setAlgo(e.target.value)}>
            <option value="hybrid">Hybrid ML</option><option value="knn">KNN</option>
            <option value="cosine">Cosine Similarity</option><option value="kmeans">K-Means Cluster</option>
          </select>
          <button onClick={runML} className="px-4 py-2 rounded-lg bg-brand-600 text-white font-semibold hover:bg-brand-700">Recommend</button>
        </div>
        {recs.length > 0 && (
          <div className="grid md:grid-cols-4 gap-3 mt-4">
            {recs.map(r => (
              <div key={r.id} onClick={() => setSelectedDest(r)} className="cursor-pointer p-3 rounded-xl border border-brand-500/40 bg-brand-50/40 dark:bg-slate-800">
                <div className="flex justify-between items-center">
                  <span className="font-bold">{r.name}</span>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-brand-600 text-white">{r.match_score}%</span>
                </div>
                <p className="text-xs text-slate-500 mt-1">Est: ₹{r.estimated_trip_cost_inr} • Cluster #{r.cluster_id}</p>
                <p className="text-xs mt-1">{r.reason}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <h2 className="text-lg font-bold">Any Location-to-Location Expense Model (Bus • Train • Flight • Complete Rough Budget)</h2>
        <div className="grid grid-cols-2 md:grid-cols-6 gap-2 text-sm">
          <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={fromLoc} onChange={e => setFromLoc(e.target.value)}>
            {destinations.map(d => <option key={`f-${d.id}`} value={d.name}>From: {d.name} ({d.region})</option>)}
          </select>
          <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={toLoc} onChange={e => setToLoc(e.target.value)}>
            {destinations.map(d => <option key={`t-${d.id}`} value={d.name}>To: {d.name} ({d.region})</option>)}
          </select>
          <input type="number" min="1" className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={routeDays} onChange={e => setRouteDays(e.target.value)} placeholder="Days" />
          <input type="number" min="1" className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={routeTravelers} onChange={e => setRouteTravelers(e.target.value)} placeholder="Travelers" />
          <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={routeStay} onChange={e => setRouteStay(e.target.value)}>
            <option value="hostel">Hostel</option><option value="homestay">Homestay</option>
            <option value="hotel">Hotel</option><option value="resort">Resort</option>
          </select>
          <button onClick={runRouteModel} className="px-4 py-2 rounded-lg bg-brand-600 text-white font-semibold hover:bg-brand-700">Calculate Model</button>
        </div>
        {routeEst && (
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/70 space-y-3 text-xs">
            <div className="flex flex-wrap justify-between font-bold text-sm">
              <span>{routeEst.origin.name} ({routeEst.origin.region}) → {routeEst.destination.name} ({routeEst.destination.region})</span>
              <span>Distance: {routeEst.distance_km} km • {routeEst.is_international ? 'International Route' : 'Domestic Route'}</span>
            </div>
            <div className="grid md:grid-cols-3 gap-3">
              {['bus', 'train', 'flight'].map(m => {
                const info = routeEst.transport_models[m];
                const tot = routeEst.total_estimated_trip_cost_by_mode_inr[m];
                return (
                  <div key={m} className="p-3 rounded-xl bg-white dark:bg-slate-900 border dark:border-slate-700">
                    <div className="font-bold uppercase text-brand-600">{m}</div>
                    {info.available ? (
                      <>
                        <div>1-Way / Person: <strong>₹{info.one_way_per_person_inr}</strong> ({info.duration_hours} hrs)</div>
                        <div className="text-slate-500">Range: {info.fare_range_note}</div>
                        <div>Round-Trip ({routeEst.travelers} pax): <strong>₹{info.round_trip_total_inr}</strong></div>
                        <div className="mt-1 text-emerald-600 font-semibold">Full Trip Total: ₹{tot}</div>
                      </>
                    ) : (
                      <div className="text-slate-500 mt-1">{info.note}</div>
                    )}
                  </div>
                );
              })}
            </div>
            <div className="grid grid-cols-2 md:grid-cols-6 gap-2">
              {Object.entries(routeEst.rough_expenses_needed_inr).map(([k, v]) => (
                <div key={k} className="p-2 rounded bg-white dark:bg-slate-900">
                  <div className="text-slate-500">{k.replace(/_/g, ' ')}</div>
                  <div className="font-bold">₹{v}</div>
                </div>
              ))}
            </div>
            {routeEst.expenditure_tiers && (
              <div className="grid md:grid-cols-3 gap-2">
                {Object.values(routeEst.expenditure_tiers).map((tier, idx) => (
                  <div key={idx} className="p-2.5 rounded-lg bg-white dark:bg-slate-900 border dark:border-slate-700">
                    <div className="font-bold">{tier.label}: ₹{tier.per_day_per_person_inr}/day/person</div>
                    <div className="text-slate-500 mt-0.5">{tier.breakdown_tip}</div>
                  </div>
                ))}
              </div>
            )}
            {routeEst.all_hotel_room_options?.length > 0 && (
              <div>
                <div className="font-bold mb-1.5">All Hotels & Rooms ({routeEst.travelers} member{routeEst.travelers > 1 ? 's' : ''} → {routeEst.rooms_needed} room{routeEst.rooms_needed > 1 ? 's' : ''} × {routeEst.nights} night{routeEst.nights > 1 ? 's' : ''})</div>
                <div className="grid md:grid-cols-3 gap-2">
                  {routeEst.all_hotel_room_options.map(h => (
                    <div key={h.id} className="p-2.5 rounded-lg bg-white dark:bg-slate-900 border dark:border-slate-700">
                      <div className="font-semibold">{h.name} ({h.type})</div>
                      <div>₹{h.price_per_room_night_inr}/room/night • Rating: {h.rating}</div>
                      <div className="text-emerald-600 font-bold">Total Stay ({h.rooms_needed}R × {h.nights}N): ₹{h.total_stay_cost_inr}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
            <div className="text-slate-500">ML Regression Prediction ({routeEst.ml_budget_prediction.model_used}): <strong>₹{routeEst.ml_budget_prediction.predicted_total_inr}</strong></div>
          </div>
        )}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {['All', 'Karnataka', 'India', 'World'].map(reg => (
            <button
              key={reg}
              onClick={() => setRegionFilter(reg)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold ${regionFilter === reg ? 'bg-brand-600 text-white' : 'bg-white dark:bg-slate-900 border dark:border-slate-700'}`}
            >
              {reg} ({reg === 'All' ? destinations.length : destinations.filter(d => d.region === reg).length})
            </button>
          ))}
        </div>
        <input
          className="px-3 py-1.5 rounded-lg border dark:bg-slate-900 dark:border-slate-700 text-xs w-64"
          placeholder="Search Karnataka, India, or World..."
          value={searchQuery}
          onChange={e => setSearchQuery(e.target.value)}
        />
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 grid sm:grid-cols-2 gap-4">
          {filteredDests.map(d => (
            <div key={d.id} onClick={() => setSelectedDest(d)} className={`cursor-pointer p-4 rounded-2xl border transition ${selectedDest?.id === d.id ? 'border-brand-600 bg-white dark:bg-slate-900 shadow-md' : 'border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900'}`}>
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-bold text-base">{d.name}</h3>
                  <p className="text-xs text-slate-500">{d.state_or_country} • {d.category}</p>
                </div>
                <span className="text-xs font-semibold px-2 py-1 rounded bg-slate-100 dark:bg-slate-800">₹{d.avg_daily_cost_inr}/day</span>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-300 mt-2">{d.description}</p>
              <div className="mt-2 flex flex-wrap justify-between items-center gap-2 text-xs text-slate-500">
                <span>Avg Room Rent: <strong>₹{Math.round(d.avg_daily_cost_inr * 0.55)}/day</strong></span>
                <span>Best: {d.best_season} • Safety: {d.safety_score}/5</span>
              </div>
              <div className="mt-2">
                <a
                  href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(d.name + ' ' + d.state_or_country + ' tourist places')}`}
                  target="_blank"
                  onClick={e => e.stopPropagation()}
                  className="text-xs text-brand-600 font-semibold hover:underline"
                >
                  View Google Maps & Photos →
                </a>
              </div>
            </div>
          ))}
        </div>

        <div className="space-y-4">
          <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <h3 className="font-bold mb-2">Interactive Map: {selectedDest?.name}</h3>
            <div ref={mapRef} className="h-56 rounded-xl bg-slate-100 dark:bg-slate-800 z-0"></div>
          </div>
          {destWeather?.visit_advisory && (
            <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
              <div className="flex justify-between items-center">
                <h3 className="font-bold text-sm">Visit & Crowd Advisory</h3>
                <span className={`px-2 py-0.5 rounded-full font-semibold ${destWeather.visit_advisory.is_best_time_right_now ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}`}>
                  {destWeather.visit_advisory.visit_verdict}
                </span>
              </div>
              <div><strong>Best Time:</strong> {destWeather.visit_advisory.best_time_to_visit}</div>
              <div><strong>Live Condition:</strong> {destWeather.visit_advisory.current_condition}</div>
              <div className="p-2 rounded-lg bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 text-amber-900 dark:text-amber-200">
                <strong>Crowd Alert:</strong> {destWeather.visit_advisory.crowd_advisory}
              </div>
            </div>
          )}
          <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <h3 className="font-bold mb-2">Famous Tourist Places in {selectedDest?.name}</h3>
            <div className="space-y-2">
              {attractions.map(a => (
                <div key={a.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800 text-xs">
                  <div className="flex justify-between font-semibold"><span>{a.name}</span><span>{a.entry_fee_inr > 0 ? `₹${a.entry_fee_inr}` : 'Free'}</span></div>
                  <div className="text-slate-500">{a.category} • Rating: {a.rating} • {a.description}</div>
                  <a
                    href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(a.name + ' ' + (selectedDest?.name || ''))}`}
                    target="_blank"
                    className="text-brand-600 hover:underline inline-block mt-1"
                  >
                    Google Photos & Map →
                  </a>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <h3 className="font-bold mb-2">Smart Hotel Ranking</h3>
            <div className="space-y-2">
              {hotels.map(h => (
                <div key={h.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800 text-xs">
                  <div className="flex justify-between font-semibold"><span>{h.name}</span><span>₹{h.price_per_night_inr}/night</span></div>
                  <div className="text-slate-500">Score: {h.composite_rank_score} • Rating: {h.rating} • {h.accommodation_type}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border border-slate-200 dark:border-slate-800">
            <h3 className="font-bold mb-2">Transport Intelligence</h3>
            <div className="space-y-2">
              {transport.map(t => (
                <div key={t.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800 text-xs flex justify-between">
                  <span><strong>{t.mode.toUpperCase()}</strong> ({t.duration_hours}h)</span>
                  <span>₹{t.estimated_cost_inr}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function PlannerPanel({ destinations, user, notify, onNeedAuth }) {
  const [origin, setOrigin] = useState('Bengaluru');
  const [destName, setDestName] = useState('Coorg');
  const [budget, setBudget] = useState(8000);
  const [travelers, setTravelers] = useState(1);
  const [transport, setTransport] = useState('bus');
  const [accom, setAccom] = useState('homestay');
  const [planRes, setPlanRes] = useState(null);
  const [trips, setTrips] = useState([]);

  const loadTrips = () => {
    if (!user) return;
    API('/api/trips').then(d => setTrips(d.trips || [])).catch(() => {});
  };
  useEffect(loadTrips, [user]);

  const generate = async (e) => {
    e.preventDefault();
    if (!user) return onNeedAuth();
    const today = new Date();
    const start = new Date(today.getTime() + 5 * 86400000).toISOString().slice(0, 10);
    const end = new Date(today.getTime() + 7 * 86400000).toISOString().slice(0, 10);
    try {
      const res = await API('/api/trips/plan', {
        method: 'POST',
        body: JSON.stringify({
          origin_city: origin, destination_name: destName, start_date: start, end_date: end,
          num_travelers: Number(travelers), total_budget_inr: Number(budget),
          transport_mode: transport, accommodation_type: accom, save_to_db: true
        })
      });
      setPlanRes(res);
      loadTrips();
      notify('AI Itinerary generated and saved!');
    } catch (ex) { notify(ex.message); }
  };

  return (
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4">
        <h2 className="text-lg font-bold">AI-Powered Trip Planner</h2>
        <form onSubmit={generate} className="space-y-3 text-sm">
          <input className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={origin} onChange={e => setOrigin(e.target.value)} placeholder="Origin City" />
          <select className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={destName} onChange={e => setDestName(e.target.value)}>
            {destinations.map(d => <option key={d.id} value={d.name}>{d.name}</option>)}
          </select>
          <input type="number" className="w-full px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={budget} onChange={e => setBudget(e.target.value)} placeholder="Total Budget ₹" />
          <div className="grid grid-cols-2 gap-2">
            <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={transport} onChange={e => setTransport(e.target.value)}>
              <option value="bus">Bus</option><option value="train">Train</option><option value="flight">Flight</option>
            </select>
            <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={accom} onChange={e => setAccom(e.target.value)}>
              <option value="hostel">Hostel</option><option value="homestay">Homestay</option><option value="resort">Resort</option>
            </select>
          </div>
          <button className="w-full py-2.5 rounded-lg bg-brand-600 text-white font-semibold hover:bg-brand-700">Generate 3-Day Itinerary</button>
        </form>

        <div>
          <h3 className="font-bold text-sm mb-2">Your Saved Trips</h3>
          <div className="space-y-2">
            {trips.map(t => (
              <div key={t.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800 text-xs flex justify-between items-center gap-2">
                <div>
                  <div className="font-semibold">{t.title}</div>
                  <div className="text-slate-500">Budget: ₹{t.total_budget_inr} • Est: ₹{t.estimated_cost_inr}</div>
                </div>
                <div className="flex gap-2 items-center">
                  <button
                    onClick={async () => {
                      const nb = prompt('Enter new budget (INR):', t.total_budget_inr);
                      if (!nb) return;
                      const res = await API(`/api/trips/${t.id}/regenerate`, { method: 'POST', body: JSON.stringify({ new_budget_inr: Number(nb) }) });
                      setPlanRes({ trip_id: t.id, plan: res.plan });
                      loadTrips();
                      notify('Itinerary regenerated for updated budget!');
                    }}
                    className="text-emerald-600 underline"
                  >
                    Re-plan
                  </button>
                  <a href={`/api/trips/${t.id}/export`} target="_blank" className="text-brand-600 underline">Export</a>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="lg:col-span-2 bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800">
        {!planRes ? (
          <p className="text-sm text-slate-500">Fill the trip form to generate a route-optimized, weather-aware multi-day itinerary.</p>
        ) : (
          <div className="space-y-4">
            <div className="flex flex-wrap justify-between items-center gap-2 border-b pb-3 dark:border-slate-800">
              <div>
                <h3 className="text-xl font-bold">{planRes.plan.origin_city} → {planRes.plan.destination}</h3>
                <p className="text-xs text-slate-500">Route Optimized: {planRes.plan.route_optimization.total_attraction_distance_km} km • Est Cost: ₹{planRes.plan.estimated_total_inr}</p>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-semibold ${planRes.plan.within_budget ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}`}>
                {planRes.plan.within_budget ? 'Within Budget' : 'Over Budget'}
              </span>
            </div>
            {planRes.plan.days.map(d => (
              <div key={d.day_number} className="p-4 rounded-xl bg-slate-50 dark:bg-slate-800/60 space-y-2">
                <div className="flex justify-between font-bold text-sm">
                  <span>{d.theme}</span>
                  <span>₹{d.estimated_day_cost_inr}</span>
                </div>
                <p className="text-xs text-slate-500">{d.weather_summary}</p>
                <div className="space-y-1.5">
                  {d.activities.map((a, idx) => (
                    <div key={idx} className="text-xs flex justify-between bg-white dark:bg-slate-900 p-2 rounded-lg">
                      <span><strong>{a.time_slot}</strong> — {a.title}</span>
                      <span>₹{a.estimated_cost_inr}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function AgentChatPanel({ user, notify, onNeedAuth }) {
  const [prompt, setPrompt] = useState('Plan a 3-day trip from Bengaluru to Coorg within ₹8,000');
  const [lang, setLang] = useState('en');
  const [agentRes, setAgentRes] = useState(null);
  const [chatInput, setChatInput] = useState('');
  const [messages, setMessages] = useState([]);

  const startVoice = (targetSetter) => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return notify('Voice recognition is supported in Chrome / Edge browsers.');
    const rec = new SR();
    rec.lang = lang === 'en' ? 'en-IN' : `${lang}-IN`;
    rec.onresult = (ev) => {
      const spoken = ev.results?.[0]?.[0]?.transcript || '';
      if (spoken) {
        targetSetter(spoken);
        notify(`Voice captured: "${spoken}"`);
      }
    };
    rec.onerror = () => notify('Voice capture failed or cancelled.');
    rec.start();
  };

  const runAgent = async (approve = false) => {
    if (!user) return onNeedAuth();
    try {
      const res = await API('/api/ai/agent/plan', {
        method: 'POST',
        body: JSON.stringify({ prompt, language: lang, approve_and_save: approve })
      });
      setAgentRes(res);
      notify(approve ? `Trip #${res.saved_trip_id} approved and saved!` : 'Autonomous Agent drafted plan (review & approve)');
    } catch (e) { notify(e.message); }
  };

  const sendChat = async (e) => {
    e.preventDefault();
    if (!user) return onNeedAuth();
    if (!chatInput.trim()) return;
    const msg = chatInput;
    setChatInput('');
    setMessages(m => [...m, { role: 'user', text: msg }]);
    try {
      const res = await API('/api/ai/chat', {
        method: 'POST',
        body: JSON.stringify({ message: msg, language: lang })
      });
      setMessages(m => [...m, { role: 'assistant', text: res.reply, tools: res.tools_used }]);
    } catch (e) { notify(e.message); }
  };

  return (
    <div className="grid lg:grid-cols-2 gap-6">
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <div className="flex justify-between items-center">
          <h2 className="text-lg font-bold">Autonomous AI Travel Agent</h2>
          <select className="text-xs px-2 py-1 rounded border dark:bg-slate-800 dark:border-slate-700" value={lang} onChange={e => setLang(e.target.value)}>
            <option value="en">English</option><option value="kn">Kannada</option><option value="hi">Hindi</option>
            <option value="ta">Tamil</option><option value="te">Telugu</option>
          </select>
        </div>
        <textarea className="w-full p-3 rounded-xl border dark:bg-slate-800 dark:border-slate-700 text-sm" rows={3} value={prompt} onChange={e => setPrompt(e.target.value)} />
        <div className="flex flex-wrap gap-2">
          <button onClick={() => runAgent(false)} className="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold">Run Agent Plan</button>
          <button type="button" onClick={() => startVoice(setPrompt)} className="px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 text-sm">
            🎙 Voice Command
          </button>
          {agentRes && agentRes.requires_approval && (
            <button onClick={() => runAgent(true)} className="px-4 py-2 rounded-lg bg-emerald-600 text-white text-sm font-semibold">Approve & Save Trip</button>
          )}
        </div>
        {agentRes && (
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs space-y-2.5">
            <div className="font-bold">{agentRes.greeting}</div>
            {agentRes.party_summary && (
              <div className="p-2 rounded-lg bg-white dark:bg-slate-900 border dark:border-slate-700">
                <div><strong>Route:</strong> {agentRes.party_summary.origin} → {agentRes.party_summary.destination} ({agentRes.party_summary.distance_km} km)</div>
                <div><strong>Party:</strong> {agentRes.party_summary.num_members} member(s) • {agentRes.party_summary.rooms_needed} room(s) • {agentRes.party_summary.days} days / {agentRes.party_summary.nights} nights</div>
                <div><strong>Group Total:</strong> ₹{agentRes.party_summary.total_group_cost_inr} • <strong>Per Person:</strong> ₹{agentRes.party_summary.per_person_cost_inr} ({agentRes.plan.within_budget ? 'Within Budget' : 'Over Budget'})</div>
                {agentRes.plan?.weather && (
                  <div className="mt-1 text-slate-600 dark:text-slate-300">
                    <strong>Live Weather:</strong> {agentRes.plan.weather.temperature_c}°C, {agentRes.plan.weather.rain_probability}% rain ({agentRes.plan.weather.data_source}) •{' '}
                    <a href={`https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(agentRes.party_summary.destination + ' tourist places')}`} target="_blank" className="text-brand-600 underline">
                      Google Maps & Photos →
                    </a>
                  </div>
                )}
              </div>
            )}
            {agentRes.all_hotel_room_options?.length > 0 && (
              <div>
                <strong>All Hotel & Room Options:</strong>
                <div className="grid gap-1.5 mt-1">
                  {agentRes.all_hotel_room_options.map(h => (
                    <div key={h.id} className="p-2 rounded bg-white dark:bg-slate-900 flex justify-between">
                      <span>{h.name} ({h.rooms_needed}R × {h.nights}N @ ₹{h.price_per_room_night_inr})</span>
                      <strong>₹{h.total_stay_cost_inr}</strong>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {agentRes.all_transport_options && (
              <div>
                <strong>Travel Expenses (Round-Trip for {agentRes.party_summary?.num_members || 1}):</strong>
                <div className="grid grid-cols-3 gap-1.5 mt-1">
                  {['bus', 'train', 'flight'].map(m => (
                    <div key={m} className="p-2 rounded bg-white dark:bg-slate-900">
                      <div className="font-bold uppercase">{m}</div>
                      {agentRes.all_transport_options[m].available ? (
                        <div>₹{agentRes.all_transport_options[m].round_trip_group_inr} ({agentRes.all_transport_options[m].duration_hours}h)</div>
                      ) : <div className="text-slate-400">N/A</div>}
                    </div>
                  ))}
                </div>
              </div>
            )}
            <div>Tools Executed: {agentRes.tools_trace.map(t => t.tool).join(' → ')}</div>
          </div>
        )}
      </div>

      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 flex flex-col h-[420px]">
        <h2 className="text-lg font-bold mb-2">Multilingual AI Travel Chatbot</h2>
        <div className="flex-1 overflow-y-auto space-y-2 mb-3 p-2 bg-slate-50 dark:bg-slate-800/50 rounded-xl">
          {messages.map((m, i) => (
            <div key={i} className={`p-2.5 rounded-xl text-xs whitespace-pre-wrap ${m.role === 'user' ? 'bg-brand-600 text-white ml-8' : 'bg-white dark:bg-slate-800 mr-8'}`}>
              {m.text}
            </div>
          ))}
        </div>
        <form onSubmit={sendChat} className="flex gap-2">
          <input className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" value={chatInput} onChange={e => setChatInput(e.target.value)} placeholder="Ask: Compare Coorg and Chikmagalur, or What if it rains?" />
          <button type="button" onClick={() => startVoice(setChatInput)} className="px-3 py-2 rounded-lg border dark:border-slate-700 text-sm" title="Voice Input">🎙</button>
          <button className="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold">Send</button>
        </form>
      </div>
    </div>
  );
}

function RagPanel({ user, notify, onNeedAuth }) {
  const [docs, setDocs] = useState([]);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);

  const loadDocs = () => {
    if (!user) return;
    API('/api/ai/documents').then(d => setDocs(d.documents || [])).catch(() => {});
  };
  useEffect(loadDocs, [user]);

  const upload = async (e) => {
    if (!user) return onNeedAuth();
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('category', 'travel_guide');
    try {
      const res = await API('/api/ai/documents/upload', { method: 'POST', body: fd });
      notify(`Uploaded & encrypted '${res.filename}' (${res.chunk_count} chunks)`);
      loadDocs();
    } catch (ex) { notify(ex.message); }
  };

  const ask = async (e) => {
    e.preventDefault();
    if (!user) return onNeedAuth();
    try {
      const res = await API('/api/ai/rag/query', { method: 'POST', body: JSON.stringify({ question }) });
      setAnswer(res);
    } catch (ex) { notify(ex.message); }
  };

  return (
    <div className="grid lg:grid-cols-2 gap-6">
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <h2 className="text-lg font-bold">Encrypted Travel Document Vault (PDF / DOCX / TXT)</h2>
        <input type="file" accept=".pdf,.docx,.txt,.md" onChange={upload} className="text-xs" />
        <div className="space-y-2">
          {docs.map(d => (
            <div key={d.id} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs flex justify-between items-start gap-2">
              <div>
                <div className="font-bold">{d.filename} ({d.doc_type.toUpperCase()} • {d.chunk_count} chunks)</div>
                <div className="text-slate-500 mt-1">{d.summary}</div>
              </div>
              <button
                onClick={async () => {
                  await API(`/api/ai/documents/${d.id}`, { method: 'DELETE' });
                  loadDocs();
                  notify('Document deleted');
                }}
                className="text-rose-600 hover:underline shrink-0"
              >
                Delete
              </button>
            </div>
          ))}
        </div>
      </div>
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <h2 className="text-lg font-bold">RAG Document Q&A with Citations</h2>
        <form onSubmit={ask} className="flex gap-2">
          <input className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask a question about your uploaded docs..." required />
          <button className="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold">Ask RAG</button>
        </form>
        {answer && (
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs space-y-2 whitespace-pre-wrap">
            <div>{answer.answer}</div>
            {answer.citations?.length > 0 && (
              <div className="pt-2 border-t dark:border-slate-700">
                <strong>Citations:</strong>
                {answer.citations.map((c, i) => (
                  <div key={i}>• {c.filename} (Chunk #{c.chunk_index}, Score: {c.relevance_score})</div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

function BudgetExpensePanel({ destinations, user, notify, onNeedAuth }) {
  const [destName, setDestName] = useState('Coorg');
  const [days, setDays] = useState(3);
  const [pred, setPred] = useState(null);
  const [trips, setTrips] = useState([]);
  const [tripId, setTripId] = useState('');
  const [expTitle, setExpTitle] = useState('');
  const [expAmount, setExpAmount] = useState('');
  const [expenses, setExpenses] = useState([]);

  useEffect(() => {
    if (!user) return;
    API('/api/trips').then(d => {
      setTrips(d.trips || []);
      if (d.trips?.length) setTripId(d.trips[0].id);
    }).catch(() => {});
  }, [user]);

  useEffect(() => {
    if (!user || !tripId) return;
    API(`/api/budget/expenses/${tripId}`).then(d => setExpenses(d.expenses || [])).catch(() => {});
  }, [user, tripId]);

  const predict = async () => {
    try {
      const res = await API('/api/budget/predict', {
        method: 'POST',
        body: JSON.stringify({ destination_name: destName, days: Number(days), num_travelers: 1, transport_mode: 'bus', accommodation_type: 'homestay' })
      });
      setPred(res);
    } catch (e) { notify(e.message); }
  };

  const addExp = async (e) => {
    e.preventDefault();
    if (!user) return onNeedAuth();
    try {
      const res = await API('/api/budget/expenses', {
        method: 'POST',
        body: JSON.stringify({ trip_id: Number(tripId), title: expTitle, amount_inr: Number(expAmount) })
      });
      setExpTitle(''); setExpAmount('');
      API(`/api/budget/expenses/${tripId}`).then(d => setExpenses(d.expenses || []));
      notify(res.expense.is_anomaly ? `Anomaly Flagged: ${res.expense.anomaly_reason}` : `Categorized as '${res.expense.category}'`);
    } catch (e) { notify(e.message); }
  };

  return (
    <div className="grid lg:grid-cols-2 gap-6">
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <h2 className="text-lg font-bold">ML Budget Prediction System</h2>
        <div className="flex gap-2">
          <select className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={destName} onChange={e => setDestName(e.target.value)}>
            {destinations.map(d => <option key={d.id} value={d.name}>{d.name}</option>)}
          </select>
          <input type="number" className="w-24 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={days} onChange={e => setDays(e.target.value)} />
          <button onClick={predict} className="px-4 py-2 rounded-lg bg-brand-600 text-white font-semibold">Predict</button>
        </div>
        {pred && (
          <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs space-y-1">
            <div className="text-base font-bold">Predicted Total: ₹{pred.predicted_total_inr}</div>
            <div>Model: {pred.model_used} • Per Day: ₹{pred.per_day_inr}</div>
            <div className="grid grid-cols-2 gap-1 pt-2">
              {Object.entries(pred.category_breakdown_inr).map(([k, v]) => (
                <div key={k} className="flex justify-between bg-white dark:bg-slate-900 p-1.5 rounded"><span>{k}</span><span>₹{v}</span></div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
        <h2 className="text-lg font-bold">Smart Expense Manager (ML Auto-Category + Anomaly Detection)</h2>
        {trips.length > 0 && (
          <div className="flex gap-2 items-center">
            <select className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" value={tripId} onChange={e => setTripId(e.target.value)}>
              {trips.map(t => <option key={t.id} value={t.id}>{t.title}</option>)}
            </select>
            <a href={`/api/budget/expenses/${tripId}/export-csv`} target="_blank" className="px-3 py-2 rounded-lg border text-xs font-semibold hover:bg-slate-100 dark:hover:bg-slate-800">
              Export CSV
            </a>
          </div>
        )}
        <div className="text-xs flex items-center gap-2">
          <span>Receipt OCR Parse (.txt):</span>
          <input
            type="file"
            accept=".txt"
            onChange={async (e) => {
              if (!user) return onNeedAuth();
              const f = e.target.files?.[0];
              if (!f) return;
              const fd = new FormData();
              fd.append('file', f);
              try {
                const parsed = await API('/api/budget/expenses/ocr-parse', { method: 'POST', body: fd });
                setExpTitle(parsed.title);
                setExpAmount(String(parsed.amount_inr || ''));
                notify(`OCR extracted ₹${parsed.amount_inr} (${parsed.predicted_category})`);
              } catch (ex) { notify(ex.message); }
            }}
          />
        </div>
        <form onSubmit={addExp} className="flex gap-2">
          <input className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="Expense title (e.g. Auto rickshaw)" value={expTitle} onChange={e => setExpTitle(e.target.value)} required />
          <input type="number" className="w-28 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="₹ Amount" value={expAmount} onChange={e => setExpAmount(e.target.value)} required />
          <button className="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold">Add</button>
        </form>
        <div className="space-y-1.5 max-h-56 overflow-y-auto">
          {expenses.map(e => (
            <div key={e.id} className={`p-2.5 rounded-lg text-xs flex justify-between ${e.is_anomaly ? 'bg-rose-50 dark:bg-rose-950/40 border border-rose-300' : 'bg-slate-50 dark:bg-slate-800'}`}>
              <span><strong>{e.title}</strong> ({e.category}) {e.is_anomaly ? '⚠️ Anomaly' : ''}</span>
              <span className="font-semibold">₹{e.amount_inr}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function WeatherSafetyPanel({ destinations }) {
  const [destId, setDestId] = useState(1);
  const [weather, setWeather] = useState(null);
  const [safety, setSafety] = useState(null);

  useEffect(() => {
    if (!destId) return;
    API(`/api/intelligence/weather/${destId}`).then(setWeather).catch(() => {});
    API(`/api/intelligence/safety/${destId}`).then(setSafety).catch(() => {});
  }, [destId]);

  return (
    <div className="space-y-4">
      <select className="px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700" value={destId} onChange={e => setDestId(e.target.value)}>
        {destinations.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
      </select>
      <div className="grid md:grid-cols-2 gap-6">
        {weather && (
          <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-2">
            <h3 className="font-bold text-lg">Weather Intelligence: {weather.destination}</h3>
            <p className="text-xs text-slate-500">Source: {weather.data_source}</p>
            <div className="text-2xl font-bold">{weather.temperature_c}°C • Rain: {weather.rain_probability}% • Wind: {weather.wind_kmh} km/h</div>
            {weather.heavy_rain_warning && (
              <div className="p-2 rounded-lg bg-rose-50 dark:bg-rose-950/40 border border-rose-300 text-rose-700 dark:text-rose-300 text-xs font-semibold">
                Heavy Rain Warning: Prefer indoor activities listed below.
              </div>
            )}
            {weather.forecast?.length > 0 && (
              <div>
                <strong className="text-xs">5-Day Weather Forecast:</strong>
                <div className="grid grid-cols-5 gap-1.5 mt-1 text-xs">
                  {weather.forecast.map((f, idx) => (
                    <div key={idx} className={`p-2 rounded-lg text-center ${f.rain_alert ? 'bg-amber-50 dark:bg-amber-950/30 border border-amber-300' : 'bg-slate-50 dark:bg-slate-800'}`}>
                      <div className="font-semibold">{f.date.slice(5)}</div>
                      <div>{f.temp_min_c}°–{f.temp_max_c}°</div>
                      <div className="text-slate-500">{f.rain_probability}% rain</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
            {weather.visit_advisory && (
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs space-y-1.5">
                <div className="font-bold text-brand-600">{weather.visit_advisory.visit_verdict}</div>
                <div><strong>Best Time to Visit:</strong> {weather.visit_advisory.best_time_to_visit}</div>
                <div><strong>Condition:</strong> {weather.visit_advisory.current_condition}</div>
                <div className="p-2 rounded bg-amber-50 dark:bg-amber-950/30 text-amber-900 dark:text-amber-200">
                  <strong>Crowd Suggestion:</strong> {weather.visit_advisory.crowd_advisory}
                </div>
              </div>
            )}
            <div className="pt-2">
              <strong className="text-xs">Indoor Rain Alternatives:</strong>
              {weather.rain_alternative_activities?.map(a => (
                <div key={a.id} className="text-xs mt-1 p-2 rounded bg-slate-50 dark:bg-slate-800">{a.name} ({a.category})</div>
              ))}
            </div>
          </div>
        )}
        {safety && (
          <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-2">
            <h3 className="font-bold text-lg">Travel Safety Assistant: {safety.destination}</h3>
            <p className="text-xs">{safety.local_safety_notes}</p>
            <div className="text-xs space-y-1">
              <div><strong>Emergency:</strong> {safety.emergency_contacts.national_emergency} • <strong>Ambulance:</strong> {safety.emergency_contacts.ambulance} • <strong>Tourist:</strong> {safety.emergency_contacts.tourist_helpline}</div>
              {safety.nearby_essential_services.map((s, i) => (
                <div key={i} className="p-2 rounded bg-slate-50 dark:bg-slate-800">{s.type}: {s.name} ({s.distance_km} km)</div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function GroupTripsPanel({ user, notify, onNeedAuth }) {
  const [groups, setGroups] = useState([]);
  const [name, setName] = useState('');
  const [budget, setBudget] = useState(15000);
  const [joinCode, setJoinCode] = useState('');

  const load = () => {
    if (!user) return;
    API('/api/groups').then(d => setGroups(d.groups || [])).catch(() => {});
  };
  useEffect(load, [user]);

  const create = async (e) => {
    e.preventDefault();
    if (!user) return onNeedAuth();
    try {
      await API('/api/groups', { method: 'POST', body: JSON.stringify({ name, shared_budget_inr: Number(budget), proposed_destinations: ['Coorg', 'Chikmagalur', 'Goa'] }) });
      setName(''); load(); notify('Group trip created!');
    } catch (e) { notify(e.message); }
  };

  const join = async () => {
    if (!user) return onNeedAuth();
    try {
      await API(`/api/groups/join/${joinCode}`, { method: 'POST' });
      setJoinCode(''); load(); notify('Joined group trip!');
    } catch (e) { notify(e.message); }
  };

  const vote = async (gid, dest) => {
    try {
      await API(`/api/groups/${gid}/vote`, { method: 'POST', body: JSON.stringify({ destination_name: dest }) });
      load();
    } catch (e) { notify(e.message); }
  };

  return (
    <div className="space-y-6">
      <div className="grid md:grid-cols-2 gap-4 bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800">
        <form onSubmit={create} className="flex gap-2">
          <input className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="New Group Trip Name" value={name} onChange={e => setName(e.target.value)} required />
          <input type="number" className="w-28 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" value={budget} onChange={e => setBudget(e.target.value)} />
          <button className="px-4 py-2 rounded-lg bg-brand-600 text-white text-sm font-semibold">Create</button>
        </form>
        <div className="flex gap-2">
          <input className="flex-1 px-3 py-2 rounded-lg border dark:bg-slate-800 dark:border-slate-700 text-sm" placeholder="Enter Invite Code" value={joinCode} onChange={e => setJoinCode(e.target.value)} />
          <button onClick={join} className="px-4 py-2 rounded-lg bg-slate-800 text-white text-sm font-semibold">Join Group</button>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-4">
        {groups.map(g => (
          <div key={g.id} className="bg-white dark:bg-slate-900 p-5 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-3">
            <div className="flex justify-between">
              <h3 className="font-bold">{g.name}</h3>
              <span className="text-xs px-2 py-1 rounded bg-brand-50 dark:bg-slate-800">Code: {g.invite_code}</span>
            </div>
            <div className="text-xs text-slate-500">Shared Budget: ₹{g.shared_budget_inr} • Per Person Share: ₹{g.per_person_share_inr}</div>
            <div className="flex flex-wrap gap-2">
              {g.proposed_destinations.map(p => (
                <button key={p.name} onClick={() => vote(g.id, p.name)} className="px-3 py-1 rounded-full border text-xs hover:bg-brand-600 hover:text-white">
                  Vote {p.name} ({p.votes})
                </button>
              ))}
            </div>
            <div className="pt-1">
              <a
                href={`https://wa.me/?text=${encodeURIComponent(`Join our TravelMate AI Group Trip "${g.name}"! Invite Code: ${g.invite_code} | Shared Budget: ₹${g.shared_budget_inr} (₹${g.per_person_share_inr}/person). Open http://127.0.0.1:8000`)}`}
                target="_blank"
                className="inline-block px-3 py-1.5 rounded-lg bg-emerald-600 text-white text-xs font-semibold hover:bg-emerald-700"
              >
                Share / Open WhatsApp Group Link →
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function AnalyticsPanel({ user, onNeedAuth }) {
  const [data, setData] = useState(null);
  const chartRef = useRef(null);

  useEffect(() => {
    if (!user) return;
    API('/api/analytics/dashboard').then(d => {
      setData(d);
      if (chartRef.current && window.Chart && d.category_distribution?.length) {
        new window.Chart(chartRef.current, {
          type: 'doughnut',
          data: {
            labels: d.category_distribution.map(c => c.category),
            datasets: [{ data: d.category_distribution.map(c => c.amount_inr), backgroundColor: ['#0d9488', '#3b82f6', '#f59e0b', '#ec4899', '#8b5cf6', '#10b981', '#ef4444'] }]
          }
        });
      }
    }).catch(() => {});
  }, [user]);

  if (!user) return <button onClick={onNeedAuth} className="px-4 py-2 rounded-lg bg-brand-600 text-white">Sign in to view your Travel Analytics</button>;
  if (!data) return <div className="text-sm text-slate-500">Loading analytics...</div>;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border dark:border-slate-800"><div className="text-xs text-slate-500">Total Trips</div><div className="text-2xl font-bold">{data.kpis.total_trips}</div></div>
        <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border dark:border-slate-800"><div className="text-xs text-slate-500">Total Budget</div><div className="text-2xl font-bold">₹{data.kpis.total_budget_inr}</div></div>
        <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border dark:border-slate-800"><div className="text-xs text-slate-500">Actual Expenses</div><div className="text-2xl font-bold">₹{data.kpis.total_actual_expenses_inr}</div></div>
        <div className="bg-white dark:bg-slate-900 p-4 rounded-2xl border dark:border-slate-800"><div className="text-xs text-slate-500">Avg Trip Cost</div><div className="text-2xl font-bold">₹{data.kpis.average_trip_cost_inr}</div></div>
      </div>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border dark:border-slate-800">
          <h3 className="font-bold mb-3">Expense Category Distribution</h3>
          <canvas ref={chartRef}></canvas>
        </div>
        <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border dark:border-slate-800 space-y-3">
          <h3 className="font-bold">Trip History & Budget Comparison (Increased / Decreased)</h3>
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {data.trip_history_comparison?.length ? data.trip_history_comparison.map(t => (
              <div key={t.trip_id} className="p-3 rounded-xl bg-slate-50 dark:bg-slate-800 text-xs flex justify-between items-center gap-2">
                <div>
                  <div className="font-bold">{t.title} ({t.route})</div>
                  <div className="text-slate-500">{t.dates} • Planned: ₹{t.planned_budget_inr} • Est: ₹{t.estimated_cost_inr} • Actual: ₹{t.actual_spent_inr}</div>
                </div>
                <span className={`px-2.5 py-1 rounded-full font-semibold shrink-0 ${t.budget_status === 'Increased' ? 'bg-rose-100 text-rose-800' : 'bg-emerald-100 text-emerald-800'}`}>
                  {t.budget_status} ({t.budget_delta_inr >= 0 ? `+₹${t.budget_delta_inr}` : `-₹${Math.abs(t.budget_delta_inr)}`})
                </span>
              </div>
            )) : <div className="text-xs text-slate-500">No trip history recorded yet.</div>}
          </div>
        </div>
      </div>
    </div>
  );
}

function AdminPanel({ notify }) {
  const [overview, setOverview] = useState(null);
  const load = () => API('/api/admin/overview').then(setOverview).catch(e => notify(e.message));
  useEffect(() => { load(); }, []);

  const toggleRev = async (id) => {
    await API(`/api/admin/reviews/${id}/toggle`, { method: 'PATCH' });
    load();
  };

  if (!overview) return <div className="text-sm">Loading admin dashboard...</div>;
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-3 md:grid-cols-6 gap-3">
        {Object.entries(overview.system_stats).map(([k, v]) => (
          <div key={k} className="bg-white dark:bg-slate-900 p-3 rounded-xl border dark:border-slate-800">
            <div className="text-xs text-slate-500">{k.replace('total_', '').toUpperCase()}</div>
            <div className="text-xl font-bold">{v}</div>
          </div>
        ))}
      </div>
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border dark:border-slate-800">
        <h3 className="font-bold mb-2">ML Model Evaluation Metrics</h3>
        <pre className="text-xs bg-slate-50 dark:bg-slate-800 p-3 rounded-xl overflow-x-auto">{JSON.stringify(overview.ml_model_metrics, null, 2)}</pre>
      </div>
      <div className="bg-white dark:bg-slate-900 p-5 rounded-2xl border dark:border-slate-800">
        <h3 className="font-bold mb-2">Review Moderation</h3>
        <div className="space-y-2">
          {overview.reviews_for_moderation.map(r => (
            <div key={r.id} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800 text-xs flex justify-between items-center">
              <span><strong>{r.author_name}</strong> ({r.sentiment_label}): {r.comment}</span>
              <button onClick={() => toggleRev(r.id)} className="px-2 py-1 rounded bg-slate-900 text-white">{r.is_approved ? 'Hide' : 'Approve'}</button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
