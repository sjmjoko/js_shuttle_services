import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="bg-[#18191B] text-gray-400 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid md:grid-cols-3 gap-8">
          {/* Brand */}
          <div>
            <div className="flex items-center gap-2">
              <img src="/favicon.jpg" alt="JC Shuttle" className="w-8 h-8 rounded-full" />
              <span className="text-white font-bold text-lg">
                JC <span className="text-[#0A6FB3]">Shuttle Services</span>
              </span>
            </div>
            <p className="mt-1 text-xs text-gray-500 tracking-widest uppercase">Travel is Finding</p>
            <p className="mt-3 text-sm leading-relaxed">
              Private tours of Cape Town and the Western Cape.
              Discover the Mother City your way.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-white font-semibold mb-3 text-sm uppercase tracking-wider">Explore</h3>
            <div className="space-y-2 text-sm">
              <Link to="/attractions" className="block hover:text-white transition">Attractions</Link>
              <Link to="/book" className="block hover:text-white transition">Book a Tour</Link>
              <Link to="/my-bookings" className="block hover:text-white transition">My Bookings</Link>
            </div>
          </div>

          {/* Contact */}
          <div>
            <h3 className="text-white font-semibold mb-3 text-sm uppercase tracking-wider">Contact</h3>
            <div className="space-y-2 text-sm">
              <p>sjmjoko@gmail.com</p>
              <p>Cape Town, South Africa</p>
            </div>
          </div>
        </div>

        <div className="mt-10 pt-6 border-t border-gray-800 text-center text-xs text-gray-500">
          <p>&copy; {new Date().getFullYear()} JC Shuttle Services. All rights reserved.</p>
          <p className="mt-1">Enkosi kakhulu — Thank you for exploring with us</p>
        </div>
      </div>
    </footer>
  );
}
