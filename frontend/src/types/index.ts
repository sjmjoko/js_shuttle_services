export interface Attraction {
  attractionId: string;
  name: string;
  description: string;
  region: string;
  category: string;
  latitude: number;
  longitude: number;
  address: string;
  imageUrl?: string;
  recommendedDwellMinutes: number;
  isAirport: boolean;
  openingHours?: string;
  rating?: number;
  tags: string[];
}

export interface Destination {
  attractionId: string;
  name: string;
  latitude: number;
  longitude: number;
  dwellMinutes: number;
}

export interface Booking {
  bookingId: string;
  customerName: string;
  customerEmail: string;
  customerPhone: string;
  pickupAddress: string;
  pickupLatitude?: number | null;
  pickupLongitude?: number | null;
  destinations: Destination[];
  vehicleType?: string | null;
  passengerCount?: number | null;
  childCount: number;
  tourDate: string;
  pickupTime: string;
  roundTrip: boolean;
  guideRequired: boolean;
  specialRequests?: string;
  status: BookingStatus;
  totalPrice: number;
  distanceKm: number;
  estimatedHours: number;
  priceBreakdown?: PriceBreakdown | null;
  createdAt?: string;
  updatedAt?: string;
  cancelledAt?: string;
  cancellationReason?: string;
}

export type BookingStatus = 'PENDING' | 'CONFIRMED' | 'IN_PROGRESS' | 'COMPLETED' | 'CANCELLED';

export interface PriceBreakdown {
  distanceKm: number;
  estimatedHours: number;
  baseFare: number;
  vehicleSurcharge: number;
  peakSurcharge: number;
  afterHoursSurcharge: number;
  airportFee: number;
  childSeatFees: number;
  guideFee: number;
  multiStopDiscount: number;
  roundTripDiscount: number;
  totalPrice: number;
}

export interface PricingConfig {
  flagfall: number;
  perKmRate: number;
  dwellPerHourRate: number;
  vehicleMultipliers: {
    sedan: number;
    minivan: number;
    minibus: number;
  };
  peakSurcharge: number;
  afterHoursSurcharge: number;
  airportFee: number;
  childSeatFee: number;
  guideFeePerHour: number;
  multiStopDiscount: number;
  roundTripDiscountPct: number;
  minimumPrice: number;
}

export interface CreateBookingRequest {
  customerName: string;
  customerEmail: string;
  customerPhone: string;
  pickupAddress: string;
  pickupLatitude?: number;
  pickupLongitude?: number;
  destinations: Destination[];
  vehicleType?: string;
  passengerCount?: number;
  childCount?: number;
  tourDate: string;
  pickupTime: string;
  roundTrip?: boolean;
  guideRequired?: boolean;
  specialRequests?: string;
}

export interface PriceCalculationRequest {
  pickupLatitude: number;
  pickupLongitude: number;
  destinations: {
    latitude: number;
    longitude: number;
    dwellMinutes: number;
    isAirport: boolean;
  }[];
  vehicleType: string;
  passengerCount: number;
  childCount: number;
  tourDate: string;
  pickupTime: string;
  roundTrip: boolean;
  guideRequired: boolean;
}

export interface AvailabilityCheckRequest {
  tourDate: string;
  pickupTime: string;
  estimatedHours: number;
  vehicleType: string;
}

export interface AvailabilityCheckResponse {
  available: boolean;
  tourDate: string;
  pickupTime: string;
  vehicleType: string;
  message?: string;
}

export interface AuthUser {
  email: string;
  name: string;
  groups: string[];
  token: string;
}
