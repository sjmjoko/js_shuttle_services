import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { bookingService } from '../../services/bookingService';
import Button from '../../components/common/Button';
import LoadingSpinner from '../../components/common/LoadingSpinner';
import type { Booking, BookingStatus } from '../../types';

const ALL_STATUSES: BookingStatus[] = [
  'PENDING',
  'CONFIRMED',
  'IN_PROGRESS',
  'COMPLETED',
  'CANCELLED',
];

const STATUS_COLORS: Record<BookingStatus, string> = {
  PENDING: 'bg-yellow-100 text-yellow-800',
  CONFIRMED: 'bg-blue-100 text-blue-800',
  IN_PROGRESS: 'bg-[#E8F4FC] text-[#0A6FB3]',
  COMPLETED: 'bg-gray-100 text-gray-800',
  CANCELLED: 'bg-red-100 text-red-800',
};

export default function AdminBookingsPage() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Filters
  const [filterStatus, setFilterStatus] = useState('');
  const [filterDate, setFilterDate] = useState('');

  // Status update tracking
  const [updatingId, setUpdatingId] = useState<string | null>(null);

  const fetchBookings = () => {
    setLoading(true);
    setError('');
    bookingService
      .list({
        status: filterStatus || undefined,
        date: filterDate || undefined,
      })
      .then((res) => setBookings(res.bookings))
      .catch(() => setError('Failed to load bookings'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchBookings();
  }, [filterStatus, filterDate]);

  const handleStatusChange = async (bookingId: string, newStatus: string) => {
    setUpdatingId(bookingId);
    try {
      const updated = await bookingService.updateStatus(bookingId, newStatus);
      setBookings((prev) =>
        prev.map((b) => (b.bookingId === updated.bookingId ? updated : b))
      );
    } catch {
      alert('Failed to update booking status. Please try again.');
    } finally {
      setUpdatingId(null);
    }
  };

  const formatCurrency = (amount: number) =>
    `R ${amount.toLocaleString('en-ZA', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">All Bookings</h1>
          <p className="mt-1 text-gray-500">
            Manage and track all customer bookings
          </p>
        </div>
        <Link to="/admin">
          <Button variant="secondary">Back to Dashboard</Button>
        </Link>
      </div>

      {/* Filters */}
      <div className="mt-6 flex flex-wrap gap-4 items-end">
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Filter by Status
          </label>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="mt-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          >
            <option value="">All Statuses</option>
            {ALL_STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700">
            Filter by Date
          </label>
          <input
            type="date"
            value={filterDate}
            onChange={(e) => setFilterDate(e.target.value)}
            className="mt-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:ring-[#0A6FB3] focus:border-[#0A6FB3]"
          />
        </div>
        {(filterStatus || filterDate) && (
          <button
            onClick={() => {
              setFilterStatus('');
              setFilterDate('');
            }}
            className="text-sm text-[#0A6FB3] hover:underline pb-2"
          >
            Clear Filters
          </button>
        )}
      </div>

      {/* Content */}
      {loading ? (
        <LoadingSpinner message="Loading bookings..." />
      ) : error ? (
        <div className="mt-8 text-red-600">{error}</div>
      ) : bookings.length === 0 ? (
        <div className="mt-12 text-center">
          <p className="text-gray-500 text-lg">No bookings found.</p>
        </div>
      ) : (
        <div className="mt-6 overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Booking ID
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Customer
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Tour Date
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Destinations
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Vehicle
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Price
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Update Status
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {bookings.map((booking) => (
                <tr key={booking.bookingId} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm font-mono text-gray-700">
                    {booking.bookingId.slice(0, 8)}...
                  </td>
                  <td className="px-4 py-3">
                    <p className="text-sm font-medium text-gray-900">
                      {booking.customerName}
                    </p>
                    <p className="text-xs text-gray-500">{booking.customerEmail}</p>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700">
                    <p>{booking.tourDate}</p>
                    <p className="text-xs text-gray-500">{booking.pickupTime}</p>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700 max-w-[200px]">
                    <p className="truncate">
                      {booking.destinations.map((d) => d.name).join(', ')}
                    </p>
                    <p className="text-xs text-gray-500">
                      {booking.destinations.length} stop
                      {booking.destinations.length !== 1 ? 's' : ''}
                    </p>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700 capitalize">
                    {booking.vehicleType}
                  </td>
                  <td className="px-4 py-3 text-sm font-semibold text-[#0A6FB3]">
                    {formatCurrency(booking.totalPrice)}
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${
                        STATUS_COLORS[booking.status]
                      }`}
                    >
                      {booking.status}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    {booking.status !== 'CANCELLED' &&
                    booking.status !== 'COMPLETED' ? (
                      <select
                        value={booking.status}
                        disabled={updatingId === booking.bookingId}
                        onChange={(e) =>
                          handleStatusChange(booking.bookingId, e.target.value)
                        }
                        className="rounded border border-gray-300 text-sm px-2 py-1 focus:ring-[#0A6FB3] focus:border-[#0A6FB3] disabled:opacity-50"
                      >
                        {ALL_STATUSES.filter((s) => s !== 'CANCELLED').map((s) => (
                          <option key={s} value={s}>
                            {s}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <span className="text-xs text-gray-400">N/A</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Summary */}
      {!loading && bookings.length > 0 && (
        <div className="mt-4 text-sm text-gray-500">
          Showing {bookings.length} booking{bookings.length !== 1 ? 's' : ''}
          {filterStatus && ` with status "${filterStatus}"`}
          {filterDate && ` on ${filterDate}`}
        </div>
      )}
    </div>
  );
}
