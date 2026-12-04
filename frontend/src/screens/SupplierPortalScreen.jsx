import { useState, useMemo, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import MapView from '../components/MapView';
import {
  Utensils, MapPin, Send, CheckCircle2, Building2,
  Phone, AlertCircle, Clock, Navigation, Compass,
  Sparkles, IndianRupee, Leaf, Layers, ArrowRight,
  Truck, ShieldCheck, HeartHandshake, Filter, Search,
  RefreshCw, Check, Info
} from 'lucide-react';

const PUNE_LOCALITIES = [
  { name: 'Kothrud / Paud Road', lat: 18.5074, lon: 73.8077 },
  { name: 'Shivajinagar / FC Road', lat: 18.5314, lon: 73.8446 },
  { name: 'Karve Nagar / Warje', lat: 18.4980, lon: 73.8180 },
  { name: 'Hinjawadi IT Hub (Phase 1/2)', lat: 18.5913, lon: 73.7389 },
  { name: 'Viman Nagar / Clover Park', lat: 18.5679, lon: 73.9143 },
  { name: 'Hadapsar / Magarpatta City', lat: 18.5089, lon: 73.9260 },
  { name: 'Swargate / Gultekdi Market', lat: 18.5018, lon: 73.8585 },
  { name: 'Baner / Balewadi High St', lat: 18.5580, lon: 73.7920 },
  { name: 'Aundh / Bremen Chowk', lat: 18.5590, lon: 73.8040 },
  { name: 'Pune Camp / Moledina Rd', lat: 18.5112, lon: 73.8791 },
  { name: 'Kalyani Nagar / Koregaon', lat: 18.5492, lon: 73.9038 },
  { name: 'PCMC / Bhosari / Nigdi', lat: 18.6512, lon: 73.7667 },
  { name: 'Katraj Dairy Complex', lat: 18.4575, lon: 73.8565 },
  { name: 'Wakad / Sayaji Flyover', lat: 18.5980, lon: 73.7620 },
];

const PRESETS = [
  {
    id: 'wedding_banquet',
    title: '💒 Wedding Banquet / Reception',
    type: 'wedding',
    category: 'cooked_meals',
    supplierName: 'Grand Royal Palms Lawns & Banquets',
    dishName: 'Royal Wedding Feast (Shahi Biryani, Paneer Butter Masala, Rotis, Gulab Jamun)',
    quantityKg: 180,
    servingsCount: 360,
    packaging: 'Large Insulated Steel Handis & Food Casks',
    cookedAgo: 1.5,
    expiryHours: 4.5,
    locality: 'Kothrud / Paud Road',
    address: 'Opp. Paud Road Flyover, Kothrud, Pune',
    contactPerson: 'Vikram Shinde (Banquet Manager)',
    phone: '+91 98220 11234',
    instructions: 'Loading dock accessible via Gate 2. Staff available to help load crates.',
  },
  {
    id: 'restaurant_buffet',
    title: '🍽️ Luxury Restaurant & Hotel Buffet',
    type: 'restaurant',
    category: 'cooked_meals',
    supplierName: 'Sayaji Grand Bistro & Barbeque Hub',
    dishName: 'Dinner Buffet Surplus (Jeera Rice, Dal Makhani, Mixed Veg, Tandoori Rotis, Kheer)',
    quantityKg: 85,
    servingsCount: 170,
    packaging: 'Sealed Food-Grade Stainless Containers & Meal Boxes',
    cookedAgo: 1.0,
    expiryHours: 6.0,
    locality: 'Shivajinagar / FC Road',
    address: 'Fergusson College Road, Shivajinagar, Pune',
    contactPerson: 'Suresh Shetty (Kitchen Supervisor)',
    phone: '+91 20 2553 0100',
    instructions: 'Kitchen entrance via rear service lane. Bring food crates.',
  },
  {
    id: 'corporate_cafeteria',
    title: '🏢 Corporate IT Mega Cafeteria',
    type: 'corporate',
    category: 'cooked_meals',
    supplierName: 'Infosys Phase 1 IT Mega Cafeteria',
    dishName: 'Corporate Lunch Feast (Veg Pulao, Rajma Masala, Aloo Gobi, Chapatis)',
    quantityKg: 150,
    servingsCount: 300,
    packaging: 'Insulated Cambro Thermal Carts',
    cookedAgo: 2.0,
    expiryHours: 5.0,
    locality: 'Hinjawadi IT Hub (Phase 1/2)',
    address: 'Plot 44, Electronic Sadan, Hinjawadi Phase 1, Pune',
    contactPerson: 'Anita Kulkarni (Facilities Coordinator)',
    phone: '+91 20 6653 4000',
    instructions: 'Security gate pass pre-approved for NGO vehicles. Dock A.',
  },
  {
    id: 'bakery_hub',
    title: '🥐 Commercial Bakery & Patisserie',
    type: 'bakery',
    category: 'bakery',
    supplierName: 'Kayani & Phoenix Artisan Bakeries',
    dishName: 'Fresh Baked Artisan Breads, Pav, Dinner Rolls & Fruit Buns',
    quantityKg: 110,
    servingsCount: 220,
    packaging: 'Standard Food-grade Corrugated Crates',
    cookedAgo: 3.0,
    expiryHours: 18.0,
    locality: 'Viman Nagar / Clover Park',
    address: 'Phoenix Mall F&B Section, Viman Nagar, Pune',
    contactPerson: 'Rohan Deshmukh (Bakery Master)',
    phone: '+91 20 6608 9200',
    instructions: 'Basement loading bay - Bay 4.',
  },
  {
    id: 'mandi_wholesale',
    title: '🛒 APMC Mandi / Wholesale Depot',
    type: 'supermarket',
    category: 'produce',
    supplierName: 'Market Yard Wholesale Agricultural Mandi',
    dishName: 'Fresh Farm Produce (Tomatoes, Spinach, Potatoes, Onions, Bananas)',
    quantityKg: 240,
    servingsCount: 480,
    packaging: 'Standard Ventilated Vegetable Crates',
    cookedAgo: 0.5,
    expiryHours: 36.0,
    locality: 'Swargate / Gultekdi Market',
    address: 'APMC Market Yard Gate 2, Gultekdi, Pune',
    contactPerson: 'Babanrao Patil (Mandi In-charge)',
    phone: '+91 94220 88990',
    instructions: 'Drive straight to Shed No. 14. Heavy vehicle friendly.',
  },
  {
    id: 'individual_society',
    title: '👤 Housing Society / Festival Feast',
    type: 'individual',
    category: 'cooked_meals',
    supplierName: 'Baner-Balewadi Residents Federation',
    dishName: 'Society Community Festival Surplus (Khichdi, Kadhi, Chapatis & Ladoos)',
    quantityKg: 45,
    servingsCount: 90,
    packaging: 'Packed Meal Tiffin Boxes & Sealed Containers',
    cookedAgo: 1.0,
    expiryHours: 6.0,
    locality: 'Baner / Balewadi High St',
    address: 'High Street Grand Residency Clubhouse, Baner, Pune',
    contactPerson: 'Pramod Joshi (Society Secretary)',
    phone: '+91 98230 77112',
    instructions: 'Clubhouse ground floor pantry. Security informed.',
  },
];

export default function SupplierPortalScreen() {
  const {
    puneNgos,
    supplierDonations,
    supplierMetrics,
    refreshSupplierDonations,
    addSupplierDonation,
    updateDonationStatus,
    weather,
  } = useApp();

  // Form State
  const [supplierType, setSupplierType] = useState('wedding');
  const [supplierName, setSupplierName] = useState('Grand Royal Palms Lawns & Banquets');
  const [category, setCategory] = useState('cooked_meals');
  const [dishName, setDishName] = useState('Royal Wedding Feast (Shahi Biryani, Paneer Butter Masala, Rotis, Gulab Jamun)');
  const [quantityKg, setQuantityKg] = useState(180);
  const [servingsCount, setServingsCount] = useState(360);
  const [packagingType, setPackagingType] = useState('Large Insulated Steel Handis & Food Casks');
  const [cookedHoursAgo, setCookedHoursAgo] = useState(1.5);
  const [expiryHours, setExpiryHours] = useState(4.5);
  const [selectedLocality, setSelectedLocality] = useState(PUNE_LOCALITIES[0].name);
  const [address, setAddress] = useState('Opp. Paud Road Flyover, Kothrud, Pune');
  const [contactPerson, setContactPerson] = useState('Vikram Shinde (Banquet Manager)');
  const [contactPhone, setContactPhone] = useState('+91 98220 11234');
  const [pickupInstructions, setPickupInstructions] = useState('Loading dock accessible via Gate 2. Staff available to help load crates.');
  const [selectedNgoId, setSelectedNgoId] = useState('');

  // UI States
  const [submitting, setSubmitting] = useState(false);
  const [successResult, setSuccessResult] = useState(null);
  const [filterType, setFilterType] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusUpdating, setStatusUpdating] = useState(null);

  // Auto-calculated commercial valuation & carbon savings
  const calculatedMetrics = useMemo(() => {
    const qty = parseFloat(quantityKg) || 0;
    const servings = parseInt(servingsCount, 10) || Math.round(qty * 2.0);
    const categoryMultipliers = {
      cooked_meals: 85,
      dairy: 65,
      produce: 40,
      bakery: 60,
      canned_goods: 90,
    };
    const rate = categoryMultipliers[category] || 75;
    const estValInr = servings * rate;
    const co2SavedKg = Math.round(qty * 2.5 * 10) / 10;
    return { servings, estValInr, co2SavedKg };
  }, [quantityKg, servingsCount, category]);

  // Live nearest NGOs calculation for currently selected locality
  const currentCoords = useMemo(() => {
    const loc = PUNE_LOCALITIES.find(l => l.name === selectedLocality) || PUNE_LOCALITIES[0];
    return [loc.lat, loc.lon];
  }, [selectedLocality]);

  const nearestNgos = useMemo(() => {
    if (!puneNgos?.length) return [];
    const [lat, lon] = currentCoords;
    const toRad = (x) => (x * Math.PI) / 180;
    const haversine = (lat1, lon1, lat2, lon2) => {
      const R = 6371;
      const dLat = toRad(lat2 - lat1);
      const dLon = toRad(lon2 - lon1);
      const a =
        Math.sin(dLat / 2) * Math.sin(dLat / 2) +
        Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) *
        Math.sin(dLon / 2) * Math.sin(dLon / 2);
      const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
      return R * c;
    };

    const ranked = puneNgos.map(n => {
      const d = haversine(lat, lon, n.lat, n.lon);
      const compatible = category ? n.accepted_categories?.includes(category) : true;
      return {
        ...n,
        distance_km: Math.round(d * 100) / 100,
        eta_minutes: Math.max(8, Math.round(d * 3.2)),
        compatible,
      };
    });

    ranked.sort((a, b) => {
      if (a.compatible !== b.compatible) return a.compatible ? -1 : 1;
      return a.distance_km - b.distance_km;
    });

    return ranked.slice(0, 3);
  }, [puneNgos, currentCoords, category]);

  // Apply a preset template
  const applyPreset = (preset) => {
    setSupplierType(preset.type);
    setCategory(preset.category);
    setSupplierName(preset.supplierName);
    setDishName(preset.dishName);
    setQuantityKg(preset.quantityKg);
    setServingsCount(preset.servingsCount);
    setPackagingType(preset.packaging);
    setCookedHoursAgo(preset.cookedAgo);
    setExpiryHours(preset.expiryHours);
    setSelectedLocality(preset.locality);
    setAddress(preset.address);
    setContactPerson(preset.contactPerson);
    setContactPhone(preset.phone);
    setPickupInstructions(preset.instructions);
    setSelectedNgoId('');
  };

  // Form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setSuccessResult(null);

    const locObj = PUNE_LOCALITIES.find(l => l.name === selectedLocality) || PUNE_LOCALITIES[0];

    try {
      const payload = {
        supplier_name: supplierName,
        supplier_type: supplierType,
        category,
        dish_name: dishName,
        quantity_kg: parseFloat(quantityKg),
        servings_count: parseInt(servingsCount, 10),
        packaging_type: packagingType,
        estimated_value_inr: calculatedMetrics.estValInr,
        cooked_hours_ago: parseFloat(cookedHoursAgo),
        expiry_hours: parseFloat(expiryHours),
        locality: selectedLocality,
        address,
        lat: locObj.lat + (Math.random() - 0.5) * 0.004,
        lon: locObj.lon + (Math.random() - 0.5) * 0.004,
        contact_person: contactPerson,
        contact_phone: contactPhone,
        pickup_instructions: pickupInstructions,
        preferred_ngo_id: selectedNgoId || null,
      };

      const res = await api.donateSupplierSurplus(payload);
      addSupplierDonation({ ...res.donation, latest_offer: res.active_offer });
      setSuccessResult(res);
      refreshSupplierDonations();
    } catch (err) {
      alert(`Donation registration failed: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  const refreshBannerStatus = async () => {
    if (!successResult?.donation_id) return;
    try {
      const detail = await api.getSupplierDonation(successResult.donation_id);
      const latest = detail.offers?.[0] || null;
      const prevRejected = (detail.offers || []).filter(o => o.status === 'rejected');
      setSuccessResult(prev => ({
        ...prev,
        donation: detail.donation,
        active_offer: latest && (latest.status === 'pending' || latest.status === 'accepted') ? latest : null,
        offers: detail.offers || [],
        message:
          detail.donation?.status === 'accepted'
            ? `Accepted by ${latest?.ngo_name}. Coordinate handover — reservation confirmed (not a completed delivery).`
            : detail.donation?.status === 'offered' && latest
              ? `Pending offer with ${latest.ngo_name}. Expires ${latest.expires_at?.replace('T', ' ').slice(0, 16)} UTC.`
              : prevRejected.length > 0
                ? `Rejected by ${prevRejected.map(o => o.ngo_name).join(', ')}. No other compatible NGO with remaining capacity is available.`
                : prev.message,
      }));
      refreshSupplierDonations();
    } catch (err) {
      alert(`Could not refresh donation status: ${err.message}`);
    }
  };

  // Status transition handler
  const handleStatusChange = async (donationId, nextStatus) => {
    setStatusUpdating(donationId);
    try {
      await updateDonationStatus(donationId, nextStatus);
    } catch (err) {
      alert(`Status update failed: ${err.message}`);
    } finally {
      setStatusUpdating(null);
    }
  };

  // Filtered donation list
  const filteredDonations = useMemo(() => {
    return supplierDonations.filter(d => {
      if (filterType !== 'all' && d.supplier_type !== filterType) return false;
      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        const matchesName = d.supplier_name?.toLowerCase().includes(q);
        const matchesDish = d.dish_name?.toLowerCase().includes(q);
        const matchesLoc = d.locality?.toLowerCase().includes(q);
        const matchesNgo =
          d.assigned_ngo?.name?.toLowerCase().includes(q) ||
          d.latest_offer?.ngo_name?.toLowerCase().includes(q);
        if (!matchesName && !matchesDish && !matchesLoc && !matchesNgo) return false;
      }
      return true;
    });
  }, [supplierDonations, filterType, searchQuery]);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* 1. Hero Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #78350f 0%, #b45309 35%, #d97706 70%, #f59e0b 100%)',
        borderRadius: 18, padding: '28px 32px', color: 'white',
        boxShadow: '0 12px 30px -6px rgba(180, 83, 9, 0.35)',
        position: 'relative', overflow: 'hidden',
      }}>
        <div style={{
          position: 'absolute', top: -20, right: -20, width: 200, height: 200,
          background: 'rgba(255,255,255,0.08)', borderRadius: '50%', pointerEvents: 'none',
        }} />
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 20 }}>
          <div style={{ maxWidth: 680 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <span style={{
                background: 'rgba(255,255,255,0.22)', padding: '4px 12px',
                borderRadius: 99, fontSize: 12, fontWeight: 700,
                display: 'inline-flex', alignItems: 'center', gap: 6,
              }}>
                <Sparkles size={14} /> City-Wide Surplus Rescue Network &bull; Pune Metro
              </span>
            </div>
            <h1 style={{ fontSize: 28, fontWeight: 800, margin: '0 0 8px 0', letterSpacing: '-0.02em', color: 'white' }}>
              Food Supplier & Large Donor Portal
            </h1>
            <p style={{ margin: 0, fontSize: 14, color: 'rgba(255,255,255,0.92)', lineHeight: 1.5 }}>
              Connecting high-volume food sources — <strong>Wedding Banquets, Luxury Restaurants, Corporate IT Pantries, Bakeries & Citizens</strong> — directly with verified nearest Pune NGOs. Prevent food waste and calculate real-time nutritional and financial value.
            </p>
          </div>

          <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
            <div style={{
              background: 'rgba(255, 255, 255, 0.15)', backdropFilter: 'blur(8px)',
              border: '1px solid rgba(255, 255, 255, 0.25)', borderRadius: 12,
              padding: '12px 18px', textAlign: 'center', minWidth: 120,
            }}>
              <div style={{ fontSize: 11, fontWeight: 600, color: 'rgba(255,255,255,0.85)' }}>Total Accepted</div>
              <div style={{ fontSize: 22, fontWeight: 800, color: 'white', marginTop: 2 }}>
                {(supplierMetrics?.total_kg_rescued ?? 0).toLocaleString()} kg
              </div>
            </div>
            <div style={{
              background: 'rgba(255, 255, 255, 0.15)', backdropFilter: 'blur(8px)',
              border: '1px solid rgba(255, 255, 255, 0.25)', borderRadius: 12,
              padding: '12px 18px', textAlign: 'center', minWidth: 120,
            }}>
              <div style={{ fontSize: 11, fontWeight: 600, color: 'rgba(255,255,255,0.85)' }}>Est. Servings</div>
              <div style={{ fontSize: 22, fontWeight: 800, color: 'white', marginTop: 2 }}>
                {(supplierMetrics?.total_servings_fed ?? 0).toLocaleString()}
              </div>
            </div>
            <div style={{
              background: 'rgba(255, 255, 255, 0.15)', backdropFilter: 'blur(8px)',
              border: '1px solid rgba(255, 255, 255, 0.25)', borderRadius: 12,
              padding: '12px 18px', textAlign: 'center', minWidth: 120,
            }}>
              <div style={{ fontSize: 11, fontWeight: 600, color: 'rgba(255,255,255,0.85)' }}>Est. Value</div>
              <div style={{ fontSize: 22, fontWeight: 800, color: 'white', marginTop: 2 }}>
                ₹{(supplierMetrics?.total_value_inr ?? 0).toLocaleString('en-IN')}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Archetype Quick Presets */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
          <div style={{ fontSize: 14, fontWeight: 700, color: '#0f172a', display: 'flex', alignItems: 'center', gap: 6 }}>
            <span>⚡ Quick-Select Supplier Archetypes</span>
            <span style={{ fontSize: 12, fontWeight: 500, color: '#64748b' }}>(Click to auto-populate form presets)</span>
          </div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: 10 }}>
          {PRESETS.map((p) => {
            const isSelected = supplierType === p.type && supplierName === p.supplierName;
            return (
              <button
                key={p.id}
                type="button"
                onClick={() => applyPreset(p)}
                style={{
                  background: isSelected ? '#fffbeb' : 'white',
                  border: isSelected ? '2px solid #d97706' : '1px solid #e2e8f0',
                  borderRadius: 12, padding: '12px 14px', textAlign: 'left',
                  cursor: 'pointer', transition: 'all 0.18s ease',
                  boxShadow: isSelected ? '0 4px 14px rgba(217, 119, 6, 0.18)' : '0 1px 3px rgba(0,0,0,0.04)',
                }}
              >
                <div style={{ fontSize: 14, fontWeight: 700, color: '#0f172a', marginBottom: 3 }}>
                  {p.title}
                </div>
                <div style={{ fontSize: 12, color: '#64748b' }}>
                  {p.quantityKg} kg &bull; ~{p.servingsCount} meals
                </div>
              </button>
            );
          })}
        </div>
      </div>

      {/* 3. Main Grid: Donation Registration Form & Live Nearest NGO Map */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(480px, 1fr))', gap: 24 }}>
        
        {/* Left Column: Comprehensive Donation Form */}
        <div style={{
          background: 'white', borderRadius: 16, border: '1px solid #e2e8f0',
          padding: '24px 28px', boxShadow: '0 4px 16px rgba(0,0,0,0.04)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 18, paddingBottom: 14, borderBottom: '1px solid #f1f5f9' }}>
            <div style={{ width: 38, height: 38, borderRadius: 10, background: '#fef3c7', color: '#d97706', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Utensils size={20} />
            </div>
            <div>
              <h2 style={{ fontSize: 18, fontWeight: 800, margin: 0, color: '#0f172a' }}>
                Register Surplus Food Donation
              </h2>
              <p style={{ margin: 0, fontSize: 12, color: '#64748b' }}>
                Auto-matches with nearest Pune NGOs for immediate dispatch
              </p>
            </div>
          </div>

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {/* Section 1: Supplier & Donor Profile */}
            <div>
              <div style={{ fontSize: 12, fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8 }}>
                1. Supplier Profile & Archetype
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Supplier / Donor Type
                  </label>
                  <select
                    value={supplierType}
                    onChange={e => setSupplierType(e.target.value)}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      background: 'white',
                    }}
                  >
                    <option value="wedding">💒 Wedding Banquet / Event Lawn</option>
                    <option value="restaurant">🍽️ Restaurant / Hotel Buffet</option>
                    <option value="corporate">🏢 Corporate IT Pantry / Canteen</option>
                    <option value="bakery">🥐 Commercial Bakery & Patisserie</option>
                    <option value="supermarket">🛒 Supermarket / Wholesale Mandi</option>
                    <option value="dairy">🥛 Dairy Cooperative Depot</option>
                    <option value="individual">👤 Citizen / Housing Society</option>
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Organization / Host Name *
                  </label>
                  <input
                    type="text"
                    required
                    value={supplierName}
                    onChange={e => setSupplierName(e.target.value)}
                    placeholder="e.g. Royal Palms Banquets"
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Section 2: Food Description & Metrics */}
            <div>
              <div style={{ fontSize: 12, fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8 }}>
                2. Surplus Food Description & Quantities
              </div>
              
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 10 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Food Category *
                  </label>
                  <select
                    value={category}
                    onChange={e => setCategory(e.target.value)}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  >
                    <option value="cooked_meals">🍲 Cooked Meals (Hot Buffet / Curries / Rice)</option>
                    <option value="produce">🥦 Fresh Produce (Vegetables & Fruits)</option>
                    <option value="bakery">🥐 Bakery (Breads, Buns, Pastries)</option>
                    <option value="dairy">🥛 Dairy (Milk, Paneer, Curd, Cheese)</option>
                    <option value="canned_goods">🥫 Packaged / Canned Dry Goods</option>
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Dishes / Menu Items *
                  </label>
                  <input
                    type="text"
                    required
                    value={dishName}
                    onChange={e => setDishName(e.target.value)}
                    placeholder="e.g. Shahi Biryani, Paneer Masala, Rotis"
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 10 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Weight (kg) *
                  </label>
                  <input
                    type="number"
                    min="1"
                    max="5000"
                    step="1"
                    required
                    value={quantityKg}
                    onChange={e => {
                      const val = parseFloat(e.target.value) || 0;
                      setQuantityKg(val);
                      setServingsCount(Math.round(val * 2.0));
                    }}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Portions / Meals
                  </label>
                  <input
                    type="number"
                    min="1"
                    value={servingsCount}
                    onChange={e => setServingsCount(parseInt(e.target.value, 10) || 0)}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Safe Window (Hours)
                  </label>
                  <input
                    type="number"
                    min="0.5"
                    max="72"
                    step="0.5"
                    value={expiryHours}
                    onChange={e => setExpiryHours(parseFloat(e.target.value) || 6)}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Live Value & Environmental Impact Banner */}
            <div style={{
              background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: 10,
              padding: '10px 14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              flexWrap: 'wrap', gap: 10,
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: '#334155' }}>
                <IndianRupee size={16} className="text-amber-600" />
                <span>Commercial Value: <strong style={{ color: '#0f172a' }}>₹{calculatedMetrics.estValInr.toLocaleString('en-IN')}</strong></span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: '#334155' }}>
                <Leaf size={16} className="text-emerald-600" />
                <span>CO₂ Prevention: <strong style={{ color: '#059669' }}>{calculatedMetrics.co2SavedKg} kg</strong></span>
              </div>
            </div>

            {/* Section 3: Location & Coordinates */}
            <div>
              <div style={{ fontSize: 12, fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8 }}>
                3. Pickup Location & Logistics
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 10 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Pune Locality *
                  </label>
                  <select
                    value={selectedLocality}
                    onChange={e => setSelectedLocality(e.target.value)}
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  >
                    {PUNE_LOCALITIES.map(l => (
                      <option key={l.name} value={l.name}>{l.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Street Address & Landmark *
                  </label>
                  <input
                    type="text"
                    required
                    value={address}
                    onChange={e => setAddress(e.target.value)}
                    placeholder="e.g. Near Karve Statue, Kothrud"
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Contact Person Name
                  </label>
                  <input
                    type="text"
                    value={contactPerson}
                    onChange={e => setContactPerson(e.target.value)}
                    placeholder="e.g. Chef Manoj / Host"
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#334155', marginBottom: 4 }}>
                    Contact Phone Number *
                  </label>
                  <input
                    type="tel"
                    required
                    value={contactPhone}
                    onChange={e => setContactPhone(e.target.value)}
                    placeholder="+91 98220 00000"
                    style={{
                      width: '100%', padding: '9px 12px', borderRadius: 8,
                      border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Section 4: Matched Nearest Pune NGOs */}
            <div>
              <div style={{ fontSize: 12, fontWeight: 700, color: '#475569', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 8, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span>4. Connected Nearest Verified NGOs</span>
                <span style={{ fontSize: 11, color: '#16a34a', fontWeight: 600 }}>Auto-matched by distance & capacity</span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {nearestNgos.map((ngo, idx) => {
                  const isAssigned = (selectedNgoId === ngo.id) || (!selectedNgoId && idx === 0);
                  return (
                    <div
                      key={ngo.id}
                      onClick={() => setSelectedNgoId(ngo.id)}
                      style={{
                        background: isAssigned ? '#ecfdf5' : '#f8fafc',
                        border: isAssigned ? '1.5px solid #10b981' : '1px solid #e2e8f0',
                        borderRadius: 10, padding: '10px 14px',
                        cursor: 'pointer', transition: 'all 0.15s ease',
                        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                        <div style={{
                          width: 22, height: 22, borderRadius: '50%',
                          background: isAssigned ? '#10b981' : '#cbd5e1',
                          color: 'white', display: 'flex', alignItems: 'center', justifyContent: 'center',
                          fontSize: 12, fontWeight: 800,
                        }}>
                          {isAssigned ? <Check size={14} /> : idx + 1}
                        </div>
                        <div>
                          <div style={{ fontSize: 13, fontWeight: 700, color: '#0f172a' }}>
                            {ngo.name}
                            {idx === 0 && <span style={{ marginLeft: 6, fontSize: 10, background: '#dcfce7', color: '#15803d', padding: '2px 6px', borderRadius: 99, fontWeight: 700 }}>NEAREST</span>}
                          </div>
                          <div style={{ fontSize: 11, color: '#64748b' }}>
                            {ngo.locality} &bull; Capacity: {ngo.storage_capacity_kg || 250} kg &bull; Contact: {ngo.contact}
                          </div>
                        </div>
                      </div>

                      <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: 13, fontWeight: 800, color: '#047857' }}>
                          {ngo.distance_km} km
                        </div>
                        <div style={{ fontSize: 11, color: '#64748b' }}>
                          ETA: ~{ngo.eta_minutes} mins
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={submitting}
              style={{
                marginTop: 6,
                background: 'linear-gradient(135deg, #d97706 0%, #b45309 100%)',
                color: 'white', border: 'none', borderRadius: 10,
                padding: '14px 20px', fontSize: 15, fontWeight: 700,
                cursor: submitting ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                boxShadow: '0 4px 14px rgba(180, 83, 9, 0.3)',
                transition: 'all 0.18s ease',
              }}
            >
              {submitting ? (
                <span>Registering & Connecting Nearest NGO...</span>
              ) : (
                <>
                  <Send size={18} />
                  <span>Donate Food Surplus & Notify Nearest NGO</span>
                </>
              )}
            </button>
          </form>

          {/* Success Confirmation / Offer Status Banner */}
          {successResult && (
            <div style={{
              marginTop: 18,
              background: successResult.donation?.status === 'accepted'
                ? '#f0fdf4'
                : successResult.active_offer
                  ? '#eff6ff'
                  : '#fef2f2',
              border: `1.5px solid ${
                successResult.donation?.status === 'accepted'
                  ? '#86efac'
                  : successResult.active_offer
                    ? '#93c5fd'
                    : '#fca5a5'
              }`,
              borderRadius: 12, padding: '16px 20px',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 8, marginBottom: 4 }}>
                <div style={{
                  display: 'flex', alignItems: 'center', gap: 8,
                  color: successResult.donation?.status === 'accepted'
                    ? '#166534'
                    : successResult.active_offer
                      ? '#1d4ed8'
                      : '#b91c1c',
                  fontWeight: 800, fontSize: 15,
                }}>
                  <CheckCircle2 size={20} />
                  <span>
                    {successResult.donation?.status === 'accepted'
                      ? 'Donation Offer Accepted by NGO'
                      : successResult.active_offer
                        ? 'Donation Registered — Offer Pending NGO Acceptance'
                        : 'Donation Registered — No Compatible NGO Available'}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={refreshBannerStatus}
                  style={{
                    background: 'white', border: '1px solid #cbd5e1', borderRadius: 8,
                    padding: '4px 10px', fontSize: 11, fontWeight: 700, color: '#334155',
                    cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4,
                  }}
                >
                  <RefreshCw size={12} /> Refresh Status
                </button>
              </div>
              <p style={{ margin: '0 0 10px 0', fontSize: 13, color: '#334155', lineHeight: 1.4 }}>
                {successResult.message}
              </p>
              <div style={{ background: 'white', padding: '10px 14px', borderRadius: 8, border: '1px solid #e2e8f0', fontSize: 12, color: '#334155', display: 'flex', flexDirection: 'column', gap: 4 }}>
                <div><strong>Donation ID:</strong> {successResult.donation_id}</div>
                <div>
                  <strong>Status:</strong>{' '}
                  <span style={{
                    padding: '2px 8px', borderRadius: 12, fontSize: 11, fontWeight: 700,
                    background: successResult.donation?.status === 'offered'
                      ? '#fef9c3'
                      : successResult.donation?.status === 'accepted'
                        ? '#dcfce7'
                        : '#fee2e2',
                    color: successResult.donation?.status === 'offered'
                      ? '#92400e'
                      : successResult.donation?.status === 'accepted'
                        ? '#166534'
                        : '#b91c1c',
                  }}>
                    {successResult.donation?.status === 'offered' ? '⏳ Offer Pending'
                      : successResult.donation?.status === 'accepted' ? '✅ Accepted'
                      : successResult.donation?.status === 'listed' ? '📋 Listed (no NGO available)'
                      : successResult.donation?.status || 'registered'}
                  </span>
                </div>
                {successResult.active_offer && (
                  <>
                    <div><strong>{successResult.donation?.status === 'accepted' ? 'Accepted By:' : 'Offered To:'}</strong> {successResult.active_offer.ngo_name}</div>
                    <div><strong>Quantity:</strong> {successResult.active_offer.quantity_kg} kg</div>
                    {successResult.donation?.status === 'offered' && (
                      <div><strong>Offer Expires:</strong> {successResult.active_offer.expires_at?.replace('T', ' ').slice(0, 16)} UTC
                        {' '}<em style={{ color: '#94a3b8' }}>(30 min — demo assumption)</em>
                      </div>
                    )}
                    <div style={{
                      marginTop: 6, padding: '6px 10px', borderRadius: 6, fontSize: 11,
                      background: successResult.donation?.status === 'accepted' ? '#dcfce7' : '#fef9c3',
                      color: successResult.donation?.status === 'accepted' ? '#166534' : '#78350f',
                    }}>
                      {successResult.donation?.status === 'accepted'
                        ? 'Next: Coordinate direct pickup with the NGO. Acceptance reserves capacity only — it does not verify physical delivery.'
                        : 'ℹ️ Next: Waiting for NGO acceptance via Admin Portal (not a confirmed delivery yet). If rejected or expired, capacity releases and SproutQ retries remaining eligible NGOs.'}
                    </div>
                  </>
                )}
                {!successResult.active_offer && (
                  <div style={{ marginTop: 6, padding: '6px 10px', background: '#fef2f2', borderRadius: 6, color: '#dc2626', fontSize: 11 }}>
                    No compatible NGO accepting <strong>{successResult.donation?.category}</strong> with sufficient remaining storage was found right now.
                    The donation stays listed and will not be re-offered to any NGO that already rejected it.
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Right Column: Live Map with Food Suppliers & Connected NGOs */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div style={{
            background: 'white', borderRadius: 16, border: '1px solid #e2e8f0',
            padding: '16px 20px', boxShadow: '0 4px 16px rgba(0,0,0,0.04)',
            display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 10,
          }}>
            <div>
              <div style={{ fontSize: 16, fontWeight: 800, color: '#0f172a' }}>
                🗺️ Pune Food Suppliers & NGO Dispatch Map
              </div>
              <div style={{ fontSize: 12, color: '#64748b' }}>
                Real-time visual map of all registered suppliers, donors and active dispatch routes
              </div>
            </div>
            <button
              onClick={() => refreshSupplierDonations()}
              style={{
                background: '#f8fafc', border: '1px solid #cbd5e1',
                borderRadius: 8, padding: '6px 12px', fontSize: 12, fontWeight: 700,
                color: '#334155', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 6,
              }}
            >
              <RefreshCw size={13} /> Refresh Map & Data
            </button>
          </div>

          <div style={{
            height: 520, borderRadius: 16, overflow: 'hidden',
            border: '1px solid #e2e8f0', boxShadow: '0 6px 20px rgba(0,0,0,0.06)',
          }}>
            <MapView
              allNgos={puneNgos}
              supplierDonations={supplierDonations}
              weather={weather}
              showAllPuneNgos={true}
            />
          </div>
        </div>
      </div>

      {/* 4. Active Supplier Donations & NGO Dispatch Log */}
      <div style={{
        background: 'white', borderRadius: 16, border: '1px solid #e2e8f0',
        padding: '24px 28px', boxShadow: '0 4px 16px rgba(0,0,0,0.04)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16, marginBottom: 18 }}>
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 800, margin: 0, color: '#0f172a' }}>
              Active Supplier Donations & NGO Handover Status
            </h2>
            <p style={{ margin: 0, fontSize: 12, color: '#64748b' }}>
              Tracking all weddings, restaurants and food donors connected with Pune NGOs
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
            {/* Search Input */}
            <div style={{ position: 'relative', width: 220 }}>
              <Search size={14} style={{ position: 'absolute', left: 10, top: 10, color: '#94a3b8' }} />
              <input
                type="text"
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                placeholder="Search supplier or dish..."
                style={{
                  width: '100%', padding: '7px 10px 7px 30px', borderRadius: 8,
                  border: '1px solid #cbd5e1', fontSize: 12, color: '#0f172a',
                }}
              />
            </div>

            {/* Filter by Type */}
            <select
              value={filterType}
              onChange={e => setFilterType(e.target.value)}
              style={{
                padding: '7px 12px', borderRadius: 8,
                border: '1px solid #cbd5e1', fontSize: 12, fontWeight: 600,
                color: '#334155', background: 'white',
              }}
            >
              <option value="all">All Supplier Types ({supplierDonations.length})</option>
              <option value="wedding">💒 Weddings</option>
              <option value="restaurant">🍽️ Restaurants</option>
              <option value="corporate">🏢 Corporates</option>
              <option value="bakery">🥐 Bakeries</option>
              <option value="supermarket">🛒 Supermarkets / Mandis</option>
              <option value="dairy">🥛 Dairy</option>
              <option value="individual">👤 Individuals</option>
            </select>
          </div>
        </div>

        {/* Donations Cards / Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))', gap: 14 }}>
          {filteredDonations.map((d) => {
            const isDispatched = d.status === 'ngo_dispatched';
            const isReceived = d.status === 'received_at_hub';
            const isPending = d.status === 'pending_pickup';
            const isOffered = d.status === 'offered';
            const isAccepted = d.status === 'accepted';
            const isListed = d.status === 'listed';
            const isCancelled = d.status === 'cancelled';
            const latestOffer = d.latest_offer || (d.offers && d.offers[0]) || null;
            const rejectedOffers = (d.offers || []).filter(o => o.status === 'rejected');

            return (
              <div
                key={d.id}
                style={{
                  background: '#f8fafc', border: '1px solid #e2e8f0',
                  borderRadius: 12, padding: '16px 18px',
                  display: 'flex', flexDirection: 'column', justifyContent: 'space-between',
                  gap: 12,
                }}
              >
                <div>
                  <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: 10, marginBottom: 6 }}>
                    <div>
                      <span style={{ fontSize: 11, fontWeight: 700, color: '#64748b' }}>{d.id}</span>
                      <h3 style={{ fontSize: 15, fontWeight: 800, color: '#0f172a', margin: '2px 0 0 0' }}>
                        {d.supplier_name}
                      </h3>
                      <div style={{ fontSize: 12, color: '#475569' }}>
                        📍 {d.locality} ({d.address})
                      </div>
                    </div>

                    <span style={{
                      padding: '3px 8px', borderRadius: 99, fontSize: 11, fontWeight: 700,
                      background: (isReceived || isAccepted) ? '#dcfce7'
                        : (isDispatched || isOffered) ? '#e0f2fe'
                        : (isListed || isCancelled) ? '#fee2e2'
                        : '#fef3c7',
                      color: (isReceived || isAccepted) ? '#15803d'
                        : (isDispatched || isOffered) ? '#0369a1'
                        : (isListed || isCancelled) ? '#b91c1c'
                        : '#b45309',
                      whiteSpace: 'nowrap',
                    }}>
                      {isOffered ? 'OFFER PENDING'
                        : isAccepted ? 'OFFER ACCEPTED'
                        : isListed ? 'LISTED — NO MATCH'
                        : d.status?.replace('_', ' ').toUpperCase()}
                    </span>
                  </div>

                  <div style={{ background: 'white', padding: '8px 12px', borderRadius: 8, border: '1px solid #e2e8f0', marginBottom: 8, fontSize: 12 }}>
                    <div style={{ color: '#0f172a', fontWeight: 700 }}>🍲 {d.dish_name}</div>
                    <div style={{ color: '#475569', marginTop: 3, display: 'flex', gap: 10, flexWrap: 'wrap' }}>
                      <span><strong>{d.quantity_kg} kg</strong></span>
                      <span>&bull;</span>
                      <span>{d.category?.replace('_', ' ')}</span>
                      {d.food_value_inr > 0 && (
                        <>
                          <span>&bull;</span>
                          <span style={{ color: '#16a34a', fontWeight: 700 }}>₹{d.food_value_inr.toLocaleString('en-IN')}</span>
                        </>
                      )}
                    </div>
                  </div>

                  {latestOffer && (isOffered || isAccepted) && (
                    <div style={{
                      background: isAccepted ? '#f0fdf4' : '#eff6ff',
                      padding: '8px 12px', borderRadius: 8,
                      border: `1px solid ${isAccepted ? '#bbf7d0' : '#bfdbfe'}`,
                      fontSize: 12,
                    }}>
                      <div style={{ color: isAccepted ? '#15803d' : '#1d4ed8', fontWeight: 700, fontSize: 11 }}>
                        {isAccepted ? '✅ ACCEPTED BY NGO (RESERVATION CONFIRMED):' : '⏳ PENDING OFFER SENT TO:'}
                      </div>
                      <div style={{ color: '#0f172a', fontWeight: 700 }}>{latestOffer.ngo_name}</div>
                      <div style={{ color: '#475569', fontSize: 11, marginTop: 2 }}>
                        {isAccepted
                          ? 'Next: Coordinate pickup directly. Not yet marked as delivered.'
                          : `Expires ${latestOffer.expires_at?.replace('T', ' ').slice(0, 16)} UTC (30 min — demo assumption). Awaiting NGO response.`}
                      </div>
                    </div>
                  )}

                  {isListed && (
                    <div style={{ background: '#fef2f2', padding: '8px 12px', borderRadius: 8, border: '1px solid #fecaca', fontSize: 12, color: '#991b1b' }}>
                      {rejectedOffers.length > 0
                        ? `Rejected by ${rejectedOffers.map(o => o.ngo_name).join(', ')}. No other compatible NGO with enough free storage (${d.quantity_kg} kg needed) is currently available.`
                        : `No compatible NGO accepting ${d.category?.replace('_', ' ')} has ${d.quantity_kg} kg free storage right now.`}
                    </div>
                  )}

                  {!latestOffer && d.assigned_ngo && (
                    <div style={{ background: '#f0fdf4', padding: '8px 12px', borderRadius: 8, border: '1px solid #bbf7d0', fontSize: 12 }}>
                      <div style={{ color: '#15803d', fontWeight: 700, fontSize: 11 }}>🎯 CONNECTED NGO HUB:</div>
                      <div style={{ color: '#0f172a', fontWeight: 700 }}>{d.assigned_ngo.name}</div>
                      <div style={{ color: '#475569', fontSize: 11, marginTop: 2 }}>
                        {d.assigned_ngo.distance_km} km away &bull; {d.assigned_ngo.contact}
                      </div>
                    </div>
                  )}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 10, borderTop: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: 11, color: '#64748b' }}>
                    {d.contact_person && <span>Contact: <strong>{d.contact_person}</strong></span>}
                  </div>

                  {/* Status Action Buttons */}
                  <div style={{ display: 'flex', gap: 6 }}>
                    {(isOffered || isListed) && (
                      <button
                        onClick={async () => {
                          setStatusUpdating(d.id);
                          try {
                            await api.cancelDonation(d.id);
                            refreshSupplierDonations();
                          } catch (err) {
                            alert(`Cancel failed: ${err.message}`);
                          } finally {
                            setStatusUpdating(null);
                          }
                        }}
                        disabled={statusUpdating === d.id}
                        style={{
                          background: '#f1f5f9', color: '#475569', border: '1px solid #cbd5e1',
                          borderRadius: 6, padding: '5px 10px', fontSize: 11, fontWeight: 700,
                          cursor: 'pointer',
                        }}
                      >
                        Cancel Listing
                      </button>
                    )}
                    {isPending && (
                      <button
                        onClick={() => handleStatusChange(d.id, 'ngo_dispatched')}
                        disabled={statusUpdating === d.id}
                        style={{
                          background: '#0284c7', color: 'white', border: 'none',
                          borderRadius: 6, padding: '5px 10px', fontSize: 11, fontWeight: 700,
                          cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4,
                        }}
                      >
                        <Truck size={12} /> Dispatch NGO Van
                      </button>
                    )}
                    {isDispatched && (
                      <button
                        onClick={() => handleStatusChange(d.id, 'received_at_hub')}
                        disabled={statusUpdating === d.id}
                        style={{
                          background: '#16a34a', color: 'white', border: 'none',
                          borderRadius: 6, padding: '5px 10px', fontSize: 11, fontWeight: 700,
                          cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4,
                        }}
                      >
                        <ShieldCheck size={12} /> Confirm Received at Hub
                      </button>
                    )}
                    {isReceived && (
                      <span style={{ fontSize: 11, color: '#15803d', fontWeight: 700, display: 'flex', alignItems: 'center', gap: 4 }}>
                        <CheckCircle2 size={13} /> Distributed to Beneficiaries
                      </span>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
