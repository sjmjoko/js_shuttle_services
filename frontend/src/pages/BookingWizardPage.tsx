import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { attractionService } from '../services/attractionService';
import { bookingService } from '../services/bookingService';
import Button from '../components/common/Button';
import LoadingSpinner from '../components/common/LoadingSpinner';
import type {
  Attraction,
  Destination,
  CreateBookingRequest,
} from '../types';

const STEPS = [
  'Destinations',
  'Vehicle',
  'Tour Details',
  'Pickup Location',
  'Your Details',
  'Review & Confirm',
];

const VEHICLE_OPTIONS = [
  {
    type: 'hyundai-h1',
    label: 'Hyundai H1',
    description: 'Spacious interior with front & rear air-conditioning. Comfortable for long rides.',
    capacity: '7+',
    features: ['Spacious interior', 'Large luggage capacity', 'Front & rear air-conditioning'],
    image: '/images/fleet/hyundai-h1.webp',
  },
  {
    type: 'mercedes-c-class',
    label: 'Mercedes-Benz C-Class',
    description: 'Premium sedan experience, ideal for private tours.',
    capacity: '3',
    features: ['High comfort level', 'Ideal for private tours', 'Premium sedan experience'],
    image: '/images/fleet/mercedes-c-class.jpeg',
  },
  {
    type: 'honda-brv',
    label: 'Honda BR-V',
    description: 'Comfortable seating with good luggage space for small groups.',
    capacity: '5+',
    features: ['Comfortable seating', 'Good luggage space', 'Small group travel'],
    image: '/images/fleet/honda-brv.png',
  },
  {
    type: 'toyota-rumion',
    label: 'Toyota Rumion',
    description: 'Comfortable ride with ample luggage space. Great for families.',
    capacity: '5+',
    features: ['Comfortable ride', 'Ample luggage space', 'Families or small groups'],
    image: '/images/fleet/toyota-rumion.avif',
  },
  {
    type: 'fiat-500',
    label: 'Fiat 500',
    description: 'Compact and perfect for solo travel. Fits a small suitcase.',
    capacity: '1',
    features: ['Compact', 'Perfect for solo travel', 'Fits a small suitcase'],
    image: '/images/fleet/fiat-500.avif',
  },
  {
    type: 'kia-picanto',
    label: 'Kia Picanto',
    description: 'Comfortable compact option, ideal for short trips.',
    capacity: '2',
    features: ['Comfortable compact option', 'Ideal for short trips', 'Best for small luggage'],
    image: '/images/fleet/kia-picanto.png',
  },
  {
    type: 'hyundai-staria',
    label: 'Hyundai Staria',
    description: 'Very spacious with excellent luggage capacity. Designed for group travel.',
    capacity: '8',
    features: ['Very spacious', 'Excellent luggage capacity', 'Designed for comfort and group travel'],
    image: '/images/fleet/hyundai-staria.webp',
  },
];

interface WizardData {
  selectedAttractions: Attraction[];
  vehicleType: string;
  tourDate: string;
  pickupTime: string;
  passengerCount: number;
  childCount: number;
  roundTrip: boolean;
  guideRequired: boolean;
  specialRequests: string;
  pickupStreet: string;
  pickupSuburb: string;
  pickupCity: string;
  pickupProvince: string;
  pickupPostalCode: string;
  pickupDescription: string;
  customerName: string;
  customerEmail: string;
  customerPhone: string;
}

const initialWizardData: WizardData = {
  selectedAttractions: [],
  vehicleType: '',
  tourDate: '',
  pickupTime: '08:00',
  passengerCount: 1,
  childCount: 0,
  roundTrip: false,
  guideRequired: false,
  specialRequests: '',
  pickupStreet: '',
  pickupSuburb: '',
  pickupCity: 'Cape Town',
  pickupProvince: 'Western Cape',
  pickupPostalCode: '',
  pickupDescription: '',
  customerName: '',
  customerEmail: '',
  customerPhone: '',
};

export default function BookingWizardPage() {
  const navigate = useNavigate();
  const [currentStep, setCurrentStep] = useState(0);
  const [data, setData] = useState<WizardData>(initialWizardData);

  // Step 0 state
  const [attractions, setAttractions] = useState<Attraction[]>([]);
  const [attractionsLoading, setAttractionsLoading] = useState(true);
  const [attractionsError, setAttractionsError] = useState('');

  // Submit state
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState('');

  useEffect(() => {
    attractionService
      .list({ limit: 100 })
      .then((res) => setAttractions(res.attractions))
      .catch(() => setAttractionsError('Failed to load attractions'))
      .finally(() => setAttractionsLoading(false));
  }, []);

  const updateData = (partial: Partial<WizardData>) => {
    setData((prev) => ({ ...prev, ...partial }));
  };

  const toggleAttraction = (attraction: Attraction) => {
    setData((prev) => {
      const exists = prev.selectedAttractions.find(
        (a) => a.attractionId === attraction.attractionId
      );
      return {
        ...prev,
        selectedAttractions: exists
          ? prev.selectedAttractions.filter(
              (a) => a.attractionId !== attraction.attractionId
            )
          : [...prev.selectedAttractions, attraction],
      };
    });
  };

  const isAttractionSelected = (id: string) =>
    data.selectedAttractions.some((a) => a.attractionId === id);

  const canProceed = (): boolean => {
    switch (currentStep) {
      case 0:
        return data.selectedAttractions.length > 0;
      case 1:
        return data.vehicleType !== '';
      case 2:
        return data.tourDate !== '' && data.pickupTime !== '' && data.passengerCount > 0;
      case 3:
        return data.pickupStreet.trim() !== '' && data.pickupSuburb.trim() !== '' && data.pickupCity.trim() !== '';
      case 4:
        return (
          data.customerName.trim() !== '' &&
          data.customerEmail.trim() !== '' &&
          data.customerPhone.trim() !== ''
        );
      case 5:
        return true;
      default:
        return false;
    }
  };

  const handleNext = () => {
    if (currentStep < STEPS.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleBack = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const getMaxPassengers = (): number => {
    const vehicle = VEHICLE_OPTIONS.find((v) => v.type === data.vehicleType);
    if (!vehicle) return 14;
    return parseInt(vehicle.capacity) || 14;
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setSubmitError('');
    try {
      const destinations: Destination[] = data.selectedAttractions.map((a) => ({
        attractionId: a.attractionId,
        name: a.name,
        latitude: a.latitude,
        longitude: a.longitude,
        dwellMinutes: a.recommendedDwellMinutes,
      }));

      const pickupParts = [data.pickupStreet, data.pickupSuburb, data.pickupCity, data.pickupProvince, data.pickupPostalCode].filter(Boolean);
      const pickupAddress = pickupParts.join(', ') + (data.pickupDescription ? ` (${data.pickupDescription})` : '');

      const request: CreateBookingRequest = {
        customerName: data.customerName,
        customerEmail: data.customerEmail,
        customerPhone: data.customerPhone,
        pickupAddress,
        destinations,
        vehicleType: data.vehicleType,
        passengerCount: data.passengerCount,
        childCount: data.childCount,
        tourDate: data.tourDate,
        pickupTime: data.pickupTime,
        roundTrip: data.roundTrip,
        guideRequired: data.guideRequired,
        specialRequests: data.specialRequests || undefined,
      };

      const booking = await bookingService.create(request);
      navigate(`/booking/${booking.bookingId}/confirmation`, { state: { booking } });
    } catch {
      setSubmitError('Failed to create booking. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  // ---- Step renderers ----

  const renderStep0 = () => {
    if (attractionsLoading) return <LoadingSpinner message="Loading attractions..." />;
    if (attractionsError)
      return <p className="text-red-600">{attractionsError}</p>;

    return (
      <div>
        <h2 className="text-xl font-semibold text-gray-900">
          Select Your Destinations
        </h2>
        <p className="mt-1 text-sm text-gray-500">
          Choose the places you want to visit on your tour.
          {data.selectedAttractions.length > 0 && (
            <span className="ml-2 font-medium text-[#0A6FB3]">
              {data.selectedAttractions.length} selected
            </span>
          )}
        </p>
        <div className="mt-6 grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {attractions.map((a) => {
            const selected = isAttractionSelected(a.attractionId);
            return (
              <button
                key={a.attractionId}
                type="button"
                onClick={() => toggleAttraction(a)}
                className={`text-left rounded-xl border-2 overflow-hidden transition ${
                  selected
                    ? 'border-[#0A6FB3] bg-[#E8F4FC] ring-1 ring-[#0A6FB3]'
                    : 'border-gray-200 bg-white hover:border-[#0A6FB3]/40'
                }`}
              >
                <div className="relative">
                  {a.imageUrl ? (
                    <img
                      src={a.imageUrl}
                      alt={a.name}
                      className="w-full h-32 object-cover"
                      loading="lazy"
                    />
                  ) : (
                    <div className="w-full h-32 bg-gradient-to-br from-blue-50 to-blue-100 flex items-center justify-center">
                      <span className="text-3xl text-blue-300">&#x1F3D4;</span>
                    </div>
                  )}
                  {selected && (
                    <span className="absolute top-2 right-2 w-7 h-7 rounded-full bg-[#0A6FB3] text-white flex items-center justify-center text-sm shadow-lg">
                      &#10003;
                    </span>
                  )}
                </div>
                <div className="p-3">
                  <h3 className="font-semibold text-gray-900 text-sm">{a.name}</h3>
                  <p className="mt-1 text-xs text-gray-600 line-clamp-2">
                    {a.description}
                  </p>
                  <div className="mt-2 flex flex-wrap gap-1">
                    <span className="bg-[#E8F4FC] text-[#0A6FB3] text-xs px-2 py-0.5 rounded-full">
                      {a.region.replace(/_/g, ' ')}
                    </span>
                    <span className="bg-gray-100 text-gray-600 text-xs px-2 py-0.5 rounded-full">
                      ~{a.recommendedDwellMinutes} min
                    </span>
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    );
  };

  const renderStep1 = () => (
    <div>
      <h2 className="text-xl font-semibold text-gray-900">Choose Your Vehicle</h2>
      <p className="mt-1 text-sm text-gray-500">
        Select the vehicle that best suits your group.
      </p>
      <div className="mt-6 grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {VEHICLE_OPTIONS.map((v) => {
          const selected = data.vehicleType === v.type;
          return (
            <button
              key={v.type}
              type="button"
              onClick={() => {
                const maxP = parseInt(v.capacity) || 14;
                updateData({
                  vehicleType: v.type,
                  passengerCount: Math.min(data.passengerCount, maxP),
                  childCount: Math.min(data.childCount, Math.min(data.passengerCount, maxP)),
                });
              }}
              className={`text-left rounded-xl border-2 overflow-hidden transition ${
                selected
                  ? 'border-[#0A6FB3] bg-[#E8F4FC] ring-1 ring-[#0A6FB3]'
                  : 'border-gray-200 bg-white hover:border-[#0A6FB3]/40'
              }`}
            >
              <div className="relative w-full h-40 bg-gray-100 flex items-center justify-center overflow-hidden">
                <img
                  src={v.image}
                  alt={v.label}
                  className="w-full h-full object-contain"
                  loading="lazy"
                />
                {selected && (
                  <span className="absolute top-2 right-2 w-7 h-7 rounded-full bg-[#0A6FB3] text-white flex items-center justify-center text-sm shadow-lg">
                    &#10003;
                  </span>
                )}
              </div>
              <div className="p-4">
                <h3 className="text-lg font-semibold text-gray-900">{v.label}</h3>
                <p className="mt-1 text-sm text-gray-600">{v.description}</p>
                <div className="mt-3 flex items-center gap-2 flex-wrap">
                  <span className="inline-flex items-center gap-1 text-xs font-medium bg-[#E8F4FC] text-[#085A92] px-3 py-1 rounded-full">
                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.501 20.118a7.5 7.5 0 0 1 14.998 0" />
                    </svg>
                    {v.capacity} {Number(v.capacity) === 1 ? 'passenger' : 'passengers'}
                  </span>
                </div>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );

  const renderStep2 = () => {
    const tomorrow = new Date();
    tomorrow.setDate(tomorrow.getDate() + 1);
    const minDate = tomorrow.toISOString().split('T')[0];

    return (
      <div>
        <h2 className="text-xl font-semibold text-gray-900">Tour Details</h2>
        <p className="mt-1 text-sm text-gray-500">
          Set your tour date, time, and preferences.
        </p>
        <div className="mt-6 grid sm:grid-cols-2 gap-6 max-w-2xl">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Tour Date
            </label>
            <input
              type="date"
              min={minDate}
              value={data.tourDate}
              onChange={(e) => updateData({ tourDate: e.target.value })}
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Pickup Time
            </label>
            <input
              type="time"
              value={data.pickupTime}
              onChange={(e) => updateData({ pickupTime: e.target.value })}
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Number of Passengers
            </label>
            <input
              type="number"
              min={1}
              max={getMaxPassengers()}
              value={data.passengerCount}
              onChange={(e) => {
                const val = Math.min(parseInt(e.target.value) || 1, getMaxPassengers());
                updateData({ passengerCount: val, childCount: Math.min(data.childCount, val) });
              }}
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
            <p className="mt-1 text-xs text-gray-400">
              Max {getMaxPassengers()} for {selectedVehicle?.label || 'selected vehicle'}
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Number of Children (needing car seats)
            </label>
            <input
              type="number"
              min={0}
              max={data.passengerCount}
              value={data.childCount}
              onChange={(e) =>
                updateData({ childCount: parseInt(e.target.value) || 0 })
              }
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
          <div className="sm:col-span-2 space-y-4">
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={data.roundTrip}
                onChange={(e) => updateData({ roundTrip: e.target.checked })}
                className="h-5 w-5 rounded border-gray-300 text-[#0A6FB3] focus:ring-[#0A6FB3]"
              />
              <div>
                <span className="text-sm font-medium text-gray-900">
                  Round Trip
                </span>
                <p className="text-xs text-gray-500">
                  Return to your pickup location after the tour
                </p>
              </div>
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={data.guideRequired}
                onChange={(e) => updateData({ guideRequired: e.target.checked })}
                className="h-5 w-5 rounded border-gray-300 text-[#0A6FB3] focus:ring-[#0A6FB3]"
              />
              <div>
                <span className="text-sm font-medium text-gray-900">
                  Tour Guide
                </span>
                <p className="text-xs text-gray-500">
                  Add an experienced local guide to your tour
                </p>
              </div>
            </label>
          </div>
          <div className="sm:col-span-2">
            <label className="block text-sm font-medium text-gray-700">
              Special Requests (optional)
            </label>
            <textarea
              value={data.specialRequests}
              onChange={(e) => updateData({ specialRequests: e.target.value })}
              rows={3}
              placeholder="Any special requirements, accessibility needs, or preferences..."
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
        </div>
      </div>
    );
  };

  const renderStep3 = () => (
    <div>
      <h2 className="text-xl font-semibold text-gray-900">Pickup Location</h2>
      <p className="mt-1 text-sm text-gray-500">
        Enter the address where our driver will collect you.
      </p>
      <div className="mt-6 max-w-2xl space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Street Address <span className="text-red-400">*</span>
          </label>
          <input
            type="text"
            value={data.pickupStreet}
            onChange={(e) => updateData({ pickupStreet: e.target.value })}
            placeholder="e.g., 12 Long Street"
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Suburb <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              value={data.pickupSuburb}
              onChange={(e) => updateData({ pickupSuburb: e.target.value })}
              placeholder="e.g., Gardens"
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              City <span className="text-red-400">*</span>
            </label>
            <input
              type="text"
              value={data.pickupCity}
              onChange={(e) => updateData({ pickupCity: e.target.value })}
              placeholder="Cape Town"
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Province
            </label>
            <input
              type="text"
              value={data.pickupProvince}
              onChange={(e) => updateData({ pickupProvince: e.target.value })}
              placeholder="Western Cape"
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">
              Postal Code
            </label>
            <input
              type="text"
              value={data.pickupPostalCode}
              onChange={(e) => updateData({ pickupPostalCode: e.target.value })}
              placeholder="8001"
              className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
            />
          </div>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Location Description <span className="text-gray-400 font-normal">(optional)</span>
          </label>
          <textarea
            value={data.pickupDescription}
            onChange={(e) => updateData({ pickupDescription: e.target.value })}
            rows={2}
            placeholder="e.g., Hotel lobby entrance on the left side, near the parking garage"
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
          <p className="mt-1 text-xs text-gray-400">
            Help our driver find you — describe a landmark, entrance, or meeting point.
          </p>
        </div>
      </div>
    </div>
  );

  const renderStep4 = () => (
    <div>
      <h2 className="text-xl font-semibold text-gray-900">Your Details</h2>
      <p className="mt-1 text-sm text-gray-500">
        Provide your contact information for the booking.
      </p>
      <div className="mt-6 max-w-lg space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Full Name
          </label>
          <input
            type="text"
            value={data.customerName}
            onChange={(e) => updateData({ customerName: e.target.value })}
            placeholder="John Doe"
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Email Address
          </label>
          <input
            type="email"
            value={data.customerEmail}
            onChange={(e) => updateData({ customerEmail: e.target.value })}
            placeholder="john@example.com"
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Phone Number (WhatsApp)
          </label>
          <input
            type="tel"
            value={data.customerPhone}
            onChange={(e) => updateData({ customerPhone: e.target.value })}
            placeholder="+27 82 123 4567"
            className="mt-1 w-full rounded-lg border border-gray-300 px-3 py-2 focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
          <p className="mt-1 text-xs text-gray-400">
            We'll contact you via WhatsApp to discuss pricing and confirm your booking.
          </p>
        </div>
      </div>
    </div>
  );

  const selectedVehicle = VEHICLE_OPTIONS.find((v) => v.type === data.vehicleType);

  const renderStep5 = () => (
    <div>
      <h2 className="text-xl font-semibold text-gray-900">Review & Confirm</h2>
      <p className="mt-1 text-sm text-gray-500">
        Review your booking details before confirming.
      </p>

      {submitError && (
        <div className="mt-4 bg-red-50 text-red-700 p-3 rounded text-sm">
          {submitError}
        </div>
      )}

      <div className="mt-6 max-w-2xl space-y-6">
        {/* Destinations */}
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="font-semibold text-gray-900">Destinations</h3>
          <ul className="mt-2 space-y-1">
            {data.selectedAttractions.map((a) => (
              <li key={a.attractionId} className="text-sm text-gray-700">
                {a.name}{' '}
                <span className="text-gray-400">
                  (~{a.recommendedDwellMinutes} min)
                </span>
              </li>
            ))}
          </ul>
        </div>

        {/* Vehicle & Tour */}
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="font-semibold text-gray-900">Tour Details</h3>
          <div className="mt-2 grid sm:grid-cols-2 gap-x-8 gap-y-2 text-sm">
            <div>
              <span className="text-gray-500">Vehicle: </span>
              <span className="text-gray-900">{selectedVehicle?.label || data.vehicleType}</span>
            </div>
            <div>
              <span className="text-gray-500">Date: </span>
              <span className="text-gray-900">{data.tourDate}</span>
            </div>
            <div>
              <span className="text-gray-500">Pickup Time: </span>
              <span className="text-gray-900">{data.pickupTime}</span>
            </div>
            <div>
              <span className="text-gray-500">Passengers: </span>
              <span className="text-gray-900">
                {data.passengerCount}
                {data.childCount > 0 &&
                  ` (${data.childCount} child${data.childCount > 1 ? 'ren' : ''})`}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Round Trip: </span>
              <span className="text-gray-900">{data.roundTrip ? 'Yes' : 'No'}</span>
            </div>
            <div>
              <span className="text-gray-500">Tour Guide: </span>
              <span className="text-gray-900">
                {data.guideRequired ? 'Yes' : 'No'}
              </span>
            </div>
          </div>
        </div>

        {/* Pickup */}
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="font-semibold text-gray-900">Pickup Location</h3>
          <div className="mt-2 text-sm space-y-1">
            <p className="text-gray-900">{data.pickupStreet}</p>
            <p className="text-gray-700">
              {[data.pickupSuburb, data.pickupCity, data.pickupProvince, data.pickupPostalCode].filter(Boolean).join(', ')}
            </p>
            {data.pickupDescription && (
              <p className="text-gray-500 italic">{data.pickupDescription}</p>
            )}
          </div>
        </div>

        {/* Pricing note */}
        <div className="bg-[#E8F4FC] rounded-xl border border-[#0A6FB3]/20 p-5">
          <h3 className="font-semibold text-[#085A92]">Pricing</h3>
          <p className="mt-1 text-sm text-[#085A92]">
            Our team will contact you via WhatsApp to discuss pricing and confirm your booking.
          </p>
        </div>

        {/* Contact */}
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="font-semibold text-gray-900">Contact Details</h3>
          <div className="mt-2 text-sm space-y-1">
            <p>
              <span className="text-gray-500">Name: </span>
              {data.customerName}
            </p>
            <p>
              <span className="text-gray-500">Email: </span>
              {data.customerEmail}
            </p>
            <p>
              <span className="text-gray-500">Phone: </span>
              {data.customerPhone}
            </p>
          </div>
        </div>

        {data.specialRequests && (
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h3 className="font-semibold text-gray-900">Special Requests</h3>
            <p className="mt-1 text-sm text-gray-700">{data.specialRequests}</p>
          </div>
        )}
      </div>
    </div>
  );

  const stepRenderers = [
    renderStep0,
    renderStep1,
    renderStep2,
    renderStep3,
    renderStep4,
    renderStep5,
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Progress Bar */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-2">
          {STEPS.map((step, i) => (
            <div
              key={step}
              className={`flex items-center ${i < STEPS.length - 1 ? 'flex-1' : ''}`}
            >
              <div className="flex flex-col items-center">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                    i < currentStep
                      ? 'bg-[#0A6FB3] text-white'
                      : i === currentStep
                        ? 'bg-[#085A92] text-white'
                        : 'bg-gray-200 text-gray-500'
                  }`}
                >
                  {i < currentStep ? '\u2713' : i + 1}
                </div>
                <span
                  className={`mt-1 text-xs hidden sm:block ${
                    i <= currentStep
                      ? 'text-[#0A6FB3] font-medium'
                      : 'text-gray-400'
                  }`}
                >
                  {step}
                </span>
              </div>
              {i < STEPS.length - 1 && (
                <div
                  className={`flex-1 h-0.5 mx-2 ${
                    i < currentStep ? 'bg-[#0A6FB3]' : 'bg-gray-200'
                  }`}
                />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Step Content */}
      <div className="min-h-[400px]">{stepRenderers[currentStep]()}</div>

      {/* Navigation Buttons */}
      <div className="mt-8 flex justify-between border-t pt-6">
        <Button
          variant="secondary"
          onClick={handleBack}
          disabled={currentStep === 0}
        >
          Back
        </Button>
        <div className="flex gap-3">
          {currentStep === STEPS.length - 1 ? (
            <Button onClick={handleSubmit} disabled={submitting || !canProceed()}>
              {submitting ? 'Confirming...' : 'Confirm Booking'}
            </Button>
          ) : (
            <Button onClick={handleNext} disabled={!canProceed()}>
              Next
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}
