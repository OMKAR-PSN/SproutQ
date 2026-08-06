import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import MapView from '../components/MapView';
import {
  ShieldCheck, Building2, Store, Plus, CheckCircle2,
  Thermometer, CloudRain, Flame, ArrowRight, Play,
  Phone, Users, PackageCheck, AlertCircle, RefreshCw,
} from 'lucide-react';

export default function AdminPortalScreen({ onNavigate }) {
  const {
    user, puneNgos, puneSources, needyRequests,
    supplierDonations, supplierMetrics,
    instance, setInstance, setInstanceId,
    weather, setShowWeatherModal,
  } = useApp();

  const [donorName, setDonorName] = useState('');
  const [category, setCategory] = useState('cooked_meals');
  const [quantityKg, setQuantityKg] = useState(120);
  const [expiryHours, setExpiryHours] = useState(8);
  const [locality, setLocality] = useState('Shivajinagar');
  const [phone, setPhone] = useState('+91 20 2553 0100');
  const [submitting, setSubmitting] = useState(false);
  const [addSuccess, setAddSuccess] = useState('');
  const [addError, setAddError] = useState('');

  const handleAddDonation = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setAddSuccess('');
    setAddError('');
    try {
      const res = await api.donateSupplierSurplus({
        instance_id: instance?.instance_id || null,
        supplier_name: donorName,
        category,
        quantity_kg: parseFloat(quantityKg),
        expiry_hours: parseFloat(expiryHours),
        locality,
        contact_phone: phone,
      });
      setAddSuccess(`Surplus batch from '${donorName}' registered for quantum dispatch!`);
      setDonorName('');
    } catch (err) {
      setAddError(`Could not register surplus: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  const loadFullPuneScenario = async () => {
    try {
      const res = await api.getPuneFullScenario();
      setInstance(res);
      setInstanceId(res.instance_id);
    } catch (err) {
      setAddError(`Error loading Pune network: ${err.message}`);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Top Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #14532d 0%, #1a6b3c 60%, #22c55e 100%)',
        borderRadius: 16, padding: '24px 28px', color: 'white',
        boxShadow: '0 10px 25px -5px rgba(26, 107, 60, 0.3)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <ShieldCheck size={24} />
              <span style={{ fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.08em', background: 'rgba(255,255,255,0.2)', padding: '2px 8px', borderRadius: 99 }}>
                Admin Operations Desk
              </span>
            </div>
            <h1 style={{ fontSize: 24, fontWeight: 800, margin: '4px 0 0 0', letterSpacing: '-0.03em' }}>
              Pune Food Redistribution & NGO Network
            </h1>
            <p style={{ fontSize: 14, color: '#dcfce7', margin: '6px 0 0 0', maxWidth: 640, lineHeight: 1.4 }}>
              Operational control for verified Pune Food NGOs, Food Donors & Suppliers. Monitor live needy requests and trigger weather-adaptive quantum optimization.
            </p>
          </div>

          {/* Quick Actions */}
          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <button
              onClick={() => onNavigate && onNavigate('supplier_portal')}
              style={{
                background: '#d97706', color: 'white',
                border: 'none', borderRadius: 10,
                padding: '10px 16px', fontSize: 13, fontWeight: 700,
                cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 6,
                boxShadow: '0 4px 12px rgba(217, 119, 6, 0.4)',
              }}
            >
              <Store size={16} />
              Open Food Suppliers Portal
            </button>

            <button
              onClick={() => setShowWeatherModal(true)}
              style={{
                background: 'rgba(255,255,255,0.2)',
                backdropFilter: 'blur(8px)',
                border: '1px solid rgba(255,255,255,0.3)',
                color: 'white', borderRadius: 10,
                padding: '10px 16px', fontSize: 13, fontWeight: 700,
                cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 6,
              }}
            >
              <Thermometer size={16} />
              Simulate Weather ({weather.temperature_c}°C)
            </button>

            <button
              onClick={() => onNavigate && onNavigate('solve')}
              style={{
                background: '#e8500a', color: 'white',
                border: 'none', borderRadius: 10,
                padding: '10px 18px', fontSize: 13, fontWeight: 700,
                cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 6,
                boxShadow: '0 4px 12px rgba(232, 80, 10, 0.4)',
              }}
            >
              <Play size={15} fill="white" />
              Run Quantum & ILP Solvers
            </button>
          </div>
        </div>
      </div>

      {/* Network Stats Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 16 }}>
        <div style={{ background: 'white', padding: '18px 20px', borderRadius: 14, border: '1px solid #e2e8f0' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: '#64748b', textTransform: 'uppercase' }}>Verified NGOs</span>
            <Building2 size={20} className="text-forest-600" />
          </div>
          <div style={{ fontSize: 24, fontWeight: 800, color: '#0f172a' }}>{puneNgos.length || 16} Hubs</div>
          <span style={{ fontSize: 12, color: '#16a34a', fontWeight: 600 }}>Pune metropolitan area</span>
        </div>

        <div style={{ background: 'white', padding: '18px 20px', borderRadius: 14, border: '1px solid #e2e8f0' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: '#64748b', textTransform: 'uppercase' }}>Food Suppliers</span>
            <Store size={20} className="text-amber-600" />
          </div>
          <div style={{ fontSize: 24, fontWeight: 800, color: '#0f172a' }}>{supplierDonations.length} Active</div>
          <span style={{ fontSize: 12, color: '#d97706', fontWeight: 600 }}>Weddings, Hotels & Corporates</span>
        </div>

        <div style={{ background: 'white', padding: '18px 20px', borderRadius: 14, border: '1px solid #e2e8f0' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: '#64748b', textTransform: 'uppercase' }}>Needy Requests</span>
            <Users size={20} className="text-sky-600" />
          </div>
          <div style={{ fontSize: 24, fontWeight: 800, color: '#0f172a' }}>{needyRequests.length} Active</div>
          <span style={{ fontSize: 12, color: '#0284c7', fontWeight: 600 }}>Matched & Pinned on Map</span>
        </div>

        <div style={{ background: 'white', padding: '18px 20px', borderRadius: 14, border: '1px solid #e2e8f0' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontSize: 12, fontWeight: 700, color: '#64748b', textTransform: 'uppercase' }}>Food Value Saved</span>
            <Flame size={20} className="text-emerald-600" />
          </div>
          <div style={{ fontSize: 24, fontWeight: 800, color: '#16a34a' }}>
            ₹{supplierMetrics.total_value_inr.toLocaleString('en-IN')}
          </div>
          <span style={{ fontSize: 12, color: '#64748b' }}>{supplierMetrics.total_kg_rescued} kg rescued</span>
        </div>
      </div>

      {/* Main Row: Map View + Supplier Registration Form */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr minmax(360px, 420px)', gap: 24 }}>
        {/* Left: Map of All 16 Verified Pune NGOs and Donors */}
        <div style={{
          background: 'white', borderRadius: 16,
          border: '1px solid #e2e8f0', overflow: 'hidden',
          boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
          height: 520,
        }}>
          <MapView
            instance={instance}
            allNgos={puneNgos}
            needyRequests={needyRequests}
            supplierDonations={supplierDonations}
            weather={weather}
            showAllPuneNgos={true}
          />
        </div>

        {/* Right: Register New Surplus Food Batch */}
        <div style={{
          background: 'white', borderRadius: 16,
          border: '1px solid #e2e8f0', padding: 24,
          boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
        }}>
          <h2 style={{ fontSize: 16, fontWeight: 800, color: '#0f172a', margin: '0 0 4px 0', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Plus size={18} className="text-forest-600" />
            Add Surplus Food Supply Batch
          </h2>
          <p style={{ fontSize: 12, color: '#64748b', margin: '0 0 16px 0' }}>
            Register new perishable food batch for quantum redistribution
          </p>

          <form onSubmit={handleAddDonation} style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                Supplier / Restaurant Name
              </label>
              <input
                type="text"
                required
                value={donorName}
                onChange={(e) => setDonorName(e.target.value)}
                placeholder="e.g., FC Road Metro Bistro"
                style={{
                  width: '100%', padding: '8px 12px', borderRadius: 8,
                  border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                  outline: 'none', boxSizing: 'border-box',
                }}
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Food Category
                </label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  style={{
                    width: '100%', padding: '8px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box', background: 'white',
                  }}
                >
                  <option value="cooked_meals">Cooked Meals</option>
                  <option value="produce">Produce / Veggies</option>
                  <option value="bakery">Bakery / Bread</option>
                  <option value="dairy">Dairy</option>
                  <option value="canned_goods">Canned Goods</option>
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Surplus Quantity (kg)
                </label>
                <input
                  type="number"
                  min="5"
                  max="1000"
                  required
                  value={quantityKg}
                  onChange={(e) => setQuantityKg(e.target.value)}
                  style={{
                    width: '100%', padding: '8px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box',
                  }}
                />
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Expiry Hours
                </label>
                <input
                  type="number"
                  min="1"
                  max="72"
                  required
                  value={expiryHours}
                  onChange={(e) => setExpiryHours(e.target.value)}
                  style={{
                    width: '100%', padding: '8px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box',
                  }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Pune Locality
                </label>
                <input
                  type="text"
                  value={locality}
                  onChange={(e) => setLocality(e.target.value)}
                  placeholder="Shivajinagar"
                  style={{
                    width: '100%', padding: '8px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box',
                  }}
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={submitting}
              style={{
                marginTop: 6,
                background: '#1a6b3c', color: 'white', border: 'none',
                borderRadius: 8, padding: '10px 16px', fontSize: 13,
                fontWeight: 700, cursor: submitting ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6,
              }}
            >
              <PackageCheck size={16} />
              {submitting ? 'Registering...' : 'Register Surplus Supply'}
            </button>
          </form>

          {addSuccess && (
            <div style={{
              marginTop: 12, padding: '10px 12px', borderRadius: 8,
              background: '#f0fdf4', border: '1px solid #bbf7d0',
              fontSize: 12, color: '#166534', fontWeight: 600,
              display: 'flex', alignItems: 'center', gap: 6,
            }}>
              <CheckCircle2 size={14} />
              {addSuccess}
            </div>
          )}
          {addError && (
            <div style={{
              marginTop: 12, padding: '10px 12px', borderRadius: 8,
              background: '#fff1f2', border: '1px solid #fca5a5',
              fontSize: 12, color: '#be123c', fontWeight: 600,
              display: 'flex', alignItems: 'center', gap: 6,
            }}>
              <AlertCircle size={14} />
              {addError}
            </div>
          )}
        </div>
      </div>

      {/* Roster of 16 Verified Pune Food NGOs */}
      <div style={{
        background: 'white', borderRadius: 16,
        border: '1px solid #e2e8f0', padding: 24,
        boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 16 }}>
          <div>
            <h2 style={{ fontSize: 17, fontWeight: 800, color: '#0f172a', margin: 0 }}>
              Pune Verified Food NGO Network Directory (16 Centers)
            </h2>
            <p style={{ fontSize: 13, color: '#64748b', margin: '3px 0 0 0' }}>
              Full database of certified redistribution NGOs across key Pune corridors
            </p>
          </div>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 13 }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #e2e8f0', textAlign: 'left', color: '#64748b' }}>
                <th style={{ padding: '10px 12px' }}>NGO Organization</th>
                <th style={{ padding: '10px 12px' }}>Locality / Area</th>
                <th style={{ padding: '10px 12px' }}>Demand Quota</th>
                <th style={{ padding: '10px 12px' }}>Beneficiaries</th>
                <th style={{ padding: '10px 12px' }}>Accepted Categories</th>
                <th style={{ padding: '10px 12px' }}>Direct Contact Desk</th>
              </tr>
            </thead>
            <tbody>
              {puneNgos.map((ngo, idx) => (
                <tr key={ngo.id} style={{ borderBottom: '1px solid #f1f5f9', background: idx % 2 === 0 ? '#fafaf9' : 'white' }}>
                  <td style={{ padding: '12px', fontWeight: 700, color: '#0f172a' }}>
                    {ngo.name}
                  </td>
                  <td style={{ padding: '12px', color: '#475569' }}>
                    📍 {ngo.locality}
                  </td>
                  <td style={{ padding: '12px', fontWeight: 700, color: '#1a6b3c' }}>
                    {ngo.demand_kg} kg
                  </td>
                  <td style={{ padding: '12px', color: '#475569' }}>
                    {ngo.beneficiaries || 200}+ fed/day
                  </td>
                  <td style={{ padding: '12px', color: '#64748b' }}>
                    {ngo.accepted_categories?.join(', ')}
                  </td>
                  <td style={{ padding: '12px', color: '#166534', fontWeight: 600 }}>
                    {ngo.contact}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
