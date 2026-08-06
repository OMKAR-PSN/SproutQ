import { useEffect, useState } from 'react';
import {
  MapContainer, TileLayer, Marker, Polyline, Tooltip, Popup, useMap, Circle, CircleMarker, ZoomControl,
} from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { getCategoryColor, CLASSICAL_COLOR, QUANTUM_COLOR } from '../utils/colors';
import { Phone, Building2, MapPin, HeartHandshake, Utensils, AlertCircle, Eye, EyeOff, Layers } from 'lucide-react';

/* ── SVG & Custom DivIcons ───────────────────────────────────────── */
const SOURCE_SVG = `<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2"
  stroke-linecap="round" stroke-linejoin="round">
  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/>
  <circle cx="12" cy="10" r="3" fill="white" stroke="none"/>
</svg>`;

const NGO_SVG = `<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2"
  stroke-linecap="round" stroke-linejoin="round">
  <path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
  <polyline points="9,22 9,12 15,12 15,22"/>
</svg>`;

const CATEGORY_LABEL = {
  produce:      'Fresh Produce',
  dairy:        'Dairy Products',
  bakery:       'Bakery & Breads',
  cooked_meals: 'Cooked Meals',
  canned_goods: 'Canned Goods',
};

const SUPPLIER_TYPE_META = {
  wedding:     { label: 'Wedding Banquet', icon: '💒', color: '#f59e0b', gradient: 'linear-gradient(135deg, #f59e0b, #d97706)' },
  restaurant:  { label: 'Restaurant / Hotel', icon: '🍽️', color: '#ea580c', gradient: 'linear-gradient(135deg, #ea580c, #c2410c)' },
  corporate:   { label: 'Corporate IT Pantry', icon: '🏢', color: '#0284c7', gradient: 'linear-gradient(135deg, #0284c7, #0369a1)' },
  bakery:      { label: 'Commercial Bakery', icon: '🥐', color: '#d97706', gradient: 'linear-gradient(135deg, #d97706, #b45309)' },
  supermarket: { label: 'Supermarket / Mandi', icon: '🛒', color: '#059669', gradient: 'linear-gradient(135deg, #059669, #047857)' },
  dairy:       { label: 'Dairy Cooperative', icon: '🥛', color: '#0891b2', gradient: 'linear-gradient(135deg, #0891b2, #0e7490)' },
  individual:  { label: 'Citizen / Society', icon: '👤', color: '#8b5cf6', gradient: 'linear-gradient(135deg, #8b5cf6, #6d28d9)' },
};

/* ── DivIcon factories ───────────────────────────────────────────── */
function makeSourceIcon(category) {
  const color = getCategoryColor(category);
  return L.divIcon({
    className: '',
    iconSize: [32, 32],
    iconAnchor: [16, 16],
    popupAnchor: [0, -20],
    html: `<div class="map-source-pin" style="background:${color};">${SOURCE_SVG}</div>`,
  });
}

function makeSupplierIcon(type = 'restaurant', status = 'pending_pickup') {
  const meta = SUPPLIER_TYPE_META[type] || SUPPLIER_TYPE_META.restaurant;
  const isPulsing = status === 'pending_pickup' || status === 'ngo_dispatched';
  return L.divIcon({
    className: '',
    iconSize: [38, 38],
    iconAnchor: [19, 19],
    popupAnchor: [0, -22],
    html: `
      <div style="position:relative;width:38px;height:38px;display:flex;align-items:center;justify-content:center;">
        ${isPulsing ? `<div style="position:absolute;inset:-4px;border-radius:50%;background:${meta.color};opacity:0.4;animation:ping 2s cubic-bezier(0, 0, 0.2, 1) infinite;"></div>` : ''}
        <div style="position:relative;width:34px;height:34px;border-radius:50%;background:${meta.gradient};border:2.5px solid white;box-shadow:0 4px 14px rgba(0,0,0,0.3);display:flex;align-items:center;justify-content:center;font-size:16px;">
          ${meta.icon}
        </div>
      </div>
    `,
  });
}

function makeNgoIcon(demand_kg = 100, isVerifiedAll = false) {
  const size = Math.max(28, Math.min(40, 28 + ((demand_kg - 30) / 120) * 12));
  const bgColor = isVerifiedAll ? '#166534' : '#1a6b3c';
  return L.divIcon({
    className: '',
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -size / 2 - 4],
    html: `<div class="map-ngo-pin" style="width:${size}px;height:${size}px;background:${bgColor};box-shadow:0 3px 10px rgba(22,101,52,0.4);">${NGO_SVG}</div>`,
  });
}

function makeUserNeedIcon() {
  return L.divIcon({
    className: '',
    iconSize: [36, 36],
    iconAnchor: [18, 18],
    popupAnchor: [0, -22],
    html: `
      <div style="position:relative;width:36px;height:36px;display:flex;align-items:center;justify-content:center;">
        <div style="position:absolute;inset:0;border-radius:50%;background:#38bdf8;opacity:0.6;animation:ping 1.5s cubic-bezier(0, 0, 0.2, 1) infinite;"></div>
        <div style="position:relative;width:30px;height:30px;border-radius:50%;background:#0284c7;border:2.5px solid white;box-shadow:0 4px 12px rgba(2,132,199,0.5);display:flex;align-items:center;justify-content:center;">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" fill="white"/></svg>
        </div>
      </div>
    `,
  });
}

/* ── Auto-fit bounds ─────────────────────────────────────────────── */
function FitBounds({ instance, allNgos, needyRequests, supplierDonations }) {
  const map = useMap();
  useEffect(() => {
    const pts = [];
    if (instance?.sources) {
      instance.sources.forEach(s => pts.push([s.lat, s.lon]));
    }
    if (instance?.ngos) {
      instance.ngos.forEach(n => pts.push([n.lat, n.lon]));
    } else if (allNgos?.length) {
      allNgos.forEach(n => pts.push([n.lat, n.lon]));
    }
    if (needyRequests?.length) {
      needyRequests.forEach(r => {
        if (r.lat && r.lon) pts.push([r.lat, r.lon]);
      });
    }
    if (supplierDonations?.length) {
      supplierDonations.forEach(d => {
        if (d.lat && d.lon) pts.push([d.lat, d.lon]);
      });
    }

    if (pts.length) {
      map.fitBounds(pts, { padding: [40, 40], maxZoom: 14 });
    }
  }, [instance, allNgos, needyRequests, supplierDonations, map]);
  return null;
}

function buildCoordMap(instance, allNgos, needyRequests, supplierDonations) {
  const m = {};
  if (instance?.sources) instance.sources.forEach(s => { m[s.id] = [s.lat, s.lon]; });
  if (instance?.ngos) instance.ngos.forEach(n => { m[n.id] = [n.lat, n.lon]; });
  if (allNgos) allNgos.forEach(n => { m[n.id] = [n.lat, n.lon]; });
  if (needyRequests) needyRequests.forEach(r => { m[r.id] = [r.lat, r.lon]; });
  if (supplierDonations) supplierDonations.forEach(d => { m[d.id] = [d.lat, d.lon]; });
  return m;
}

/* ── Staggered polylines ─────────────────────────────────────────── */
function AnimatedLines({ assignments, color, dashArray, prefix, coordMap, label }) {
  const [visible, setVisible] = useState([]);

  useEffect(() => {
    setVisible([]);
    if (!assignments?.length) return;
    const timers = assignments.map((_, i) =>
      setTimeout(() => setVisible(prev => [...prev, i]), i * 140)
    );
    return () => timers.forEach(clearTimeout);
  }, [assignments]);

  if (!assignments) return null;

  return assignments.map((a, i) => {
    if (!visible.includes(i)) return null;
    const src = coordMap[a.source];
    const dst = coordMap[a.ngo];
    if (!src || !dst) return null;
    return (
      <Polyline
        key={`${prefix}-${i}`}
        positions={[src, dst]}
        pathOptions={{
          color,
          weight: 3.5,
          opacity: 0.85,
          ...(dashArray ? { dashArray } : {}),
        }}
      >
        <Tooltip sticky>
          <span style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 12 }}>
            <strong>{label}:</strong> {a.source} &rarr; {a.ngo}
            {a.kg ? ` · ${a.kg} kg` : ''}
            {a.distance_km ? ` (${a.distance_km} km)` : ''}
          </span>
        </Tooltip>
      </Polyline>
    );
  });
}

/* ── Main MapView ─────────────────────────────────────────────────── */
export default function MapView({
  instance,
  allNgos = [],
  needyRequests = [],
  supplierDonations = [],
  classicalResult,
  quantumResult,
  weather,
  showAllPuneNgos = true,
}) {
  const [showMicroZones, setShowMicroZones] = useState(true);
  const [showSupplierRoutes, setShowSupplierRoutes] = useState(true);
  const coordMap = buildCoordMap(instance, allNgos, needyRequests, supplierDonations);
  // Default to Pune center
  const center = [18.5204, 73.8567];

  // Pick NGOs to display: either instance ngos or all verified Pune NGOs
  const ngosToDisplay = (instance?.ngos && !showAllPuneNgos) ? instance.ngos : (allNgos.length > 0 ? allNgos : instance?.ngos || []);
  const sourcesToDisplay = instance?.sources || [];

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', minHeight: 450, borderRadius: 16, overflow: 'hidden' }}>
      <MapContainer
        center={center}
        zoom={12}
        style={{ height: '100%', width: '100%', minHeight: 450 }}
        scrollWheelZoom
        zoomControl={false}
      >
        <ZoomControl position="bottomright" />
        <TileLayer
          attribution='&copy; <a href="https://carto.com/">CARTO</a> &copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
          url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
          subdomains="abcd"
          maxZoom={19}
        />

        <FitBounds
          instance={instance}
          allNgos={allNgos}
          needyRequests={needyRequests}
          supplierDonations={supplierDonations}
        />

        {/* 0. Pune Micro-Zones Risk & Vulnerability Circles */}
        {showMicroZones && weather?.micro_zones?.map((zone) => (
          <Circle
            key={zone.zone_id}
            center={[zone.lat, zone.lon]}
            radius={2200}
            pathOptions={{
              color: zone.risk_color,
              fillColor: zone.risk_color,
              fillOpacity: zone.risk_level === 'HIGH' ? 0.18 : 0.08,
              weight: zone.risk_level === 'HIGH' ? 2.5 : 1.5,
              dashArray: zone.risk_level === 'HIGH' ? '6 4' : undefined,
            }}
          >
            <Popup>
              <div style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 13, minWidth: 220, padding: 2 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 }}>
                  <strong style={{ fontSize: 13, color: '#0f172a' }}>{zone.name}</strong>
                  <span style={{ background: zone.risk_color, color: 'white', fontSize: 10, fontWeight: 700, padding: '2px 6px', borderRadius: 99 }}>
                    {zone.risk_level}
                  </span>
                </div>
                <div style={{ color: '#475569', fontSize: 12, lineHeight: 1.4 }}>
                  <div><strong>Vulnerability Score:</strong> {zone.risk_score} / 100</div>
                  <div><strong>Transit Delay Penalty:</strong> +{zone.transit_delay_pct}% delay</div>
                  <div style={{ marginTop: 4 }}><strong>Bottlenecks:</strong> {zone.waterlog_susceptibility}</div>
                  <div style={{ marginTop: 6, padding: '4px 6px', background: '#f8fafc', borderRadius: 6, border: '1px solid #e2e8f0', fontSize: 11 }}>
                    <strong>Priority Strategy:</strong> {zone.priority_focus}
                  </div>
                </div>
              </div>
            </Popup>
            <Tooltip sticky>
              <span style={{ fontSize: 11, fontWeight: 700 }}>
                {zone.name} ({zone.risk_level} Risk &bull; +{zone.transit_delay_pct}% delay)
              </span>
            </Tooltip>
          </Circle>
        ))}

        {/* 1. Food Source / Donor Markers */}
        {sourcesToDisplay.map(s => (
          <Marker key={s.id} position={[s.lat, s.lon]} icon={makeSourceIcon(s.category)}>
            <Popup>
              <div style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 13, minWidth: 200, padding: 2 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                  <span style={{
                    width: 8, height: 8, borderRadius: '50%',
                    background: getCategoryColor(s.category),
                  }} />
                  <strong style={{ fontSize: 14, color: '#0f172a' }}>{s.name}</strong>
                </div>
                <div style={{ color: '#475569', fontSize: 12, lineHeight: 1.5 }}>
                  <div><strong>Surplus Category:</strong> {CATEGORY_LABEL[s.category] || s.category}</div>
                  <div><strong>Available:</strong> {s.quantity_kg} kg</div>
                  <div><strong>Expiry Window:</strong> {s.expiry_hours} hours</div>
                  <div><strong>Locality:</strong> {s.locality || 'Pune'}</div>
                </div>
              </div>
            </Popup>
          </Marker>
        ))}

        {/* 2. All Verified Pune NGOs Markers */}
        {ngosToDisplay.map(n => (
          <Marker
            key={n.id}
            position={[n.lat, n.lon]}
            icon={makeNgoIcon(n.demand_kg, true)}
          >
            <Popup>
              <div style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 13, minWidth: 220, padding: 2 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                  <Building2 size={16} className="text-forest-600" />
                  <strong style={{ fontSize: 14, color: '#0f172a' }}>{n.name}</strong>
                </div>
                <div style={{ color: '#475569', fontSize: 12, lineHeight: 1.5, marginTop: 4 }}>
                  <div><strong>Locality:</strong> {n.locality}</div>
                  <div><strong>Address:</strong> {n.address || 'Pune Network Center'}</div>
                  <div><strong>Demand Need:</strong> {n.demand_kg} kg</div>
                  <div><strong>Storage Capacity:</strong> {n.storage_capacity_kg || n.demand_kg * 1.5} kg</div>
                  <div><strong>Beneficiaries:</strong> {n.beneficiaries || 200}+ people fed</div>
                  <div><strong>Accepted:</strong> {n.accepted_categories?.join(', ')}</div>
                  {n.contact && (
                    <div style={{ marginTop: 4, color: '#1a6b3c', fontWeight: 600 }}>
                      <Phone size={12} style={{ display: 'inline', marginRight: 4 }} />
                      {n.contact}
                    </div>
                  )}
                </div>
              </div>
            </Popup>
          </Marker>
        ))}

        {/* 3. Food Suppliers & Large Donors (Weddings, Restaurants, Corporates) */}
        {supplierDonations.map(d => {
          const typeMeta = SUPPLIER_TYPE_META[d.supplier_type] || SUPPLIER_TYPE_META.restaurant;
          return (
            <Marker
              key={d.id}
              position={[d.lat, d.lon]}
              icon={makeSupplierIcon(d.supplier_type, d.status)}
            >
              <Popup>
                <div style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 13, minWidth: 240, padding: 4 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                    <span style={{ fontSize: 18 }}>{typeMeta.icon}</span>
                    <div>
                      <strong style={{ fontSize: 14, color: '#0f172a', display: 'block' }}>{d.supplier_name}</strong>
                      <span style={{ fontSize: 11, color: typeMeta.color, fontWeight: 700 }}>{typeMeta.label}</span>
                    </div>
                  </div>
                  <div style={{ background: '#f8fafc', padding: '6px 8px', borderRadius: 6, marginBottom: 6, border: '1px solid #e2e8f0', fontSize: 12 }}>
                    <div style={{ color: '#0f172a', fontWeight: 700 }}>🍲 {d.dish_name || 'Food Surplus'}</div>
                    <div style={{ color: '#475569', marginTop: 2 }}>
                      <strong>{d.quantity_kg} kg</strong> &bull; ~{d.servings_count || d.quantity_kg * 2} portions
                      <span style={{ marginLeft: 6, color: '#16a34a', fontWeight: 700 }}>₹{d.food_value_inr?.toLocaleString('en-IN') || 0}</span>
                    </div>
                  </div>
                  <div style={{ color: '#475569', fontSize: 12, lineHeight: 1.5 }}>
                    <div><strong>Locality:</strong> {d.locality} ({d.address})</div>
                    <div><strong>Shelf Life:</strong> {d.expiry_hours}h window</div>
                    {d.contact_person && <div><strong>Contact:</strong> {d.contact_person} ({d.contact_phone})</div>}
                    {d.assigned_ngo && (
                      <div style={{ marginTop: 6, padding: '6px 8px', background: '#ecfdf5', borderRadius: 6, border: '1px solid #a7f3d0' }}>
                        <div style={{ color: '#047857', fontWeight: 700, fontSize: 11 }}>🎯 CONNECTED NEAREST NGO:</div>
                        <div style={{ color: '#065f46', fontWeight: 600, fontSize: 12 }}>{d.assigned_ngo.name}</div>
                        <div style={{ color: '#047857', fontSize: 11 }}>
                          {d.assigned_ngo.distance_km} km away &bull; ETA: ~{d.assigned_ngo.eta_minutes || 15} mins
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </Popup>
            </Marker>
          );
        })}

        {/* 4. Direct Supplier-to-NGO Dispatch Lines */}
        {showSupplierRoutes && supplierDonations.map((d, idx) => {
          if (!d.assigned_ngo || !d.lat || !d.lon) return null;
          const ngoCoord = coordMap[d.assigned_ngo.id] || [d.assigned_ngo.lat, d.assigned_ngo.lon];
          if (!ngoCoord || !ngoCoord[0]) return null;

          const isDispatched = d.status === 'ngo_dispatched';
          const isReceived = d.status === 'received_at_hub' || d.status === 'distributed';
          const lineColor = isReceived ? '#10b981' : isDispatched ? '#0ea5e9' : '#f59e0b';

          return (
            <Polyline
              key={`supplier-route-${d.id || idx}`}
              positions={[[d.lat, d.lon], ngoCoord]}
              pathOptions={{
                color: lineColor,
                weight: 3.5,
                dashArray: isDispatched ? '6 4' : '4 4',
                opacity: 0.85,
              }}
            >
              <Tooltip sticky>
                <span style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 12 }}>
                  <strong>{d.supplier_name}</strong> &rarr; <strong>{d.assigned_ngo.name}</strong>
                  <br />
                  📦 {d.quantity_kg} kg (~{d.servings_count || d.quantity_kg * 2} meals) &bull; ₹{d.food_value_inr?.toLocaleString('en-IN') || 0}
                  <br />
                  📍 {d.assigned_ngo.distance_km} km &bull; Status: {d.status?.replace('_', ' ').toUpperCase()}
                </span>
              </Tooltip>
            </Polyline>
          );
        })}

        {/* 5. Needy User-Input Pinned Requests */}
        {needyRequests.map(r => (
          <Marker
            key={r.id}
            position={[r.lat, r.lon]}
            icon={makeUserNeedIcon()}
          >
            <Popup>
              <div style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 13, minWidth: 220, padding: 2 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                  <HeartHandshake size={16} className="text-sky-600" />
                  <strong style={{ fontSize: 14, color: '#0284c7' }}>Needy Food Request</strong>
                </div>
                <div style={{ color: '#475569', fontSize: 12, lineHeight: 1.5 }}>
                  <div><strong>Requester:</strong> {r.requester_name}</div>
                  <div><strong>Portion / Need:</strong> {r.servings_or_kg} kg ({CATEGORY_LABEL[r.category] || r.category})</div>
                  <div><strong>Locality:</strong> {r.locality}</div>
                  <div><strong>Urgency:</strong> Level {r.urgency} / 3</div>
                  {r.closest_ngo && (
                    <div style={{ marginTop: 6, padding: '6px 8px', background: '#f0fdf4', borderRadius: 6, border: '1px solid #bbf7d0' }}>
                      <strong style={{ color: '#166534', display: 'block' }}>Matched Relief Hub:</strong>
                      <span style={{ fontSize: 11, color: '#15803d' }}>
                        {r.closest_ngo.name} ({r.closest_ngo.distance_km} km away)
                      </span>
                    </div>
                  )}
                </div>
              </div>
            </Popup>
          </Marker>
        ))}

        {/* 6. Routes: Direct Needy User to NGO dispatch lines */}
        {needyRequests.map((r, idx) => {
          if (!r.closest_ngo || !r.lat || !r.lon) return null;
          const ngoCoord = coordMap[r.closest_ngo.id];
          if (!ngoCoord) return null;
          return (
            <Polyline
              key={`needy-link-${idx}`}
              positions={[[r.lat, r.lon], ngoCoord]}
              pathOptions={{
                color: '#0284c7',
                weight: 2.5,
                dashArray: '4 4',
                opacity: 0.8,
              }}
            >
              <Tooltip sticky>
                <span style={{ fontFamily: 'Plus Jakarta Sans, sans-serif', fontSize: 12 }}>
                  <strong>Needy Relief Route:</strong> {r.closest_ngo.name} &rarr; {r.requester_name} ({r.closest_ngo.distance_km} km)
                </span>
              </Tooltip>
            </Polyline>
          );
        })}

        {/* 7. Classical ILP routes — solid green */}
        <AnimatedLines
          assignments={classicalResult?.assignments}
          color={CLASSICAL_COLOR}
          prefix="cl"
          coordMap={coordMap}
          label="Classical ILP"
        />

        {/* 8. Quantum QAOA routes — dashed purple */}
        <AnimatedLines
          assignments={quantumResult?.assignments}
          color={QUANTUM_COLOR}
          dashArray="8 5"
          prefix="qm"
          coordMap={coordMap}
          label="QAOA Circuit"
        />
      </MapContainer>

      {/* Map Weather Overlay Alert Badge */}
      {weather && (
        <div style={{
          position: 'absolute', top: 12, right: 12, zIndex: 500,
          background: 'rgba(255, 255, 255, 0.92)',
          backdropFilter: 'blur(8px)',
          border: '1px solid rgba(226, 232, 240, 0.9)',
          borderRadius: 10, padding: '8px 14px',
          boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
          display: 'flex', alignItems: 'center', gap: 10,
          pointerEvents: 'auto',
        }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12, fontWeight: 700, color: '#0f172a' }}>
              <span>📍 Pune Metro</span>
              <span style={{ color: '#94a3b8' }}>&bull;</span>
              <span>{weather.temperature_c}°C ({weather.condition || 'Clear'})</span>
            </div>
            <div style={{ fontSize: 11, color: weather.spoilage_multiplier > 1.3 ? '#e11d48' : '#16a34a', fontWeight: 600 }}>
              Spoilage Rate: {weather.spoilage_multiplier}x &bull; Rain Delay: +{Math.round((weather.transit_delay_multiplier - 1.0) * 100)}%
            </div>
          </div>
        </div>
      )}

      {/* Map Layer Controls */}
      <div style={{
        position: 'absolute', top: 12, left: 12, zIndex: 500,
        display: 'flex', flexDirection: 'column', gap: 6,
      }}>
        {weather?.micro_zones?.length > 0 && (
          <button
            onClick={() => setShowMicroZones(v => !v)}
            style={{
              background: showMicroZones ? '#0f172a' : 'rgba(255, 255, 255, 0.92)',
              color: showMicroZones ? 'white' : '#334155',
              border: '1px solid rgba(226, 232, 240, 0.9)',
              borderRadius: 8, padding: '6px 10px',
              boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
              fontSize: 11, fontWeight: 700,
              cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 5,
            }}
          >
            <Layers size={13} />
            <span>{showMicroZones ? 'Hide' : 'Show'} Weather Micro-Zones</span>
          </button>
        )}

        {supplierDonations?.length > 0 && (
          <button
            onClick={() => setShowSupplierRoutes(v => !v)}
            style={{
              background: showSupplierRoutes ? '#d97706' : 'rgba(255, 255, 255, 0.92)',
              color: showSupplierRoutes ? 'white' : '#334155',
              border: '1px solid rgba(226, 232, 240, 0.9)',
              borderRadius: 8, padding: '6px 10px',
              boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
              fontSize: 11, fontWeight: 700,
              cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 5,
            }}
          >
            <Utensils size={13} />
            <span>{showSupplierRoutes ? 'Hide' : 'Show'} Supplier &rarr; NGO Routes</span>
          </button>
        )}
      </div>

      {/* Map Legend */}
      <div style={{
        position: 'absolute', bottom: 12, left: 12, zIndex: 500,
        background: 'rgba(255, 255, 255, 0.94)',
        backdropFilter: 'blur(8px)',
        border: '1px solid rgba(226, 232, 240, 0.9)',
        borderRadius: 10, padding: '8px 12px',
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
        fontSize: 11, color: '#334155', fontWeight: 600,
        display: 'flex', gap: 12, flexWrap: 'wrap',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
          <span style={{ width: 10, height: 10, borderRadius: 2, background: '#1a6b3c' }} />
          <span>Verified Pune NGOs</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
          <span style={{ fontSize: 13 }}>💒🍽️</span>
          <span>Food Suppliers (Weddings / Rest.)</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
          <span style={{ width: 14, height: 3, background: '#f59e0b', borderRadius: 2 }} />
          <span>Supplier &rarr; NGO Route</span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
          <span style={{ width: 10, height: 10, borderRadius: '50%', background: '#0284c7' }} />
          <span>Needy User Request</span>
        </div>
        {showMicroZones && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 5 }}>
            <span style={{ width: 10, height: 10, borderRadius: '50%', background: '#e11d48', opacity: 0.7 }} />
            <span>Weather Risk Zones</span>
          </div>
        )}
      </div>
    </div>
  );
}
