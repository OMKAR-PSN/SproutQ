const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : `HTTP ${res.status}: invalid request`);
  }
  const result = await res.json();
  if (["INVALID_INPUT", "SOLVER_FAILED", "EXECUTION_ERROR", "INFEASIBLE_RESULT", "Infeasible"].includes(result.status)) throw new Error(result.error || "No feasible allocation returned.");
  return result;
}

export const api = {
  /** POST /auth/login */
  login: (role = 'admin', username = null) =>
    request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ role, username }),
    }),

  /** GET /auth/me */
  getMe: (role = 'admin') => request(`/auth/me?role=${role}`),

  /** GET /cities */
  getCities: () => request('/cities'),

  /** GET /cities/pune/all-ngos */
  getAllPuneNgos: () => request('/cities/pune/all-ngos'),

  /** GET /cities/pune/all-sources */
  getAllPuneSources: () => request('/cities/pune/all-sources'),

  /** GET /instance/pune-full */
  getPuneFullScenario: () => request('/instance/pune-full'),

  /** POST /instance/generate */
  generateInstance: (n_sources = 4, n_ngos = 4, seed = null, city = 'pune') =>
    request('/instance/generate', {
      method: 'POST',
      body: JSON.stringify({ n_sources, n_ngos, seed: seed ?? undefined, city }),
    }),

  /** GET /instance/:id */
  getInstance: (id) => request(`/instance/${id}`),

  /** GET /weather/current */
  getCurrentWeather: (city = 'pune', lat = null, lon = null) => {
    const query = new URLSearchParams({ city });
    if (lat) query.append('lat', lat);
    if (lon) query.append('lon', lon);
    return request(`/weather/current?${query.toString()}`);
  },

  /** GET /weather/analysis */
  getWeatherAnalysis: (city = 'pune', lat = null, lon = null) => {
    const query = new URLSearchParams({ city });
    if (lat) query.append('lat', lat);
    if (lon) query.append('lon', lon);
    return request(`/weather/analysis?${query.toString()}`);
  },

  /** GET /weather/forecast */
  getWeatherForecast: (city = 'pune', hours = 12) => {
    const query = new URLSearchParams({ city, hours });
    return request(`/weather/forecast?${query.toString()}`);
  },

  /** POST /weather/instance-impact */
  getInstanceWeatherImpact: (payload = {}) =>
    request('/weather/instance-impact', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** POST /weather/simulate */
  simulateWeather: (payload) =>
    request('/weather/simulate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** GET /weather/presets */
  getWeatherPresets: () => request('/weather/presets'),

  /** POST /solve/classical */
  solveClassical: (instance_id, weather = null, model = 'continuous') =>
    request('/solve/classical?model=' + encodeURIComponent(model), {
      method: 'POST',
      body: JSON.stringify({ instance_id, weather, model_type: model }),
    }),

  /** POST /solve/quantum */
  solveQuantum: (instance_id, reps = 2, weather = null) =>
    request('/solve/quantum', {
      method: 'POST',
      body: JSON.stringify({ instance_id, reps, weather }),
    }),

  /** POST /solve/compare */
  solveCompare: (instance_id, weather = null) =>
    request('/solve/compare', {
      method: 'POST',
      body: JSON.stringify({ instance_id, weather }),
    }),

  /** GET /benchmarks */
  getBenchmarks: () => request('/benchmarks'),

  /** POST /needy/request */
  submitNeedyRequest: (payload) =>
    request('/needy/request', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** GET /needy/requests */
  getNeedyRequests: () => request('/needy/requests'),

  /** GET /needy/nearby-relief */
  getNearbyRelief: (lat = 18.5204, lon = 73.8567, category = null) => {
    const query = new URLSearchParams({ lat, lon });
    if (category) query.append('category', category);
    return request(`/needy/nearby-relief?${query.toString()}`);
  },

  /** POST /supplier/donate */
  donateSupplierSurplus: (payload) =>
    request('/supplier/donate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** GET /supplier/donations */
  getSupplierDonations: (filters = {}) => {
    const query = new URLSearchParams();
    if (filters.supplier_type) query.append('supplier_type', filters.supplier_type);
    if (filters.category) query.append('category', filters.category);
    if (filters.status) query.append('status', filters.status);
    if (filters.limit) query.append('limit', filters.limit);
    const qs = query.toString();
    return request(`/supplier/donations${qs ? `?${qs}` : ''}`);
  },

  /** GET /supplier/nearest-ngos */
  getNearestNgosForSupplier: (lat = 18.5204, lon = 73.8567, category = 'cooked_meals', limit = 5) => {
    const query = new URLSearchParams({ lat, lon, category, limit });
    return request(`/supplier/nearest-ngos?${query.toString()}`);
  },

  /** PATCH /supplier/donations/:id/status */
  updateSupplierDonationStatus: (donationId, status, notes = null) =>
    request(`/supplier/donations/${donationId}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status, notes }),
    }),

  /** POST /consumer/donate */
  donateSurplus: (payload) =>
    request('/consumer/donate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** GET /consumer/stats */
  getConsumerStats: () => request('/consumer/stats'),

  /** GET /health */
  health: () => request('/health'),

  // -------------------------------------------------------------------------
  // Offer / reservation workflow (P0)
  // -------------------------------------------------------------------------

  /** POST /supplier/donate — persistent donation + automatic offer attempt */
  donateSupplierSurplusPersistent: (payload) =>
    request('/supplier/donate', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  /** GET /supplier/donations/:id — single donation + full offer history */
  getSupplierDonation: (id) => request(`/supplier/donations/${id}`),

  /** POST /supplier/donations/:id/cancel */
  cancelDonation: (id) =>
    request(`/supplier/donations/${id}/cancel`, { method: 'POST' }),

  /** GET /offers/:id */
  getOffer: (id) => request(`/offers/${id}`),

  /** POST /offers/:id/accept — idempotent; NGO accepts its pending offer */
  acceptOffer: (id) =>
    request(`/offers/${id}/accept`, { method: 'POST' }),

  /** POST /offers/:id/reject — idempotent; releases reservation; triggers re-match */
  rejectOffer: (id, notes = '') =>
    request(`/offers/${id}/reject`, {
      method: 'POST',
      body: JSON.stringify({ notes }),
    }),

  /** GET /ngo/:ngoId/offers — pending offers for a given NGO */
  getNgoOffers: (ngoId) => request(`/ngo/${ngoId}/offers`),

  /** GET /ngo/capacities — all NGO physical + remaining capacities */
  getNgoCapacities: () => request('/ngo/capacities'),

  /** GET /supplier/nearest-ngos — compatible NGOs with capacity info */
  getNearestNgosFiltered: (lat = 18.5204, lon = 73.8567, category = 'cooked_meals', quantityKg = 0, limit = 5) => {
    const q = new URLSearchParams({ lat, lon, category, quantity_kg: quantityKg, limit });
    return request(`/supplier/nearest-ngos?${q.toString()}`);
  },
};
