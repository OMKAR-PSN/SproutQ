// Food category -> colour mapping for map markers
export const CATEGORY_COLORS = {
  produce:     '#16a34a', // forest green
  dairy:       '#0284c7', // sky blue
  bakery:      '#d97706', // amber
  cooked_meals:'#dc2626', // red
  canned_goods:'#7c3aed', // violet
};

export const getCategoryColor = (category) =>
  CATEGORY_COLORS[category] ?? '#6b7280';

// Solver line colours
export const CLASSICAL_COLOR = '#1a6b3c';  // forest green
export const QUANTUM_COLOR   = '#5b21b6';  // purple (quantum)

// NGO marker size range (px) based on demand_kg
export const ngoMarkerRadius = (demand_kg) => {
  const min = 8, max = 20, dMin = 30, dMax = 150;
  return min + ((demand_kg - dMin) / (dMax - dMin)) * (max - min);
};
