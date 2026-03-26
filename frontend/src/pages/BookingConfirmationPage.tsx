import { useEffect, useState } from 'react';
import { useParams, useLocation, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { bookingService } from '../services/bookingService';
import LoadingSpinner from '../components/common/LoadingSpinner';
import Button from '../components/common/Button';
import type { Booking } from '../types';

export default function BookingConfirmationPage() {
  const { bookingId } = useParams<{ bookingId: string }>();
  const location = useLocation();
  const { user } = useAuth();
  const passedBooking = (location.state as { booking?: Booking } | null)?.booking ?? null;
  const [booking, setBooking] = useState<Booking | null>(passedBooking);
  const [loading, setLoading] = useState(!passedBooking);
  const [error, setError] = useState('');

  useEffect(() => {
    if (passedBooking || !bookingId) return;
    if (!user) {
      setLoading(false);
      setError('Please sign in to view booking details.');
      return;
    }
    bookingService
      .getById(bookingId)
      .then((b) => setBooking(b))
      .catch(() => setError('Failed to load booking details'))
      .finally(() => setLoading(false));
  }, [bookingId, passedBooking, user]);

  if (loading) return <LoadingSpinner message="Loading booking details..." />;
  if (error)
    return (
      <div className="max-w-2xl mx-auto px-4 py-12 text-center">
        <p className="text-red-600">{error}</p>
        <Link to="/" className="mt-4 inline-block text-[#0A6FB3] hover:underline">
          Return Home
        </Link>
      </div>
    );
  if (!booking) return null;

  return (
    <div className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Success Header */}
      <div className="text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-[#E8F4FC] flex items-center justify-center">
          <span className="text-[#0A6FB3] text-3xl">&#10003;</span>
        </div>
        <h1 className="mt-4 text-3xl font-bold text-gray-900">Booking Received!</h1>
        <p className="mt-2 text-gray-500">
          Your tour request has been received. We'll contact you via WhatsApp to discuss pricing and confirm your booking.
        </p>
      </div>

      {/* Booking ID */}
      <div className="mt-8 bg-[#E8F4FC] border border-[#0A6FB3]/20 rounded-xl p-4 text-center">
        <p className="text-sm text-[#0A6FB3]">Booking Reference</p>
        <p className="mt-1 text-lg font-mono font-bold text-[#085A92]">
          {booking.bookingId}
        </p>
      </div>

      {/* Booking Details */}
      <div className="mt-8 bg-white rounded-xl border border-gray-200 divide-y">
        <div className="p-5">
          <h3 className="font-semibold text-gray-900">Tour Details</h3>
          <div className="mt-3 grid grid-cols-2 gap-y-2 text-sm">
            <span className="text-gray-500">Date</span>
            <span className="text-gray-900">{booking.tourDate}</span>
            <span className="text-gray-500">Pickup Time</span>
            <span className="text-gray-900">{booking.pickupTime}</span>
            <span className="text-gray-500">Vehicle</span>
            <span className="text-gray-900 capitalize">{booking.vehicleType}</span>
            <span className="text-gray-500">Passengers</span>
            <span className="text-gray-900">
              {booking.passengerCount}
              {booking.childCount > 0 &&
                ` (${booking.childCount} child${booking.childCount > 1 ? 'ren' : ''})`}
            </span>
            <span className="text-gray-500">Round Trip</span>
            <span className="text-gray-900">{booking.roundTrip ? 'Yes' : 'No'}</span>
            <span className="text-gray-500">Tour Guide</span>
            <span className="text-gray-900">{booking.guideRequired ? 'Yes' : 'No'}</span>
            <span className="text-gray-500">Status</span>
            <span className="inline-flex items-center">
              <span className="bg-yellow-100 text-yellow-800 text-xs font-medium px-2.5 py-0.5 rounded-full">
                {booking.status}
              </span>
            </span>
          </div>
        </div>

        <div className="p-5">
          <h3 className="font-semibold text-gray-900">Destinations</h3>
          <ul className="mt-2 space-y-1">
            {booking.destinations.map((d) => (
              <li key={d.attractionId} className="text-sm text-gray-700">
                {d.name}{' '}
                <span className="text-gray-400">(~{d.dwellMinutes} min)</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="p-5">
          <h3 className="font-semibold text-gray-900">Pickup</h3>
          <p className="mt-1 text-sm text-gray-700">{booking.pickupAddress}</p>
        </div>

        <div className="p-5 bg-[#E8F4FC]">
          <h3 className="font-semibold text-[#085A92]">Pricing</h3>
          <p className="mt-1 text-sm text-[#085A92]">
            Our team will contact you via WhatsApp to discuss pricing and confirm your booking.
          </p>
        </div>

        <div className="p-5">
          <h3 className="font-semibold text-gray-900">Contact</h3>
          <div className="mt-2 text-sm space-y-1">
            <p className="text-gray-700">{booking.customerName}</p>
            <p className="text-gray-500">{booking.customerEmail}</p>
            <p className="text-gray-500">{booking.customerPhone}</p>
          </div>
        </div>
      </div>

      {/* Actions */}
      <div className="mt-8 flex flex-col sm:flex-row gap-4 justify-center">
        <Link to="/">
          <Button>Return Home</Button>
        </Link>
        <Link to="/book">
          <Button variant="secondary">Book Another Tour</Button>
        </Link>
      </div>
    </div>
  );
}
