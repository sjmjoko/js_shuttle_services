import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

export default function Header() {
  const { signOut, isAdmin } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="bg-white border-b border-gray-200 sticky top-0 z-50 backdrop-blur-sm bg-white/95">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center gap-2">
            <img src="/favicon.jpg" alt="JC Shuttle" className="w-8 h-8 rounded-full" />
            <div className="flex flex-col leading-tight">
              <span className="text-lg font-bold text-gray-900 tracking-tight">
                JC <span className="text-[#0A6FB3]">Shuttle Services</span>
              </span>
              <span className="text-[10px] text-gray-400 tracking-widest uppercase">
                Travel is Finding
              </span>
            </div>
          </Link>

          {/* Desktop nav */}
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium">
            <Link to="/attractions" className="text-gray-600 hover:text-[#0A6FB3] transition">
              Attractions
            </Link>
            <Link to="/book" className="text-gray-600 hover:text-[#0A6FB3] transition">
              Book a Tour
            </Link>
            {isAdmin && (
              <>
                <Link to="/admin" className="text-gray-600 hover:text-[#0A6FB3] transition">
                  Admin
                </Link>
                <button
                  onClick={signOut}
                  className="bg-gray-100 hover:bg-gray-200 text-gray-700 px-4 py-2 rounded-lg text-sm font-medium transition"
                >
                  Sign Out
                </button>
              </>
            )}
          </nav>

          {/* Mobile toggle */}
          <button
            onClick={() => setMobileOpen(!mobileOpen)}
            className="md:hidden p-2 text-gray-600"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              {mobileOpen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              )}
            </svg>
          </button>
        </div>

        {/* Mobile nav */}
        {mobileOpen && (
          <div className="md:hidden border-t border-gray-100 py-4 space-y-3">
            <Link to="/attractions" onClick={() => setMobileOpen(false)} className="block text-gray-700 hover:text-[#0A6FB3] font-medium">
              Attractions
            </Link>
            <Link to="/book" onClick={() => setMobileOpen(false)} className="block text-gray-700 hover:text-[#0A6FB3] font-medium">
              Book a Tour
            </Link>
            {isAdmin && (
              <>
                <Link to="/admin" onClick={() => setMobileOpen(false)} className="block text-gray-700 hover:text-[#0A6FB3] font-medium">
                  Admin
                </Link>
                <button onClick={() => { signOut(); setMobileOpen(false); }} className="text-gray-600 font-medium">
                  Sign Out
                </button>
              </>
            )}
          </div>
        )}
      </div>
    </header>
  );
}
