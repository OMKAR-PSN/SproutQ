import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../utils/api';
import MapView from '../components/MapView';
import {
  HeartHandshake, MapPin, Send, CheckCircle2, Building2,
  Phone, Utensils, AlertCircle, Clock, Navigation, Compass,
  Sparkles,
} from 'lucide-react';

const PUNE_LOCALITIES = [
  { name: 'Shivajinagar / FC Road', lat: 18.5314, lon: 73.8446 },
  { name: 'Kothrud / Paud Road', lat: 18.5074, lon: 73.8077 },
  { name: 'Swargate / Sadashiv Peth', lat: 18.5018, lon: 73.8585 },
  { name: 'Viman Nagar', lat: 18.5679, lon: 73.9143 },
  { name: 'Hinjawadi IT Hub', lat: 18.5913, lon: 73.7389 },
  { name: 'Hadapsar / Magarpatta', lat: 18.5089, lon: 73.9260 },
  { name: 'Aundh / Baner', lat: 18.5590, lon: 73.8040 },
  { name: 'PCMC / Nigdi / Bhosari', lat: 18.6512, lon: 73.7667 },
  { name: 'Katraj / Bibwewadi', lat: 18.4575, lon: 73.8565 },
  { name: 'Pune Camp / Station', lat: 18.5112, lon: 73.8791 },
  { name: 'Kalyani Nagar', lat: 18.5492, lon: 73.9038 },
  { name: 'Wagholi / Nagar Road', lat: 18.5806, lon: 73.9782 },
];

export default function UserPortalScreen() {
  const {
    user, puneNgos, needyRequests, addNeedyRequest,
    supplierDonations,
    instance, weather,
  } = useApp();

  const [requesterName, setRequesterName] = useState(user?.name || 'Community Food Relief Requester');
  const [category, setCategory] = useState('cooked_meals');
  const [servingsOrKg, setServingsOrKg] = useState(25);
  const [urgency, setUrgency] = useState(3);
  const [selectedLocality, setSelectedLocality] = useState(PUNE_LOCALITIES[1].name);
  const [contactPhone, setContactPhone] = useState('+91 98220 44551');
  const [notes, setNotes] = useState('Urgent meal aid for community shelter');
  const [submitting, setSubmitting] = useState(false);
  const [successResult, setSuccessResult] = useState(null);
  const [submitError, setSubmitError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setSuccessResult(null);

    const locObj = PUNE_LOCALITIES.find(l => l.name === selectedLocality) || PUNE_LOCALITIES[0];

    try {
      const res = await api.submitNeedyRequest({
        instance_id: instance?.instance_id || null,
        requester_name: requesterName,
        category,
        servings_or_kg: parseFloat(servingsOrKg),
        urgency: parseInt(urgency, 10),
        locality: selectedLocality,
        lat: locObj.lat + (Math.random() - 0.5) * 0.005,
        lon: locObj.lon + (Math.random() - 0.5) * 0.005,
        contact_phone: contactPhone,
        notes,
      });

      addNeedyRequest(res.request);
      setSuccessResult(res);
      setSubmitError('');
    } catch (err) {
      setSubmitError(`Could not submit request: ${err.message}`);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {/* Top Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #0369a1 0%, #0284c7 60%, #38bdf8 100%)',
        borderRadius: 16, padding: '24px 28px', color: 'white',
        boxShadow: '0 10px 25px -5px rgba(2, 132, 199, 0.3)',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <HeartHandshake size={24} />
              <span style={{ fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.08em', background: 'rgba(255,255,255,0.2)', padding: '2px 8px', borderRadius: 99 }}>
                Citizen & Shelter Portal
              </span>
            </div>
            <h1 style={{ fontSize: 24, fontWeight: 800, margin: '4px 0 0 0', letterSpacing: '-0.03em' }}>
              Pune Food Relief & Meal Assistance
            </h1>
            <p style={{ fontSize: 14, color: '#e0f2fe', margin: '6px 0 0 0', maxWidth: 620, lineHeight: 1.4 }}>
              Submit an urgent meal aid request. SproutQ automatically pins your location on the Pune map and matches your requirement with the nearest verified Food NGO hub.
            </p>
          </div>

          <div style={{
            background: 'rgba(255,255,255,0.15)',
            backdropFilter: 'blur(8px)',
            borderRadius: 12, padding: '12px 18px',
            border: '1px solid rgba(255,255,255,0.25)',
            textAlign: 'right',
          }}>
            <div style={{ fontSize: 11, color: '#e0f2fe', fontWeight: 600 }}>Active City Focus</div>
            <div style={{ fontSize: 18, fontWeight: 800, display: 'flex', alignItems: 'center', gap: 6, justifyContent: 'flex-end' }}>
              <MapPin size={16} /> Pune, Maharashtra
            </div>
            <div style={{ fontSize: 11, color: '#bae6fd', marginTop: 2 }}>
              16 Verified Food NGOs Online
            </div>
          </div>
        </div>
      </div>

      {/* Main Grid: Request Form (Left) + Interactive Pune Map (Right) */}
      <div style={{ display: 'grid', gridTemplateColumns: 'minmax(360px, 440px) 1fr', gap: 24 }}>
        {/* Form Card */}
        <div style={{
          background: 'white', borderRadius: 16,
          border: '1px solid #e2e8f0', padding: 24,
          boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
        }}>
          <h2 style={{ fontSize: 17, fontWeight: 800, color: '#0f172a', margin: '0 0 4px 0', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Utensils size={18} className="text-sky-600" />
            Request Meal / Food Aid
          </h2>
          <p style={{ fontSize: 13, color: '#64748b', margin: '0 0 18px 0' }}>
            Pin your location and specify your food requirements
          </p>

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {/* Requester Name */}
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                Requester / Shelter / Community Name
              </label>
              <input
                type="text"
                required
                value={requesterName}
                onChange={(e) => setRequesterName(e.target.value)}
                placeholder="e.g., Kothrud Senior Care Home"
                style={{
                  width: '100%', padding: '9px 12px', borderRadius: 8,
                  border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                  outline: 'none', boxSizing: 'border-box',
                }}
              />
            </div>

            {/* Locality in Pune */}
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: 4 }}><MapPin size={12} style={{ color: '#64748b' }} /> Pune Locality / Area</span>
              </label>
              <select
                value={selectedLocality}
                onChange={(e) => setSelectedLocality(e.target.value)}
                style={{
                  width: '100%', padding: '9px 12px', borderRadius: 8,
                  border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                  outline: 'none', boxSizing: 'border-box', background: 'white',
                }}
              >
                {PUNE_LOCALITIES.map(loc => (
                  <option key={loc.name} value={loc.name}>
                    {loc.name}
                  </option>
                ))}
              </select>
            </div>

            {/* Food Category & Portions Row */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Food Category
                </label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  style={{
                    width: '100%', padding: '9px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box', background: 'white',
                  }}
                >
                  <option value="cooked_meals">Cooked Meals</option>
                  <option value="produce">Fresh Produce / Veggies</option>
                  <option value="bakery">Bakery / Bread</option>
                  <option value="dairy">Dairy Products</option>
                  <option value="canned_goods">Dry / Canned Staples</option>
                </select>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                  Quantity (kg / meals)
                </label>
                <input
                  type="number"
                  min="1"
                  max="500"
                  required
                  value={servingsOrKg}
                  onChange={(e) => setServingsOrKg(e.target.value)}
                  style={{
                    width: '100%', padding: '9px 12px', borderRadius: 8,
                    border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                    outline: 'none', boxSizing: 'border-box',
                  }}
                />
              </div>
            </div>

            {/* Urgency Priority */}
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                Urgency Level
              </label>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8 }}>
                {[
                  { level: 1, label: 'Standard (24h)', color: '#16a34a' },
                  { level: 2, label: 'High (6-12h)', color: '#d97706' },
                  { level: 3, label: 'Critical (Immediate)', color: '#dc2626' },
                ].map(u => (
                  <button
                    key={u.level}
                    type="button"
                    onClick={() => setUrgency(u.level)}
                    style={{
                      padding: '8px 4px', borderRadius: 8,
                      border: `1.5px solid ${urgency === u.level ? u.color : '#e2e8f0'}`,
                      background: urgency === u.level ? `${u.color}15` : 'white',
                      color: urgency === u.level ? u.color : '#64748b',
                      fontSize: 11, fontWeight: 700, cursor: 'pointer',
                    }}
                  >
                    {u.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Phone contact */}
            <div>
              <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 4 }}>
                Contact Phone Number
              </label>
              <input
                type="text"
                value={contactPhone}
                onChange={(e) => setContactPhone(e.target.value)}
                placeholder="+91 98220 xxxxx"
                style={{
                  width: '100%', padding: '9px 12px', borderRadius: 8,
                  border: '1px solid #cbd5e1', fontSize: 13, color: '#0f172a',
                  outline: 'none', boxSizing: 'border-box',
                }}
              />
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={submitting}
              style={{
                marginTop: 8,
                background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)',
                color: 'white', border: 'none', borderRadius: 10,
                padding: '12px 20px', fontSize: 14, fontWeight: 700,
                cursor: submitting ? 'not-allowed' : 'pointer',
                display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8,
                boxShadow: '0 4px 14px rgba(2, 132, 199, 0.3)',
              }}
            >
              <Send size={16} />
              {submitting ? 'Registering Aid Pin…' : 'Submit & Pin Location on Map'}
            </button>
          </form>

          {/* Success Card Feedback */}
          {successResult && (
            <div style={{
              marginTop: 16, padding: '14px', borderRadius: 10,
              background: '#f0fdf4', border: '1px solid #bbf7d0',
              animation: 'fadeIn 0.3s ease-out',
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#166534', fontWeight: 700, fontSize: 14 }}>
                <CheckCircle2 size={18} />
                <span>Matched with Nearest Pune NGO!</span>
              </div>
              <p style={{ fontSize: 12, color: '#15803d', margin: '4px 0 0 0' }}>
                Your request has been pinned on the map and routed to <strong>{successResult.closest_ngo.name}</strong> ({successResult.closest_ngo.distance_km} km away).
              </p>
            </div>
          )}
          {submitError && (
            <div style={{
              marginTop: 12, padding: '10px 12px', borderRadius: 8,
              background: '#fff1f2', border: '1px solid #fca5a5',
              fontSize: 13, color: '#be123c', fontWeight: 600,
              display: 'flex', alignItems: 'center', gap: 6,
            }}>
              <AlertCircle size={14} />
              {submitError}
            </div>
          )}
        </div>

        {/* Right Column: Live Map & Nearby Relief Points */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{
            background: 'white', borderRadius: 16,
            border: '1px solid #e2e8f0', overflow: 'hidden',
            boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
            height: 480,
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

          {/* Nearby Verified Pune NGO Relief Points */}
          <div style={{
            background: 'white', borderRadius: 16,
            border: '1px solid #e2e8f0', padding: 20,
            boxShadow: '0 4px 12px rgba(0,0,0,0.03)',
          }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <Building2 size={18} className="text-forest-600" />
                <h3 style={{ fontSize: 15, fontWeight: 800, color: '#0f172a', margin: 0 }}>
                  Verified Pune Food NGO Centers ({puneNgos.length} Locations)
                </h3>
              </div>
              <span style={{ fontSize: 12, color: '#64748b', fontWeight: 600 }}>
                Sorted by Pune coverage
              </span>
            </div>

            <div style={{
              display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))',
              gap: 12, maxHeight: 220, overflowY: 'auto', paddingRight: 4,
            }}>
              {puneNgos.slice(0, 8).map(ngo => (
                <div
                  key={ngo.id}
                  style={{
                    padding: '10px 14px', borderRadius: 10,
                    background: '#f8fafc', border: '1px solid #e2e8f0',
                  }}
                >
                  <div style={{ fontWeight: 700, fontSize: 13, color: '#0f172a', marginBottom: 2 }}>
                    {ngo.name}
                  </div>
                  <div style={{ fontSize: 12, color: '#64748b', display: 'flex', alignItems: 'center', gap: 4 }}>
                    <MapPin size={11} style={{ color: '#94a3b8', flexShrink: 0 }} />
                    {ngo.locality}
                  </div>
                  <div style={{ fontSize: 11, color: '#1a6b3c', fontWeight: 600, marginTop: 4, display: 'flex', alignItems: 'center', gap: 4 }}>
                    <Phone size={11} style={{ flexShrink: 0 }} />
                    {ngo.contact}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
