import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { attractionService } from '../services/attractionService';
import type { Attraction } from '../types';
import LoadingSpinner from '../components/common/LoadingSpinner';

const REGIONS = [
  'CITY_BOWL', 'ATLANTIC_SEABOARD', 'SOUTHERN_SUBURBS', 'CAPE_PENINSULA',
  'WINELANDS', 'WEST_COAST', 'FALSE_BAY', 'HELDERBERG',
];

const CATEGORIES = [
  'NATURE', 'BEACH', 'WINE', 'CULTURE', 'ADVENTURE', 'HISTORY', 'FOOD', 'WILDLIFE', 'SHOPPING', 'LANDMARK',
];

export default function AttractionsPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [attractions, setAttractions] = useState<Attraction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const region = searchParams.get('region') || '';
  const category = searchParams.get('category') || '';

  useEffect(() => {
    setLoading(true);
    setError('');
    attractionService
      .list({ region: region || undefined, category: category || undefined })
      .then((data) => setAttractions(data.attractions))
      .catch(() => setError('Failed to load attractions'))
      .finally(() => setLoading(false));
  }, [region, category]);

  const setFilter = (key: string, value: string) => {
    const params = new URLSearchParams(searchParams);
    if (value) {
      params.set(key, value);
    } else {
      params.delete(key);
    }
    // Clear the other filter when setting one
    if (key === 'region') params.delete('category');
    if (key === 'category') params.delete('region');
    setSearchParams(params);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-900">Cape Town Attractions</h1>
      <p className="mt-2 text-gray-600">Browse destinations for your custom tour</p>

      {/* Filters */}
      <div className="mt-6 flex flex-wrap gap-2">
        <button
          onClick={() => { setSearchParams({}); }}
          className={`px-3 py-1.5 rounded-full text-sm ${!region && !category ? 'bg-[#0A6FB3] text-white' : 'bg-gray-200 text-gray-700'}`}
        >
          All
        </button>
        {REGIONS.map((r) => (
          <button
            key={r}
            onClick={() => setFilter('region', region === r ? '' : r)}
            className={`px-3 py-1.5 rounded-full text-sm ${region === r ? 'bg-[#0A6FB3] text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'}`}
          >
            {r.replace(/_/g, ' ')}
          </button>
        ))}
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        {CATEGORIES.map((c) => (
          <button
            key={c}
            onClick={() => setFilter('category', category === c ? '' : c)}
            className={`px-3 py-1.5 rounded-full text-sm ${category === c ? 'bg-amber-600 text-white' : 'bg-gray-200 text-gray-700 hover:bg-gray-300'}`}
          >
            {c}
          </button>
        ))}
      </div>

      {/* Content */}
      {loading ? (
        <LoadingSpinner message="Loading attractions..." />
      ) : error ? (
        <div className="mt-8 text-red-600">{error}</div>
      ) : (
        <div className="mt-8 grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {attractions.map((a) => (
            <div key={a.attractionId} className="bg-white rounded-xl shadow hover:shadow-lg hover:-translate-y-1 transition-all duration-200 overflow-hidden">
              {a.imageUrl ? (
                <img
                  src={a.imageUrl}
                  alt={a.name}
                  className="w-full h-48 object-cover"
                  loading="lazy"
                />
              ) : (
                <div className="w-full h-48 bg-gradient-to-br from-blue-50 to-blue-100 flex items-center justify-center">
                  <span className="text-4xl text-blue-300">&#x1F3D4;</span>
                </div>
              )}
              <div className="p-5">
                <div className="flex justify-between items-start">
                  <h3 className="font-semibold text-lg text-gray-900">{a.name}</h3>
                  {a.rating && (
                    <span className="flex items-center gap-1 text-sm text-amber-600 font-medium">
                      <span>&#9733;</span> {a.rating.toFixed(1)}
                    </span>
                  )}
                </div>
                <p className="mt-2 text-sm text-gray-600 line-clamp-2">{a.description}</p>
                <div className="mt-3 flex flex-wrap gap-1">
                  <span className="bg-[#E8F4FC] text-[#0A6FB3] text-xs px-2 py-0.5 rounded-full">
                    {a.region.replace(/_/g, ' ')}
                  </span>
                  <span className="bg-amber-100 text-amber-700 text-xs px-2 py-0.5 rounded-full">
                    {a.category}
                  </span>
                  <span className="bg-gray-100 text-gray-600 text-xs px-2 py-0.5 rounded-full">
                    ~{a.recommendedDwellMinutes} min
                  </span>
                </div>
                <p className="mt-2 text-xs text-gray-400">{a.address}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {!loading && attractions.length === 0 && !error && (
        <p className="mt-8 text-center text-gray-500">No attractions found for this filter.</p>
      )}
    </div>
  );
}
