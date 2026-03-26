import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { pricingService } from '../../services/pricingService';
import Button from '../../components/common/Button';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import type { PricingConfig } from '../../types';

const FIELD_LABELS: Record<string, { label: string; description: string; unit: string }> = {
  flagfall: {
    label: 'Flagfall (Base Charge)',
    description: 'Starting fare applied to every booking',
    unit: 'R',
  },
  perKmRate: {
    label: 'Per Kilometre Rate',
    description: 'Charge per kilometre of distance',
    unit: 'R / km',
  },
  dwellPerHourRate: {
    label: 'Dwell Time Rate',
    description: 'Charge per hour spent at destinations',
    unit: 'R / hour',
  },
  peakSurcharge: {
    label: 'Peak Season Surcharge',
    description: 'Additional flat fee during peak season',
    unit: 'R',
  },
  afterHoursSurcharge: {
    label: 'After-Hours Surcharge',
    description: 'Additional fee for early morning or late evening pickups',
    unit: 'R',
  },
  airportFee: {
    label: 'Airport Fee',
    description: 'Fee applied when itinerary includes an airport',
    unit: 'R',
  },
  childSeatFee: {
    label: 'Child Seat Fee',
    description: 'Fee per child seat required',
    unit: 'R / seat',
  },
  guideFeePerHour: {
    label: 'Guide Fee Per Hour',
    description: 'Hourly rate for a tour guide',
    unit: 'R / hour',
  },
  multiStopDiscount: {
    label: 'Multi-Stop Discount',
    description: 'Discount per additional stop beyond the first',
    unit: 'R / stop',
  },
  roundTripDiscountPct: {
    label: 'Round Trip Discount',
    description: 'Percentage discount for round trip bookings',
    unit: '%',
  },
  minimumPrice: {
    label: 'Minimum Price',
    description: 'Minimum total price for any booking',
    unit: 'R',
  },
};

const VEHICLE_LABELS: Record<string, string> = {
  sedan: 'Sedan',
  minivan: 'Minivan',
  minibus: 'Minibus',
};

export default function AdminPricingPage() {
  const [config, setConfig] = useState<PricingConfig | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  useEffect(() => {
    pricingService
      .getConfig()
      .then((c) => setConfig(c))
      .catch(() => setError('Failed to load pricing configuration'))
      .finally(() => setLoading(false));
  }, []);

  const updateField = (field: string, value: number) => {
    if (!config) return;
    setConfig({ ...config, [field]: value });
    setSuccess('');
  };

  const updateMultiplier = (vehicle: string, value: number) => {
    if (!config) return;
    setConfig({
      ...config,
      vehicleMultipliers: { ...config.vehicleMultipliers, [vehicle]: value },
    });
    setSuccess('');
  };

  const handleSave = async () => {
    if (!config) return;
    setSaving(true);
    setError('');
    setSuccess('');
    try {
      const updated = await pricingService.updateConfig(config);
      setConfig(updated);
      setSuccess('Pricing configuration saved successfully.');
    } catch {
      setError('Failed to save pricing configuration. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <LoadingSpinner message="Loading pricing configuration..." />;

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Pricing Configuration</h1>
          <p className="mt-1 text-gray-500">
            Update pricing parameters for tour calculations
          </p>
        </div>
        <Link to="/admin">
          <Button variant="secondary">Back to Dashboard</Button>
        </Link>
      </div>

      {/* Messages */}
      {error && (
        <div className="mt-6 bg-red-50 text-red-700 p-4 rounded-lg text-sm">
          {error}
        </div>
      )}
      {success && (
        <div className="mt-6 bg-[#E8F4FC] text-[#0A6FB3] p-4 rounded-lg text-sm">
          {success}
        </div>
      )}

      {!config ? (
        <div className="mt-8 text-red-600">
          No pricing configuration available.
        </div>
      ) : (
        <div className="mt-8 space-y-8">
          {/* Base Rates */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-[#0A6FB3]">Base Rates</h2>
            <div className="mt-4 grid sm:grid-cols-2 gap-6">
              {['flagfall', 'perKmRate', 'dwellPerHourRate', 'minimumPrice'].map(
                (field) => {
                  const meta = FIELD_LABELS[field];
                  return (
                    <div key={field}>
                      <label className="block text-sm font-medium text-gray-700">
                        {meta.label}
                      </label>
                      <p className="text-xs text-gray-400">{meta.description}</p>
                      <div className="mt-1 relative">
                        <input
                          type="number"
                          step="any"
                          min={0}
                          value={(config as unknown as Record<string, number>)[field]}
                          onChange={(e) =>
                            updateField(field, parseFloat(e.target.value) || 0)
                          }
                          className="w-full rounded-lg border border-gray-300 px-3 py-2 pr-16 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
                        />
                        <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400">
                          {meta.unit}
                        </span>
                      </div>
                    </div>
                  );
                }
              )}
            </div>
          </div>

          {/* Vehicle Multipliers */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-[#0A6FB3]">
              Vehicle Multipliers
            </h2>
            <p className="text-sm text-gray-500 mt-1">
              Multiplier applied to the base fare per vehicle type. 1.0 = no surcharge.
            </p>
            <div className="mt-4 grid sm:grid-cols-3 gap-6">
              {Object.entries(config.vehicleMultipliers).map(([vehicle, value]) => (
                <div key={vehicle}>
                  <label className="block text-sm font-medium text-gray-700">
                    {VEHICLE_LABELS[vehicle] || vehicle}
                  </label>
                  <div className="mt-1 relative">
                    <input
                      type="number"
                      step="0.01"
                      min={0}
                      value={value}
                      onChange={(e) =>
                        updateMultiplier(
                          vehicle,
                          parseFloat(e.target.value) || 0
                        )
                      }
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 pr-12 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
                    />
                    <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400">
                      x
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Surcharges & Fees */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-[#0A6FB3]">
              Surcharges & Fees
            </h2>
            <div className="mt-4 grid sm:grid-cols-2 gap-6">
              {[
                'peakSurcharge',
                'afterHoursSurcharge',
                'airportFee',
                'childSeatFee',
                'guideFeePerHour',
              ].map((field) => {
                const meta = FIELD_LABELS[field];
                return (
                  <div key={field}>
                    <label className="block text-sm font-medium text-gray-700">
                      {meta.label}
                    </label>
                    <p className="text-xs text-gray-400">{meta.description}</p>
                    <div className="mt-1 relative">
                      <input
                        type="number"
                        step="any"
                        min={0}
                        value={(config as unknown as Record<string, number>)[field]}
                        onChange={(e) =>
                          updateField(field, parseFloat(e.target.value) || 0)
                        }
                        className="w-full rounded-lg border border-gray-300 px-3 py-2 pr-16 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
                      />
                      <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400">
                        {meta.unit}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Discounts */}
          <div className="bg-white rounded-xl border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-[#0A6FB3]">Discounts</h2>
            <div className="mt-4 grid sm:grid-cols-2 gap-6">
              {['multiStopDiscount', 'roundTripDiscountPct'].map((field) => {
                const meta = FIELD_LABELS[field];
                return (
                  <div key={field}>
                    <label className="block text-sm font-medium text-gray-700">
                      {meta.label}
                    </label>
                    <p className="text-xs text-gray-400">{meta.description}</p>
                    <div className="mt-1 relative">
                      <input
                        type="number"
                        step="any"
                        min={0}
                        value={(config as unknown as Record<string, number>)[field]}
                        onChange={(e) =>
                          updateField(field, parseFloat(e.target.value) || 0)
                        }
                        className="w-full rounded-lg border border-gray-300 px-3 py-2 pr-16 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
                      />
                      <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-gray-400">
                        {meta.unit}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Save Button */}
          <div className="flex justify-end gap-4 border-t pt-6">
            <Button variant="secondary" onClick={() => window.location.reload()}>
              Reset
            </Button>
            <Button onClick={handleSave} disabled={saving}>
              {saving ? 'Saving...' : 'Save Configuration'}
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
