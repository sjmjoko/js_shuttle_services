import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const MENU_ITEMS = [
  {
    title: 'Manage Bookings',
    description: 'View, filter, and update the status of all customer bookings.',
    href: '/admin/bookings',
    iconText: '\u{1F4CB}',
  },
  {
    title: 'Pricing Configuration',
    description: 'View and update pricing parameters, rates, and surcharges.',
    href: '/admin/pricing',
    iconText: '\u{1F4B0}',
  },
];

export default function AdminDashboardPage() {
  const { user } = useAuth();

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="mt-1 text-gray-500">
          Welcome back, {user?.name || 'Admin'}. Manage your JC Shuttle Services platform.
        </p>
      </div>

      {/* Quick Stats Placeholder */}
      <div className="mt-8 grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Total Bookings', value: '--', color: 'bg-[#E8F4FC] text-[#0A6FB3]' },
          { label: 'Pending', value: '--', color: 'bg-yellow-50 text-yellow-800' },
          { label: 'Confirmed', value: '--', color: 'bg-blue-50 text-blue-800' },
          { label: 'Revenue', value: 'R --', color: 'bg-gray-50 text-gray-800' },
        ].map((stat) => (
          <div
            key={stat.label}
            className={`rounded-xl p-5 ${stat.color} border border-gray-200`}
          >
            <p className="text-sm font-medium opacity-80">{stat.label}</p>
            <p className="mt-1 text-2xl font-bold">{stat.value}</p>
          </div>
        ))}
      </div>

      {/* Navigation Cards */}
      <div className="mt-10 grid sm:grid-cols-2 gap-6">
        {MENU_ITEMS.map((item) => (
          <Link
            key={item.href}
            to={item.href}
            className="group bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md transition p-6"
          >
            <div className="flex items-start gap-4">
              <span className="text-3xl">{item.iconText}</span>
              <div>
                <h3 className="text-lg font-semibold text-[#0A6FB3] group-hover:text-[#085A92]">
                  {item.title}
                </h3>
                <p className="mt-1 text-sm text-gray-600">{item.description}</p>
              </div>
            </div>
          </Link>
        ))}
      </div>

      {/* Info */}
      <div className="mt-10 bg-[#E8F4FC] border border-[#0A6FB3]/20 rounded-xl p-5">
        <h3 className="font-semibold text-[#085A92]">Quick Info</h3>
        <ul className="mt-2 text-sm text-[#0A6FB3] space-y-1 list-disc list-inside">
          <li>Dashboard statistics will be populated once bookings data is available.</li>
          <li>Use the Bookings page to update booking statuses and track tours.</li>
          <li>Pricing changes take effect immediately for new price calculations.</li>
        </ul>
      </div>
    </div>
  );
}
