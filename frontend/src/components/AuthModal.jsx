import { useState } from 'react';
import { useApp } from '../context/AppContext';
import { ShieldCheck, HeartHandshake, X, Check, Building2, User, ArrowRight } from 'lucide-react';

export default function AuthModal({ onClose }) {
  const { user, switchUserRole } = useApp();
  const [selectedRole, setSelectedRole] = useState(user.role || 'admin');
  const [customName, setCustomName] = useState('');
  const [customOrg, setCustomOrg] = useState('');

  const handleSelectRole = (role) => {
    setSelectedRole(role);
  };

  const handleConfirm = () => {
    switchUserRole(selectedRole, customName.trim() || null);
    onClose();
  };

  return (
    <div style={{
      position: 'fixed', inset: 0, zIndex: 1000,
      background: 'rgba(15, 23, 42, 0.65)',
      backdropFilter: 'blur(6px)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      padding: 16,
    }}>
      <div style={{
        background: 'white',
        borderRadius: 20,
        width: '100%', maxWidth: 540,
        boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
        border: '1px solid #e2e8f0',
        overflow: 'hidden',
        animation: 'fadeIn 0.2s ease-out',
      }}>
        {/* Header */}
        <div style={{
          padding: '20px 24px',
          borderBottom: '1px solid #f1f5f9',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          background: '#fafaf9',
        }}>
          <div>
            <h2 style={{ fontSize: 18, fontWeight: 800, color: '#0f172a', margin: 0 }}>
              Select Portal & Account Role
            </h2>
            <p style={{ fontSize: 13, color: '#64748b', margin: '3px 0 0 0' }}>
              Switch between operational management and needy community food requests
            </p>
          </div>
          <button
            onClick={onClose}
            style={{
              background: '#f1f5f9', border: 'none', borderRadius: '50%',
              width: 32, height: 32, display: 'flex', alignItems: 'center',
              justifyContent: 'center', cursor: 'pointer', color: '#64748b',
            }}
          >
            <X size={18} />
          </button>
        </div>

        {/* Role Cards Selection */}
        <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: 16 }}>
          {/* Card 1: Admin / Operations & Food Suppliers */}
          <div
            onClick={() => handleSelectRole('admin')}
            style={{
              padding: '18px',
              borderRadius: 14,
              border: `2px solid ${selectedRole === 'admin' ? '#1a6b3c' : '#e2e8f0'}`,
              background: selectedRole === 'admin' ? '#f0fdf4' : 'white',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              display: 'flex', gap: 14, alignItems: 'flex-start',
              position: 'relative',
            }}
          >
            <div style={{
              width: 44, height: 44, borderRadius: 12,
              background: selectedRole === 'admin' ? '#1a6b3c' : '#f1f5f9',
              color: selectedRole === 'admin' ? 'white' : '#64748b',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              flexShrink: 0,
            }}>
              <ShieldCheck size={24} />
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <h3 style={{ fontSize: 15, fontWeight: 700, color: '#0f172a', margin: 0 }}>
                  Admin Portal &mdash; NGO Owners & Suppliers
                </h3>
                {selectedRole === 'admin' && (
                  <span style={{
                    background: '#1a6b3c', color: 'white', borderRadius: 99,
                    padding: '2px 8px', fontSize: 11, fontWeight: 700,
                  }}>
                    Active Role
                  </span>
                )}
              </div>
              <p style={{ fontSize: 13, color: '#475569', margin: '4px 0 0 0', lineHeight: 1.4 }}>
                Manage 16+ verified Pune Food NGOs, register surplus food batches, execute Classical ILP & QAOA Quantum solvers, and simulate weather dispatch.
              </p>
              <div style={{ display: 'flex', gap: 8, marginTop: 10, flexWrap: 'wrap' }}>
                <span style={{ fontSize: 11, background: '#e2e8f0', color: '#334155', padding: '2px 8px', borderRadius: 6 }}>
                  Pune NGO Network
                </span>
                <span style={{ fontSize: 11, background: '#e2e8f0', color: '#334155', padding: '2px 8px', borderRadius: 6 }}>
                  Quantum QAOA Solver
                </span>
                <span style={{ fontSize: 11, background: '#e2e8f0', color: '#334155', padding: '2px 8px', borderRadius: 6 }}>
                  Weather Impact Modeler
                </span>
              </div>
            </div>
          </div>

          {/* Card 2: User / Needy Beneficiary */}
          <div
            onClick={() => handleSelectRole('user')}
            style={{
              padding: '18px',
              borderRadius: 14,
              border: `2px solid ${selectedRole === 'user' ? '#e8500a' : '#e2e8f0'}`,
              background: selectedRole === 'user' ? '#fff7ed' : 'white',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              display: 'flex', gap: 14, alignItems: 'flex-start',
              position: 'relative',
            }}
          >
            <div style={{
              width: 44, height: 44, borderRadius: 12,
              background: selectedRole === 'user' ? '#e8500a' : '#f1f5f9',
              color: selectedRole === 'user' ? 'white' : '#64748b',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              flexShrink: 0,
            }}>
              <HeartHandshake size={24} />
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <h3 style={{ fontSize: 15, fontWeight: 700, color: '#0f172a', margin: 0 }}>
                  User Portal &mdash; Needy / Food Requester
                </h3>
                {selectedRole === 'user' && (
                  <span style={{
                    background: '#e8500a', color: 'white', borderRadius: 99,
                    padding: '2px 8px', fontSize: 11, fontWeight: 700,
                  }}>
                    Active Role
                  </span>
                )}
              </div>
              <p style={{ fontSize: 13, color: '#475569', margin: '4px 0 0 0', lineHeight: 1.4 }}>
                For needy individuals, community kitchens, or shelters. Submit urgent food aid requests, pinpoint location on Pune map, and get matched to the nearest relief NGO.
              </p>
              <div style={{ display: 'flex', gap: 8, marginTop: 10, flexWrap: 'wrap' }}>
                <span style={{ fontSize: 11, background: '#ffedd5', color: '#9a3412', padding: '2px 8px', borderRadius: 6 }}>
                  Request Meal Aid
                </span>
                <span style={{ fontSize: 11, background: '#ffedd5', color: '#9a3412', padding: '2px 8px', borderRadius: 6 }}>
                  Live Location Pinning
                </span>
                <span style={{ fontSize: 11, background: '#ffedd5', color: '#9a3412', padding: '2px 8px', borderRadius: 6 }}>
                  Nearest Pune NGO Finder
                </span>
              </div>
            </div>
          </div>

          {/* Optional Name Override */}
          <div style={{ marginTop: 4 }}>
            <label style={{ display: 'block', fontSize: 12, fontWeight: 600, color: '#475569', marginBottom: 6 }}>
              Custom Display Name or Shelter Name (Optional)
            </label>
            <input
              type="text"
              placeholder={selectedRole === 'admin' ? "e.g., FC Road Operations Desk" : "e.g., Kothrud Senior Care Shelter"}
              value={customName}
              onChange={(e) => setCustomName(e.target.value)}
              style={{
                width: '100%', padding: '10px 14px', borderRadius: 8,
                border: '1px solid #cbd5e1', fontSize: 13, color: '#1e293b',
                outline: 'none', boxSizing: 'border-box',
              }}
            />
          </div>
        </div>

        {/* Footer Actions */}
        <div style={{
          padding: '16px 24px',
          background: '#fafaf9',
          borderTop: '1px solid #f1f5f9',
          display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        }}>
          <button
            onClick={onClose}
            style={{
              background: 'transparent', border: '1px solid #cbd5e1', borderRadius: 8,
              padding: '8px 18px', fontSize: 13, fontWeight: 600, color: '#64748b',
              cursor: 'pointer',
            }}
          >
            Cancel
          </button>
          <button
            onClick={handleConfirm}
            style={{
              background: selectedRole === 'admin' ? '#1a6b3c' : '#e8500a',
              color: 'white', border: 'none', borderRadius: 8,
              padding: '9px 22px', fontSize: 13, fontWeight: 700,
              cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 6,
              boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
            }}
          >
            Enter as {selectedRole === 'admin' ? 'Admin / Operator' : 'Needy Beneficiary'}
            <ArrowRight size={15} />
          </button>
        </div>
      </div>
    </div>
  );
}
