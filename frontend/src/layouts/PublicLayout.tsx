import React, { useState } from 'react';
import { Link, NavLink, Outlet } from 'react-router-dom';
import { Menu, X, ArrowRight } from 'lucide-react';
import { BrandLogo } from '../components/BrandLogo';
import { useAuth } from '../context/AuthContext';
import { getRoleHomePath } from '../utils/formatters';

const NAV_LINKS = [
  { to: '/', label: 'Home' },
  { to: '/about', label: 'About' },
  { to: '/how-it-works', label: 'How It Works' },
  { to: '/impact', label: 'Impact' },
  { to: '/contact', label: 'Contact' },
];

export const PublicLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
          <Link to="/" aria-label="Blanket Run Home">
            <BrandLogo showTagline />
          </Link>

          <nav className="hidden items-center gap-7 md:flex">
            {NAV_LINKS.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === '/'}
                className={({ isActive }) =>
                  `text-sm font-semibold transition-colors ${
                    isActive ? 'text-warm-600' : 'text-navy-800 hover:text-warm-600'
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="hidden items-center gap-3 md:flex">
            {user ? (
              <>
                <Link to={getRoleHomePath(user.role)} className="btn-secondary">
                  Dashboard
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <button type="button" onClick={logout} className="btn-outline">
                  Sign Out
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="btn-outline">
                  Sign In
                </Link>
                <Link to="/register" className="btn-primary">
                  Get Started
                </Link>
              </>
            )}
          </div>

          <button
            type="button"
            onClick={() => setMobileOpen((v) => !v)}
            className="rounded-xl border border-slate-200 p-2 text-navy-900 md:hidden"
            aria-label="Toggle navigation menu"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {mobileOpen && (
          <div className="border-t border-slate-200 bg-white px-4 py-4 md:hidden">
            <div className="flex flex-col gap-3">
              {NAV_LINKS.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  end={item.to === '/'}
                  onClick={() => setMobileOpen(false)}
                  className={({ isActive }) =>
                    `rounded-lg px-3 py-2 text-sm font-semibold ${
                      isActive ? 'bg-ice-100 text-warm-600' : 'text-navy-900'
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
              <div className="mt-2 flex flex-col gap-2 border-t border-slate-100 pt-3">
                {user ? (
                  <>
                    <Link
                      to={getRoleHomePath(user.role)}
                      onClick={() => setMobileOpen(false)}
                      className="btn-secondary w-full"
                    >
                      Go to Dashboard
                    </Link>
                    <button
                      type="button"
                      onClick={() => {
                        logout();
                        setMobileOpen(false);
                      }}
                      className="btn-outline w-full"
                    >
                      Sign Out
                    </button>
                  </>
                ) : (
                  <>
                    <Link to="/login" onClick={() => setMobileOpen(false)} className="btn-outline w-full">
                      Sign In
                    </Link>
                    <Link to="/register" onClick={() => setMobileOpen(false)} className="btn-primary w-full">
                      Create Account
                    </Link>
                  </>
                )}
              </div>
            </div>
          </div>
        )}
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-navy-800 bg-navy-900 text-slate-300">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-12 sm:px-6 md:grid-cols-4 lg:px-8">
          <div className="md:col-span-2">
            <BrandLogo light showTagline />
            <p className="mt-4 max-w-md text-sm leading-relaxed text-ice-200/80">
              A transparent, AWS-powered winter donation and relief logistics platform connecting community donors,
              verified shelters, and local volunteers. Built for WeMakeDevs AWS Winter Hacks 2026.
            </p>
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-white">Platform</h4>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link to="/about" className="hover:text-warm-500">About Blanket Run</Link></li>
              <li><Link to="/how-it-works" className="hover:text-warm-500">How It Works</Link></li>
              <li><Link to="/impact" className="hover:text-warm-500">Impact &amp; Statistics</Link></li>
              <li><Link to="/contact" className="hover:text-warm-500">Contact Support</Link></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-white">Join the Mission</h4>
            <ul className="mt-3 space-y-2 text-sm">
              <li><Link to="/register?role=donor" className="hover:text-warm-500">Donate Winter Supplies</Link></li>
              <li><Link to="/register?role=shelter" className="hover:text-warm-500">Register a Shelter / NGO</Link></li>
              <li><Link to="/register?role=volunteer" className="hover:text-warm-500">Volunteer for Pickups</Link></li>
              <li><Link to="/login" className="hover:text-warm-500">Portal Login</Link></li>
            </ul>
          </div>
        </div>
        <div className="border-t border-navy-800/80 px-4 py-4 text-center text-xs text-slate-400">
          © 2026 Blanket Run · Donate Warmth. Deliver Hope. · Built for WeMakeDevs AWS Winter Hacks 2026.
        </div>
      </footer>
    </div>
  );
};
