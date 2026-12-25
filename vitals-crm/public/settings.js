// Business settings and company details: what they are called and what is allowed. Shared by the Settings screen and the server.
export const SETTINGS = {
  vat_pct: { label: 'VAT for medicines with no rate of their own (%)', max: 100 },
  payment_days: { label: 'Days to pay after delivery', max: 365, whole: true },
  quote_days: { label: 'Quotations are valid (days)', min: 1, max: 365, whole: true },
  lead_days: { label: 'Supplier delivery takes (days)', max: 365, whole: true },
  cover_days: { label: 'Order enough stock for (days)', max: 730, whole: true },
  bulk_min_aed: { label: 'Bulk order starts at (AED)' },
  aed_per_point: { label: 'AED spent per point', min: 0.01 },
  point_value_fils: { label: 'Value of one point (fils)', min: 1, whole: true },
  expiry_days: { label: 'Points last (days)', min: 1, max: 3650, whole: true },
  max_redeem_pct: { label: 'Most of an order payable with points (%)', max: 100 },
  referral_points: { label: 'Referral bonus (points)', max: 1e6, whole: true },
  silver_aed: { label: 'Silver tier: yearly spend (AED)' },
  gold_aed: { label: 'Gold tier: yearly spend (AED)' },
  silver_mult: { label: 'Silver points multiplier', min: 1, max: 100 },
  gold_mult: { label: 'Gold points multiplier', min: 1, max: 100 },
};

export const COMPANY = {
  name: { label: 'Company name', required: true },
  trn: { label: 'Tax registration number (TRN)' },
  address: { label: 'Address' },
  phone: { label: 'Phone' },
  email: { label: 'Email' },
  licence_no: { label: 'Licence number' },
  bank: { label: 'Bank details for payment' },
};
