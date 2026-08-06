import { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { api } from '../utils/api';

const AppContext = createContext(null);

const DEFAULT_ADMIN_USER = {
  id: 'USR-ADM-01',
  username: 'admin@sproutq.org',
  name: 'Pune Operations & Supplier Desk',
  role: 'admin',
  organization: 'SproutQ Logistics & Pune NGO Council',
  locality: 'Shivajinagar, Pune',
  phone: '+91 20 2553 0100',
  badge: 'Admin / NGO & Supplier Operations',
};

const DEFAULT_NEEDY_USER = {
  id: 'USR-NEED-01',
  username: 'relief@punecommunity.org',
  name: 'Kothrud Community Food Aid Requester',
  role: 'user',
  organization: 'Citizen / Needy Beneficiary Desk',
  locality: 'Kothrud, Pune',
  phone: '+91 98220 44551',
  badge: 'Needy Requester / Beneficiary',
};

export function AppProvider({ children }) {
  // ---- Auth & Role State ----
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('sproutq_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [isLoggedIn, setIsLoggedIn] = useState(() => {
    try {
      const saved = localStorage.getItem('sproutq_user');
      return !!saved;
    } catch {
      return false;
    }
  });

  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showWeatherModal, setShowWeatherModal] = useState(false);

  const loginUser = useCallback((userData) => {
    const newUser = {
      id: userData.role === 'ngo' ? `USR-NGO-${Date.now().toString().slice(-4)}` : `USR-VND-${Date.now().toString().slice(-4)}`,
      username: userData.email || `${userData.role}@sproutq.org`,
      name: userData.name,
      role: userData.role, // 'ngo' or 'vendor'
      organization: userData.organization || userData.name,
      locality: userData.locality || 'Kothrud, Pune',
      phone: userData.phone || '+91 20 2553 0100',
      badge: userData.badge || (userData.role === 'ngo' ? 'NGO / Relief Organization' : 'Food Vendor / Surplus Donor'),
    };
    setUser(newUser);
    setIsLoggedIn(true);
    try {
      localStorage.setItem('sproutq_user', JSON.stringify(newUser));
    } catch { /* ignore */ }
  }, []);

  const logoutUser = useCallback(() => {
    setUser(null);
    setIsLoggedIn(false);
    try {
      localStorage.removeItem('sproutq_user');
    } catch { /* ignore */ }
  }, []);

  const switchUserRole = useCallback((role, customName = null) => {
    const base = role === 'user' || role === 'vendor' ? DEFAULT_NEEDY_USER : DEFAULT_ADMIN_USER;
    const updated = {
      ...base,
      role,
      ...(customName ? { name: customName, username: `${customName.toLowerCase().replace(/\s+/g, '')}@pune.org` } : {}),
    };
    setUser(updated);
    setIsLoggedIn(true);
    try {
      localStorage.setItem('sproutq_user', JSON.stringify(updated));
    } catch { /* ignore */ }
  }, []);

  // ---- Weather Intelligence State ----
  const [weather, setWeather] = useState({
    temperature_c: 27.5,
    humidity_pct: 55,
    rainfall_mm: 0.0,
    condition: 'Optimal / Clear',
    spoilage_multiplier: 1.15,
    transit_delay_multiplier: 1.0,
    risk_level: 'OPTIMAL',
    advisory: 'Optimal conditions across Pune. Standard redistribution schedules active.',
    is_override: false,
  });

  const refreshWeather = useCallback(async () => {
    try {
      const data = await api.getWeatherAnalysis('pune');
      setWeather(data);
    } catch {
      try {
        const fallback = await api.getCurrentWeather('pune');
        setWeather(fallback);
      } catch { /* fallback to current */ }
    }
  }, []);

  // ---- Instance & City State (Pune Priority) ----
  const [selectedCity, setSelectedCity] = useState('pune');
  const [instance, setInstance] = useState(null);
  const [instanceId, setInstanceId] = useState(null);
  const [nSources, setNSources] = useState(4);
  const [nNgos, setNNgos] = useState(4);

  // ---- Pune Verified Datasets & Supplier Donations ----
  const [puneNgos, setPuneNgos] = useState([]);
  const [puneSources, setPuneSources] = useState([]);
  const [supplierDonations, setSupplierDonations] = useState([]);
  const [supplierMetrics, setSupplierMetrics] = useState({
    total_donations_count: 0,
    total_kg_rescued: 0,
    total_servings_fed: 0,
    total_value_inr: 0,
    total_co2_saved_kg: 0,
    active_connected_ngos: 0,
  });

  const refreshSupplierDonations = useCallback(async (filters = {}) => {
    try {
      const res = await api.getSupplierDonations(filters);
      if (res?.donations) setSupplierDonations(res.donations);
      if (res?.metrics) setSupplierMetrics(res.metrics);
    } catch { /* ignore */ }
  }, []);

  const [needyRequests, setNeedyRequests] = useState([
    {
      id: 'NEED-DEMO-01',
      requester_name: 'Kothrud Shelter for Senior Citizens',
      category: 'cooked_meals',
      servings_or_kg: 35.0,
      urgency: 3,
      locality: 'Kothrud / Paud Road',
      lat: 18.5065,
      lon: 73.8090,
      contact_phone: '+91 98220 44551',
      notes: 'Hot lunch meals needed for 70 senior residents.',
      status: 'Allocated to Nearest NGO Hub',
      closest_ngo: {
        id: 'NGO_PUN_05',
        name: 'Seva Sahayog Foundation (Food Relief Cell)',
        locality: 'Kothrud / Paud Road',
        distance_km: 0.35,
        contact: 'Community Coordinator (+91 20 2538 4411)',
      },
    },
    {
      id: 'NEED-DEMO-02',
      requester_name: 'Hinjawadi Migrant Worker Relief Kitchen',
      category: 'produce',
      servings_or_kg: 60.0,
      urgency: 2,
      locality: 'Hinjawadi IT Hub',
      lat: 18.5880,
      lon: 73.7410,
      contact_phone: '+91 94220 18833',
      notes: 'Fresh vegetables and lentils required for evening community dinner.',
      status: 'Allocated to Nearest NGO Hub',
      closest_ngo: {
        id: 'NGO_PUN_12',
        name: 'Tara Mobile Creches Kitchen',
        locality: 'Hinjawadi IT Hub',
        distance_km: 0.42,
        contact: 'Creche Kitchen (+91 20 6653 2200)',
      },
    }
  ]);
  const [activeUserRequest, setActiveUserRequest] = useState(null);

  // ---- Solvers Results ----
  const [classicalResult, setClassicalResult] = useState(null);
  const [quantumResult, setQuantumResult] = useState(null);
  const [compareResult, setCompareResult] = useState(null);

  // ---- Loading states ----
  const [loadingGenerate, setLoadingGenerate] = useState(false);
  const [loadingClassical, setLoadingClassical] = useState(false);
  const [loadingQuantum, setLoadingQuantum] = useState(false);
  const [loadingCompare, setLoadingCompare] = useState(false);
  const [quantumPhase, setQuantumPhase] = useState('');

  // ---- Errors ----
  const [error, setError] = useState(null);
  const clearError = () => setError(null);

  // Load Pune verified databases and supplier donations on mount
  useEffect(() => {
    let mounted = true;
    api.getAllPuneNgos().then(res => {
      if (mounted && res?.ngos) setPuneNgos(res.ngos);
    }).catch(() => {});

    api.getAllPuneSources().then(res => {
      if (mounted && res?.sources) setPuneSources(res.sources);
    }).catch(() => {});

    refreshSupplierDonations();
    refreshWeather();

    return () => { mounted = false; };
  }, [refreshWeather, refreshSupplierDonations]);

  const resetResults = () => {
    setClassicalResult(null);
    setQuantumResult(null);
    setCompareResult(null);
    setQuantumPhase('');
  };

  const resetAll = () => {
    setInstance(null);
    setInstanceId(null);
    setClassicalResult(null);
    setQuantumResult(null);
    setCompareResult(null);
    setQuantumPhase('');
    setError(null);
  };

  const addNeedyRequest = (newReq) => {
    setNeedyRequests(prev => [newReq, ...prev]);
    setActiveUserRequest(newReq);
  };

  const addSupplierDonation = (newDonation) => {
    setSupplierDonations(prev => [newDonation, ...prev]);
    setSupplierMetrics(prev => ({
      ...prev,
      total_donations_count: prev.total_donations_count + 1,
      total_kg_rescued: prev.total_kg_rescued + (newDonation.quantity_kg || 0),
      total_servings_fed: prev.total_servings_fed + (newDonation.servings_count || 0),
      total_value_inr: prev.total_value_inr + (newDonation.food_value_inr || 0),
      total_co2_saved_kg: prev.total_co2_saved_kg + (newDonation.co2_saved_kg || 0),
    }));
  };

  const updateDonationStatus = async (donationId, status, notes = null) => {
    try {
      const res = await api.updateSupplierDonationStatus(donationId, status, notes);
      setSupplierDonations(prev =>
        prev.map(d => (d.id === donationId ? { ...d, status, ...(notes ? { status_notes: notes } : {}) } : d))
      );
      return res;
    } catch (err) {
      throw err;
    }
  };

  return (
    <AppContext.Provider value={{
      user, isLoggedIn, loginUser, logoutUser, switchUserRole,
      showAuthModal, setShowAuthModal,
      showWeatherModal, setShowWeatherModal,
      weather, setWeather, refreshWeather,
      selectedCity, setSelectedCity,
      puneNgos, puneSources,
      supplierDonations, setSupplierDonations,
      supplierMetrics, refreshSupplierDonations,
      addSupplierDonation, updateDonationStatus,
      needyRequests, addNeedyRequest,
      activeUserRequest, setActiveUserRequest,
      instance, setInstance,
      instanceId, setInstanceId,
      nSources, setNSources,
      nNgos, setNNgos,
      classicalResult, setClassicalResult,
      quantumResult, setQuantumResult,
      compareResult, setCompareResult,
      loadingGenerate, setLoadingGenerate,
      loadingClassical, setLoadingClassical,
      loadingQuantum, setLoadingQuantum,
      loadingCompare, setLoadingCompare,
      quantumPhase, setQuantumPhase,
      error, setError, clearError,
      resetResults,
      resetAll,
    }}>
      {children}
    </AppContext.Provider>
  );
}

export const useApp = () => {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be inside AppProvider');
  return ctx;
};
