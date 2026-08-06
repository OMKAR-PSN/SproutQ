import { useState } from 'react';
import { useApp } from '../context/AppContext';
import {
  ShieldCheck, Utensils, Building2, Store, ArrowRight,
  Sparkles, CheckCircle2, MapPin, Activity, Flame, HeartHandshake, KeyRound, Mail, User
} from 'lucide-react';

/* ── SproutQ Logo Header for Login ── */
function LoginLogo() {
  return (
    <div className="flex items-center justify-center gap-3 mb-4">
      <div style={{
        width: 48, height: 48,
        background: 'linear-gradient(135deg, #1a6b3c 0%, #e8500a 100%)',
        borderRadius: 14,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        boxShadow: '0 8px 20px rgba(26, 107, 60, 0.25)',
      }}>
        <svg viewBox="0 0 24 24" width="26" height="26" fill="none"
          stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 22V12" />
          <path d="M5 12C5 7.029 9 3 14 3c0 5-4 9-9 9z" fill="white" stroke="none" />
          <circle cx="17" cy="10" r="1.5" fill="white" stroke="none"/>
          <circle cx="17" cy="14" r="1.5" fill="white" stroke="none"/>
          <line x1="14" y1="10" x2="15.5" y2="10" stroke="white" strokeWidth="1.5"/>
          <line x1="14" y1="14" x2="15.5" y2="14" stroke="white" strokeWidth="1.5"/>
        </svg>
      </div>
      <div>
        <div style={{
          fontFamily: "'Plus Jakarta Sans', sans-serif",
          fontWeight: 800,
          fontSize: 26,
          color: '#0f172a',
          letterSpacing: '-0.04em',
          lineHeight: 1.1,
        }}>
          SproutQ
        </div>
        <div style={{ fontSize: 12, color: '#64748b', fontWeight: 600 }}>
          Quantum Food Redistribution Network &bull; Pune Region
        </div>
      </div>
    </div>
  );
}

const PUNE_LOCALITIES = [
  'Kothrud / Paud Road',
  'Shivajinagar / FC Road',
  'Hinjawadi IT Hub (Phase 1/2)',
  'Viman Nagar / Clover Park',
  'Hadapsar / Magarpatta City',
  'Swargate / Gultekdi Market',
  'Baner / Balewadi High St',
  'Aundh / Bremen Chowk',
  'Karve Nagar / Warje',
  'PCMC / Bhosari / Nigdi',
];

export default function LoginScreen() {
  const { loginUser } = useApp();

  const [activeTab, setActiveTab] = useState('ngo'); // 'ngo' or 'vendor'

  // NGO Form State
  const [ngoName, setNgoName] = useState('Seva Sahayog Foundation (Food Relief Hub)');
  const [ngoEmail, setNgoEmail] = useState('ngo@sevasahayog.org');
  const [ngoPassword, setNgoPassword] = useState('••••••••');
  const [ngoLocality, setNgoLocality] = useState('Kothrud / Paud Road');

  // Food Vendor Form State
  const [vendorName, setVendorName] = useState('Grand Royal Palms Lawns & Banquets');
  const [vendorCategory, setVendorCategory] = useState('Wedding Banquet / Event');
  const [vendorEmail, setVendorEmail] = useState('contact@grandpalms.com');
  const [vendorPassword, setVendorPassword] = useState('••••••••');
  const [vendorLocality, setVendorLocality] = useState('Kothrud / Paud Road');

  const handleNgoLogin = (e) => {
    e?.preventDefault();
    loginUser({
      role: 'ngo',
      name: ngoName || 'NGO Partner',
      organization: ngoName || 'Pune NGO Relief Network',
      locality: ngoLocality,
      email: ngoEmail,
      phone: '+91 20 2538 4411',
      badge: 'NGO / Relief Organization',
    });
  };

  const handleVendorLogin = (e) => {
    e?.preventDefault();
    loginUser({
      role: 'vendor',
      name: vendorName || 'Food Vendor Partner',
      organization: `${vendorName} (${vendorCategory})`,
      locality: vendorLocality,
      email: vendorEmail,
      phone: '+91 98220 11234',
      badge: 'Food Vendor / Surplus Donor',
    });
  };

  // Preset Logins
  const handleNgoPreset = (name, locality, email) => {
    setNgoName(name);
    setNgoLocality(locality);
    setNgoEmail(email);
    loginUser({
      role: 'ngo',
      name,
      organization: name,
      locality,
      email,
      phone: '+91 20 2538 4411',
      badge: 'NGO / Relief Organization',
    });
  };

  const handleVendorPreset = (name, cat, locality, email) => {
    setVendorName(name);
    setVendorCategory(cat);
    setVendorLocality(locality);
    setVendorEmail(email);
    loginUser({
      role: 'vendor',
      name,
      organization: `${name} (${cat})`,
      locality,
      email,
      phone: '+91 98220 11234',
      badge: 'Food Vendor / Surplus Donor',
    });
  };

  return (
    <div style={{
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 50%, #e2e8f0 100%)',
      display: 'flex',
      flexDirection: 'column',
      alignItems: 'center',
      justifyContent: 'center',
      padding: '40px 20px',
      position: 'relative',
      fontFamily: "'Inter', sans-serif",
    }}>
      {/* Background Subtle Accent Gradients */}
      <div style={{
        position: 'absolute', top: -100, left: -100, width: 400, height: 400,
        borderRadius: '50%', background: 'radial-gradient(circle, rgba(26, 107, 60, 0.12) 0%, rgba(255,255,255,0) 70%)',
        pointerEvents: 'none',
      }} />
      <div style={{
        position: 'absolute', bottom: -100, right: -100, width: 400, height: 400,
        borderRadius: '50%', background: 'radial-gradient(circle, rgba(232, 80, 10, 0.12) 0%, rgba(255,255,255,0) 70%)',
        pointerEvents: 'none',
      }} />

      {/* Login Container Box */}
      <div style={{
        width: '100%', maxWidth: 940,
        background: 'white',
        borderRadius: 24,
        boxShadow: '0 25px 60px -15px rgba(15, 23, 42, 0.12), 0 0 0 1px rgba(226, 232, 240, 0.8)',
        overflow: 'hidden',
        display: 'flex',
        flexDirection: 'column',
        zIndex: 10,
      }}>

        {/* Top Header */}
        <div style={{
          padding: '36px 40px 24px 40px',
          textAlign: 'center',
          borderBottom: '1px solid #f1f5f9',
          background: '#fafaf9',
        }}>
          <LoginLogo />
          <h1 style={{ fontSize: 22, fontWeight: 800, color: '#0f172a', margin: '8px 0 4px 0', letterSpacing: '-0.02em' }}>
            Portal Login & Role Authorization
          </h1>
          <p style={{ fontSize: 14, color: '#64748b', margin: 0, maxWidth: 600, marginLeft: 'auto', marginRight: 'auto' }}>
            Select your organization role below to access surplus food registration, Quantum QAOA redistribution solvers, and real-time Pune NGO logistics.
          </p>

          {/* Role Selection Tabs */}
          <div style={{
            display: 'inline-flex',
            background: '#e2e8f0',
            padding: 4,
            borderRadius: 14,
            marginTop: 20,
            gap: 4,
          }}>
            <button
              onClick={() => setActiveTab('ngo')}
              style={{
                display: 'flex', alignItems: 'center', gap: 8,
                padding: '10px 24px', borderRadius: 10,
                border: 'none',
                background: activeTab === 'ngo' ? '#1a6b3c' : 'transparent',
                color: activeTab === 'ngo' ? 'white' : '#475569',
                fontSize: 14, fontWeight: 700,
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: activeTab === 'ngo' ? '0 4px 12px rgba(26, 107, 60, 0.3)' : 'none',
              }}
            >
              <Building2 size={18} />
              <span>1. NGO & Relief Hub</span>
            </button>

            <button
              onClick={() => setActiveTab('vendor')}
              style={{
                display: 'flex', alignItems: 'center', gap: 8,
                padding: '10px 24px', borderRadius: 10,
                border: 'none',
                background: activeTab === 'vendor' ? '#e8500a' : 'transparent',
                color: activeTab === 'vendor' ? 'white' : '#475569',
                fontSize: 14, fontWeight: 700,
                cursor: 'pointer',
                transition: 'all 0.2s ease',
                boxShadow: activeTab === 'vendor' ? '0 4px 12px rgba(232, 80, 10, 0.3)' : 'none',
              }}
            >
              <Store size={18} />
              <span>2. Food Vendor & Donor</span>
            </button>
          </div>
        </div>

        {/* Tab Contents: Grid with Form and Feature Card */}
        <div style={{ padding: '32px 40px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 32 }}>

          {/* LEFT SIDE: Form */}
          {activeTab === 'ngo' ? (
            <form onSubmit={handleNgoLogin} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#1a6b3c', fontWeight: 800, fontSize: 16 }}>
                <ShieldCheck size={20} />
                <span>NGO & Relief Organization Sign In</span>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  NGO Name / Relief Organization
                </label>
                <div style={{ position: 'relative' }}>
                  <Building2 size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="text"
                    required
                    value={ngoName}
                    onChange={(e) => setNgoName(e.target.value)}
                    placeholder="e.g., Seva Sahayog Foundation"
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Pune Locality / Redistribution Desk
                </label>
                <div style={{ position: 'relative' }}>
                  <MapPin size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <select
                    value={ngoLocality}
                    onChange={(e) => setNgoLocality(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box', background: 'white',
                    }}
                  >
                    {PUNE_LOCALITIES.map(loc => (
                      <option key={loc} value={loc}>{loc}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Authorized Email / User ID
                </label>
                <div style={{ position: 'relative' }}>
                  <Mail size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="email"
                    required
                    value={ngoEmail}
                    onChange={(e) => setNgoEmail(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Access Password
                </label>
                <div style={{ position: 'relative' }}>
                  <KeyRound size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="password"
                    required
                    value={ngoPassword}
                    onChange={(e) => setNgoPassword(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <button
                type="submit"
                style={{
                  marginTop: 8,
                  padding: '12px 20px', borderRadius: 10,
                  background: '#1a6b3c', color: 'white',
                  border: 'none', fontSize: 14, fontWeight: 800,
                  cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                  boxShadow: '0 4px 14px rgba(26, 107, 60, 0.35)',
                  transition: 'transform 0.15s ease',
                }}
              >
                <span>Enter NGO Portal</span>
                <ArrowRight size={18} />
              </button>

              {/* Presets */}
              <div style={{ marginTop: 8, borderTop: '1px dashed #e2e8f0', paddingTop: 12 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase' }}>
                  Quick Demo Accounts (1-Click)
                </span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6, marginTop: 6 }}>
                  <button
                    type="button"
                    onClick={() => handleNgoPreset('Seva Sahayog Foundation (Food Relief Hub)', 'Kothrud / Paud Road', 'ngo@sevasahayog.org')}
                    style={{
                      padding: '8px 12px', borderRadius: 8, background: '#f0fdf4', border: '1px solid #bbf7d0',
                      color: '#166534', fontSize: 12, fontWeight: 600, textAlign: 'left', cursor: 'pointer',
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}
                  >
                    <span><strong>Seva Sahayog Foundation</strong> &bull; Kothrud</span>
                    <span style={{ fontSize: 11, textDecoration: 'underline' }}>Login &rarr;</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleNgoPreset('Robin Hood Army Pune Operations Desk', 'Shivajinagar / FC Road', 'rha@pune.org')}
                    style={{
                      padding: '8px 12px', borderRadius: 8, background: '#f0fdf4', border: '1px solid #bbf7d0',
                      color: '#166534', fontSize: 12, fontWeight: 600, textAlign: 'left', cursor: 'pointer',
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}
                  >
                    <span><strong>Robin Hood Army Pune</strong> &bull; Shivajinagar</span>
                    <span style={{ fontSize: 11, textDecoration: 'underline' }}>Login &rarr;</span>
                  </button>
                </div>
              </div>
            </form>
          ) : (
            <form onSubmit={handleVendorLogin} style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#e8500a', fontWeight: 800, fontSize: 16 }}>
                <Utensils size={20} />
                <span>Food Vendor & Donor Sign In</span>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Business / Vendor Name
                </label>
                <div style={{ position: 'relative' }}>
                  <Store size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="text"
                    required
                    value={vendorName}
                    onChange={(e) => setVendorName(e.target.value)}
                    placeholder="e.g., Grand Royal Palms Banquets"
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                    Vendor Category
                  </label>
                  <select
                    value={vendorCategory}
                    onChange={(e) => setVendorCategory(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 10px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 12, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box', background: 'white',
                    }}
                  >
                    <option value="Wedding Banquet / Event">Wedding Banquet</option>
                    <option value="Luxury Hotel & Buffet">Hotel & Restaurant</option>
                    <option value="Bakery & Sweets Chain">Bakery & Sweets</option>
                    <option value="Corporate Tech Park Canteen">Corporate Canteen</option>
                    <option value="Supermarket & Wholesale Market">Supermarket / Agri Mandi</option>
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                    Pune Locality
                  </label>
                  <select
                    value={vendorLocality}
                    onChange={(e) => setVendorLocality(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 10px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 12, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box', background: 'white',
                    }}
                  >
                    {PUNE_LOCALITIES.map(loc => (
                      <option key={loc} value={loc}>{loc}</option>
                    ))}
                  </select>
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Vendor Email / Account ID
                </label>
                <div style={{ position: 'relative' }}>
                  <Mail size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="email"
                    required
                    value={vendorEmail}
                    onChange={(e) => setVendorEmail(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 700, color: '#475569', marginBottom: 6 }}>
                  Access Password
                </label>
                <div style={{ position: 'relative' }}>
                  <KeyRound size={16} style={{ position: 'absolute', left: 12, top: 12, color: '#94a3b8' }} />
                  <input
                    type="password"
                    required
                    value={vendorPassword}
                    onChange={(e) => setVendorPassword(e.target.value)}
                    style={{
                      width: '100%', padding: '10px 12px 10px 36px', borderRadius: 10,
                      border: '1.5px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                      outline: 'none', boxSizing: 'border-box',
                    }}
                  />
                </div>
              </div>

              <button
                type="submit"
                style={{
                  marginTop: 8,
                  padding: '12px 20px', borderRadius: 10,
                  background: '#e8500a', color: 'white',
                  border: 'none', fontSize: 14, fontWeight: 800,
                  cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                  boxShadow: '0 4px 14px rgba(232, 80, 10, 0.35)',
                  transition: 'transform 0.15s ease',
                }}
              >
                <span>Enter Food Vendor Portal</span>
                <ArrowRight size={18} />
              </button>

              {/* Presets */}
              <div style={{ marginTop: 8, borderTop: '1px dashed #e2e8f0', paddingTop: 12 }}>
                <span style={{ fontSize: 11, fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase' }}>
                  Quick Demo Accounts (1-Click)
                </span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6, marginTop: 6 }}>
                  <button
                    type="button"
                    onClick={() => handleVendorPreset('Grand Royal Palms Banquets', 'Wedding Banquet', 'Kothrud / Paud Road', 'contact@grandpalms.com')}
                    style={{
                      padding: '8px 12px', borderRadius: 8, background: '#fff7ed', border: '1px solid #ffedd5',
                      color: '#9a3412', fontSize: 12, fontWeight: 600, textAlign: 'left', cursor: 'pointer',
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}
                  >
                    <span><strong>Grand Royal Palms Banquets</strong> &bull; 180 kg surplus</span>
                    <span style={{ fontSize: 11, textDecoration: 'underline' }}>Login &rarr;</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => handleVendorPreset('Chitale Sweets & Bakers', 'Bakery & Sweets Chain', 'Shivajinagar / FC Road', 'donations@chitale.com')}
                    style={{
                      padding: '8px 12px', borderRadius: 8, background: '#fff7ed', border: '1px solid #ffedd5',
                      color: '#9a3412', fontSize: 12, fontWeight: 600, textAlign: 'left', cursor: 'pointer',
                      display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    }}
                  >
                    <span><strong>Chitale Sweets & Bakers</strong> &bull; 65 kg surplus</span>
                    <span style={{ fontSize: 11, textDecoration: 'underline' }}>Login &rarr;</span>
                  </button>
                </div>
              </div>
            </form>
          )}

          {/* RIGHT SIDE: Feature & Capability Preview Box */}
          <div style={{
            background: activeTab === 'ngo' ? '#f0fdf4' : '#fff7ed',
            borderRadius: 16,
            border: `1.5px solid ${activeTab === 'ngo' ? '#bbf7d0' : '#fed7aa'}`,
            padding: 24,
            display: 'flex',
            flexDirection: 'column',
            justify: 'space-between',
          }}>
            <div>
              <div style={{
                display: 'inline-flex', alignItems: 'center', gap: 6,
                padding: '4px 10px', borderRadius: 99,
                background: activeTab === 'ngo' ? '#166534' : '#c2410c',
                color: 'white', fontSize: 11, fontWeight: 800, textTransform: 'uppercase',
                marginBottom: 12,
              }}>
                <Sparkles size={12} />
                <span>{activeTab === 'ngo' ? 'NGO Operations Suite' : 'Vendor Surplus Portal'}</span>
              </div>

              <h3 style={{ fontSize: 18, fontWeight: 800, color: '#0f172a', margin: '0 0 10px 0' }}>
                {activeTab === 'ngo'
                  ? 'Manage Relief Logistics & Quantum Matching'
                  : 'Register Food Surplus & Track Rescue Impact'}
              </h3>

              <p style={{ fontSize: 13, color: '#475569', lineHeight: 1.5, marginBottom: 20 }}>
                {activeTab === 'ngo'
                  ? 'Access 16+ verified Pune food relief centers, receive real-time surplus dispatch notifications, execute QAOA quantum optimization algorithms, and track weather spoilage.'
                  : 'List excess food batches from wedding banquets, hotel buffets, or bakeries in under 60 seconds. Match instantly with verified local Pune NGOs and earn environmental CO2 offset credit.'}
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {(activeTab === 'ngo' ? [
                  { title: 'Pune NGO Directory', desc: '16+ verified centers mapped across Kothrud, Hinjawadi, Swargate' },
                  { title: 'QAOA Quantum Solver', desc: 'Optimizes multi-vehicle routes minimizing transit delay & spoilage' },
                  { title: 'Weather AI Integration', desc: 'Auto-adjusts delivery priorities during heatwaves (>33°C)' },
                  { title: 'Needy Beneficiary Requests', desc: 'Direct matching for shelter food aid requests' },
                ] : [
                  { title: '60-Second Batch Registration', desc: 'Preset categories for wedding biryani, bakery, dairy & produce' },
                  { title: 'Auto Expiry Tracking', desc: 'Monitors meal shelf life & alerts nearby dispatch teams' },
                  { title: 'Zero Food Waste Tax Credit', desc: 'Automated digital receipt generation in INR' },
                  { title: 'Verified NGO Pickup', desc: 'Direct coordination with trained food safety handlers' },
                ]).map((item, idx) => (
                  <div key={idx} style={{ display: 'flex', gap: 10, alignItems: 'flex-start' }}>
                    <CheckCircle2 size={16} style={{ color: activeTab === 'ngo' ? '#16a34a' : '#ea580c', marginTop: 2, flexShrink: 0 }} />
                    <div>
                      <div style={{ fontSize: 13, fontWeight: 700, color: '#1e293b' }}>{item.title}</div>
                      <div style={{ fontSize: 12, color: '#64748b' }}>{item.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Bottom System Note */}
            <div style={{
              marginTop: 24, paddingTop: 16, borderTop: '1px solid rgba(0,0,0,0.08)',
              display: 'flex', alignItems: 'center', gap: 10, fontSize: 11, color: '#64748b',
            }}>
              <Activity size={16} style={{ color: '#1a6b3c' }} />
              <span>Connected to Pune Metropolitan Food Security Grid &bull; QAOA Quantum Backend</span>
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}
