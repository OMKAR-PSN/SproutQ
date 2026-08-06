import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import {
  RefreshCw, Loader2, RotateCcw, AlertCircle,
  Wheat, Milk, Package, Flame, Archive,
  Building2, MapPin, Info, Sparkles, HeartHandshake,
} from 'lucide-react';
import MapView from '../components/MapView';
import { CATEGORY_COLORS } from '../utils/colors';

/* Category meta — icons instead of emojis */
const CATEGORY_META = {
  produce:      { label: 'Produce',      Icon: Wheat    },
  dairy:        { label: 'Dairy',        Icon: Milk     },
  bakery:       { label: 'Bakery',       Icon: Package  },
  cooked_meals: { label: 'Cooked Meals', Icon: Flame    },
  canned_goods: { label: 'Canned Goods', Icon: Archive  },
};

/* Qubit estimate widget */
function QubitMeter({ nSources, nNgos }) {
  const est     = Math.round(nSources * nNgos * 0.65);
  const optimal = nSources === 4 && nNgos === 4;
  const safe    = est <= 20;

  const bg    = optimal ? '#edf7f1' : safe ? '#fffbeb' : '#fff1f2';
  const border= optimal ? '#86efac' : safe ? '#fcd34d' : '#fca5a5';
  const color = optimal ? '#15803d' : safe ? '#b45309' : '#be123c';
  const label = optimal
    ? 'Optimal for QAOA demo'
    : safe
    ? 'Within quantum limit'
    : 'Exceeds QAOA limit — classical only';

  return (
    <div style={{
      background: bg,
      border: `1px solid ${border}`,
      borderRadius: 10,
      padding: '10px 14px',
    }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <span style={{ fontSize: 12, fontWeight: 600, color: '#64748b' }}>
          Estimated Qubits
        </span>
        <span style={{ fontSize: 22, fontWeight: 800, color, fontVariantNumeric: 'tabular-nums' }}>
          ~{est}
        </span>
      </div>
      <p style={{ fontSize: 12, color, marginTop: 2, fontWeight: 500 }}>{label}</p>
      <div style={{
        marginTop: 8, height: 4, borderRadius: 99,
        background: '#e8e2da', overflow: 'hidden',
      }}>
        <div style={{
          height: '100%',
          width: `${Math.min(100, (est / 20) * 100)}%`,
          background: color,
          borderRadius: 99,
          transition: 'width 0.3s ease',
        }} />
      </div>
    </div>
  );
}

/* Empty map state — city SVG illustration */
function EmptyMapState() {
  return (
    <div style={{
      height: '100%', minHeight: 400,
      display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center',
      gap: 20,
      background: '#faf8f5',
    }}>
      <svg width="220" height="140" viewBox="0 0 220 140" fill="none" style={{ opacity: 0.7 }}>
        <rect x="0" y="125" width="220" height="6" rx="3" fill="#e2d9cf"/>
        <rect x="10"  y="80"  width="28" height="45" rx="3" fill="#fed7aa"/>
        <rect x="44"  y="55"  width="32" height="70" rx="3" fill="#fdba74"/>
        <rect x="82"  y="70"  width="24" height="55" rx="3" fill="#fb923c"/>
        <rect x="112" y="48"  width="30" height="77" rx="3" fill="#f97316"/>
        <rect x="148" y="65"  width="26" height="60" rx="3" fill="#fed7aa"/>
        <rect x="180" y="75"  width="28" height="50" rx="3" fill="#fdba74"/>
        {[
          [16,86],[28,86],[16,98],[28,98],
          [50,62],[66,62],[50,74],[66,74],
          [86,78],[86,90],[86,102],
          [118,56],[132,56],[118,68],[132,68],[118,80],[132,80],
          [152,72],[164,72],[152,84],[164,84],
          [184,82],[196,82],[184,94],[196,94],
        ].map(([cx,cy], i) => (
          <rect key={i} x={cx} y={cy} width="6" height="6" rx="1" fill="rgba(255,255,255,0.55)"/>
        ))}
        <circle cx="35"  cy="45" r="7" fill="#e8500a" opacity="0.9"/>
        <circle cx="35"  cy="45" r="3" fill="white"/>
        <line x1="35" y1="51" x2="35" y2="58" stroke="#e8500a" strokeWidth="2.5" opacity="0.9"/>
        <circle cx="125" cy="38" r="7" fill="#e8500a" opacity="0.9"/>
        <circle cx="125" cy="38" r="3" fill="white"/>
        <line x1="125" y1="44" x2="125" y2="51" stroke="#e8500a" strokeWidth="2.5" opacity="0.9"/>
        <g transform="translate(75,25)" opacity="0.9">
          <rect x="-7" y="0" width="14" height="12" rx="2" fill="#1a6b3c"/>
          <polygon points="0,-7 -9,0 9,0" fill="#1a6b3c"/>
          <rect x="-2" y="4" width="4" height="8" fill="white" rx="1"/>
        </g>
        <g transform="translate(168,42)" opacity="0.9">
          <rect x="-7" y="0" width="14" height="12" rx="2" fill="#1a6b3c"/>
          <polygon points="0,-7 -9,0 9,0" fill="#1a6b3c"/>
          <rect x="-2" y="4" width="4" height="8" fill="white" rx="1"/>
        </g>
      </svg>

      <div style={{ textAlign: 'center' }}>
        <p style={{ fontSize: 16, fontWeight: 700, color: '#1e293b', margin: 0 }}>
          Generate Pune Redistribution Scenario
        </p>
        <p style={{ fontSize: 13, color: '#94a3b8', marginTop: 6 }}>
          Set food sources and verified Pune NGOs, then click Generate Instance.
        </p>
      </div>
    </div>
  );
}

export default function SetupScreen({ onNavigate }) {
  const {
    nSources, setNSources,
    nNgos,    setNNgos,
    instance, setInstance,
    setInstanceId,
    puneNgos, needyRequests, weather,
    loadingGenerate, setLoadingGenerate,
    setError, error, clearError,
    resetResults, resetAll,
  } = useApp();

  const [seed, setSeed] = useState('');

  async function handleGenerate() {
    setLoadingGenerate(true);
    setError(null);
    resetResults();
    try {
      const data = await api.generateInstance(
        nSources, nNgos,
        seed !== '' ? parseInt(seed) : undefined,
        'pune'
      );
      setInstance(data);
      setInstanceId(data.instance_id);
    } catch (e) {
      const msg = e.message?.toLowerCase();
      if (msg?.includes('failed to fetch') || msg?.includes('networkerror')) {
        setError('Cannot reach the API server (localhost:8000). Start the FastAPI backend first.');
      } else {
        setError(e.message);
      }
    } finally {
      setLoadingGenerate(false);
    }
  }

  function handleReset() { setSeed(''); resetAll(); }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20, height: '100%' }}>
      {/* Page header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 2 }}>
            <span style={{
              background: '#e0f2fe', color: '#0369a1',
              padding: '2px 8px', borderRadius: 99,
              fontSize: 11, fontWeight: 700,
            }}>
              Priority City #1: Pune, Maharashtra
            </span>
          </div>
          <h2 style={{
            fontFamily: "'Plus Jakarta Sans', sans-serif",
            fontSize: 22, fontWeight: 800, color: '#1e293b',
            letterSpacing: '-0.03em', margin: 0,
          }}>
            Generate Pune Redistribution Scenario
          </h2>
          <p style={{ fontSize: 13, color: '#94a3b8', marginTop: 4 }}>
            Define a food redistribution scenario across Pune and inspect real-time geographic distribution.
          </p>
        </div>
        {instance && (
          <button onClick={handleReset} className="btn-ghost" style={{ gap: 7 }}>
            <RotateCcw size={14} />
            Reset
          </button>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="animate-fade-up" style={{
          display: 'flex', gap: 12, padding: '12px 16px',
          background: '#fff1f2', border: '1px solid #fca5a5',
          borderRadius: 10, color: '#be123c',
        }}>
          <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 1 }} />
          <div style={{ flex: 1 }}>
            <p style={{ fontWeight: 700, margin: 0, fontSize: 13 }}>Connection error</p>
            <p style={{ fontSize: 12, marginTop: 3 }}>{error}</p>
          </div>
          <button onClick={clearError} style={{ color: '#fca5a5', background: 'none', border: 'none', cursor: 'pointer', fontSize: 18, lineHeight: 1 }}>×</button>
        </div>
      )}

      <div style={{ display: 'flex', gap: 20, flex: 1, minHeight: 0 }}>
        {/* ── Control panel ── */}
        <div className="card" style={{ width: 290, flexShrink: 0, display: 'flex', flexDirection: 'column', gap: 18 }}>
          {/* Sources slider */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
              <label style={{ fontSize: 13, fontWeight: 600, color: '#1e293b' }}>Food Sources</label>
              <span style={{ fontSize: 16, fontWeight: 800, color: '#e8500a' }}>{nSources}</span>
            </div>
            <input type="range" min={3} max={6} step={1} value={nSources}
              onChange={e => setNSources(Number(e.target.value))}
              style={{ width: '100%' }} />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#94a3b8', marginTop: 4 }}>
              <span>3</span><span>6</span>
            </div>
          </div>

          {/* NGOs slider */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
              <label style={{ fontSize: 13, fontWeight: 600, color: '#1e293b' }}>NGO Recipient Hubs</label>
              <span style={{ fontSize: 16, fontWeight: 800, color: '#1a6b3c' }}>{nNgos}</span>
            </div>
            <input type="range" min={3} max={6} step={1} value={nNgos}
              onChange={e => setNNgos(Number(e.target.value))}
              style={{ width: '100%' }} />
            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: '#94a3b8', marginTop: 4 }}>
              <span>3</span><span>6</span>
            </div>
          </div>

          {/* Live qubit meter */}
          <QubitMeter nSources={nSources} nNgos={nNgos} />

          {/* Seed */}
          <div>
            <label style={{ fontSize: 13, fontWeight: 600, color: '#1e293b', display: 'block', marginBottom: 6 }}>
              Random Seed <span style={{ fontWeight: 400, color: '#94a3b8' }}>(optional)</span>
            </label>
            <input
              type="number" value={seed}
              onChange={e => setSeed(e.target.value)}
              placeholder="e.g. 42 for reproducible demo"
              style={{
                width: '100%', border: '1px solid #e8e2da', borderRadius: 8,
                padding: '8px 12px', fontSize: 13, color: '#1e293b',
                background: 'white', outline: 'none', boxSizing: 'border-box',
              }}
            />
          </div>

          {/* Generate button */}
          <button
            onClick={handleGenerate}
            disabled={loadingGenerate}
            className="btn-primary"
            style={{ width: '100%', justifyContent: 'center', padding: '11px 0', fontSize: 14 }}
          >
            {loadingGenerate
              ? <><Loader2 size={16} style={{ animation: 'spin 1s linear infinite' }} /> Generating…</>
              : <><RefreshCw size={16} /> {instance ? 'Regenerate Pune Scenario' : 'Generate Pune Instance'}</>
            }
          </button>

          {/* Legend */}
          {instance && (
            <div style={{ borderTop: '1px solid #e8e2da', paddingTop: 14 }}>
              <p className="section-label" style={{ marginBottom: 8 }}>Map Elements</p>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: '#475569' }}>
                  <div style={{ width: 16, height: 16, borderRadius: 3, background: '#1a6b3c', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Building2 size={10} color="white" />
                  </div>
                  Verified Pune NGO Center
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: '#475569' }}>
                  <div style={{ width: 16, height: 16, borderRadius: '50%', background: '#e8500a', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Wheat size={10} color="white" />
                  </div>
                  Food Supplier / Donor
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12, color: '#475569' }}>
                  <div style={{ width: 16, height: 16, borderRadius: '50%', background: '#0284c7', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <HeartHandshake size={10} color="white" />
                  </div>
                  Needy User Request Pin
                </div>
              </div>
            </div>
          )}
        </div>

        {/* ── Map ── */}
        <div className="card" style={{ flex: 1, minHeight: 0, padding: 6, overflow: 'hidden' }}>
          {!instance ? (
            <EmptyMapState />
          ) : (
            <div style={{ height: '100%', minHeight: 400, borderRadius: 10, overflow: 'hidden' }}>
              <MapView
                instance={instance}
                allNgos={puneNgos}
                needyRequests={needyRequests}
                weather={weather}
                showAllPuneNgos={false}
              />
            </div>
          )}
        </div>
      </div>

      {/* Instance summary */}
      {instance && (
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <span className="badge badge-green">
            {instance.sources.length} Pune Sources
          </span>
          <span className="badge badge-orange">
            {instance.ngos.length} Pune NGOs
          </span>
          <span className="badge badge-gray">
            {instance.vehicles?.length ?? 0} vehicles
          </span>
          <span style={{ fontSize: 11, color: '#94a3b8', fontFamily: 'monospace' }}>
            instance: {instance.instance_id?.slice(0, 8)}
          </span>
        </div>
      )}
    </div>
  );
}
