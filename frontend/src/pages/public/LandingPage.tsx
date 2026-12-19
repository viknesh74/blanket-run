import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Building2,
  CheckCircle2,
  HeartHandshake,
  Layers,
  Package,
  ShieldCheck,
  Sparkles,
  Truck,
  Users,
} from 'lucide-react';
import { api } from '../../services/api';
import { PlatformAnalytics } from '../../types';
import { useAuth } from '../../context/AuthContext';

const CATEGORIES = [
  {
    name: 'Blankets',
    description: 'Thermal, fleece, wool, and quilted blankets for overnight warming shelters.',
    icon: Layers,
  },
  {
    name: 'Jackets',
    description: 'Insulated winter coats, parkas, and windbreakers for adults and children.',
    icon: ShieldCheck,
  },
  {
    name: 'Sweaters',
    description: 'Warm knitwear, hoodies, and heavy fleece pullovers for cold weather.',
    icon: HeartHandshake,
  },
  {
    name: 'Winter clothing',
    description: 'Thermal base layers, snow pants, scarves, and lined gloves.',
    icon: Package,
  },
  {
    name: 'Other winter essentials',
    description: 'Wool socks, beanies, thermal flasks, and emergency cold-weather kits.',
    icon: Sparkles,
  },
];

const WORKFLOW_STEPS = [
  { step: '01', title: 'Shelter Requests', detail: 'Verified shelters post needed items, quantities, and urgency.' },
  { step: '02', title: 'Donor Registers', detail: 'Donors log winter supplies and choose a convenient pickup location.' },
  { step: '03', title: 'Smart Matching', detail: 'Atomic matching pairs category, urgency, and city proximity — even partially.' },
  { step: '04', title: 'Volunteer Delivery', detail: 'Local volunteers claim pickups, collect supplies, and upload proof.' },
  { step: '05', title: 'Verified Receipt', detail: 'Shelters confirm arrival and impact metrics update in real time.' },
];

const DEMO_TESTIMONIALS = [
  {
    quote:
      'Sample Demo Testimonial: Coordinating winter coat drives used to mean spreadsheets and missed calls. Blanket Run matched 40 coats in minutes and tracked every handoff.',
    author: 'Elena Martinez',
    role: 'Shelter Coordinator · Demo Profile',
  },
  {
    quote:
      'Sample Demo Testimonial: Knowing exactly which shelter needed my extra blankets and seeing confirmation when they arrived made donating deeply personal.',
    author: 'Maya Lin',
    role: 'Community Donor · Demo Profile',
  },
  {
    quote:
      'Sample Demo Testimonial: Picking up matched winter kits on my weekend commute is effortless—I only see exact contacts after accepting a route.',
    author: 'Jordan Patel',
    role: 'Volunteer Driver · Demo Profile',
  },
];

export const LandingPage: React.FC = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState<PlatformAnalytics | null>(null);

  useEffect(() => {
    api
      .publicStats()
      .then(setStats)
      .catch(() => setStats(null));
  }, []);

  const summary = stats?.summary;

  return (
    <div>
      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-ice-100/80 via-ice-50 to-white pb-16 pt-12 sm:pt-16 lg:pb-24">
        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-ice-300 bg-white px-3.5 py-1.5 text-xs font-bold text-navy-800 shadow-sm">
              <span className="h-2 w-2 rounded-full bg-warm-600" />
              WeMakeDevs AWS Winter Hacks 2026
            </div>

            <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-navy-900 sm:text-5xl lg:text-[3.35rem] lg:leading-[1.1]">
              Share Warmth. <span className="text-warm-600">Change Lives.</span>
            </h1>

            <p className="mt-5 max-w-xl text-base leading-relaxed text-slate-600 sm:text-lg">
              Connecting winter donations with people who need warmth. Every blanket delivered makes a difference.
            </p>

            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to={user?.role === 'donor' ? '/donor/donate' : '/register?role=donor'}
                className="btn-primary px-6 py-3 text-sm sm:text-base"
              >
                Donate Now
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to={user?.role === 'shelter' ? '/shelter/requests/new' : '/register?role=shelter'}
                className="btn-secondary px-5 py-3 text-sm sm:text-base"
              >
                Request Winter Supplies
              </Link>
              <Link
                to={user?.role === 'volunteer' ? '/volunteer/tasks' : '/register?role=volunteer'}
                className="btn-outline px-5 py-3 text-sm sm:text-base"
              >
                Become a Volunteer
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-6 text-xs font-semibold text-slate-600">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                Atomic No-Double-Booking Engine
              </span>
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck className="h-4 w-4 text-navy-800" />
                Verified Shelter Network
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Truck className="h-4 w-4 text-warm-600" />
                End-to-End Delivery Proof
              </span>
            </div>
          </div>

          <div className="lg:col-span-6">
            <div className="relative rounded-3xl border border-ice-200 bg-white p-3 shadow-elevated">
              <img
                src="/hero-winter-donation.svg"
                alt="Winter blankets and community volunteer delivery illustration"
                className="h-auto w-full rounded-2xl"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Live Impact Statistics */}
      <section className="border-y border-slate-200 bg-navy-900 py-14 text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-warm-500">
                Real-Time Database Metrics
              </p>
              <h2 className="mt-1 text-2xl font-extrabold sm:text-3xl">
                Transparent Winter Relief Impact
              </h2>
            </div>
            <div className="flex items-center gap-3">
              {stats?.has_demo_data && (
                <span className="rounded-full border border-ice-300/30 bg-navy-800 px-3 py-1 text-xs font-semibold text-ice-200">
                  Includes seeded sample data + live updates
                </span>
              )}
              <Link to="/impact" className="text-sm font-semibold text-warm-500 hover:underline">
                View full analytics →
              </Link>
            </div>
          </div>

          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <div className="rounded-2xl border border-navy-700 bg-navy-800/80 p-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-ice-200">Total Items Pledged</p>
              <p className="mt-2 text-3xl font-extrabold text-white">
                {summary ? summary.total_items_pledged : '—'}
              </p>
              <p className="mt-1 text-xs text-ice-300">
                {summary ? `${summary.total_blankets_collected} blankets · ${summary.total_jackets_collected} jackets` : 'Loading...'}
              </p>
            </div>
            <div className="rounded-2xl border border-navy-700 bg-navy-800/80 p-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-ice-200">Units Delivered</p>
              <p className="mt-2 text-3xl font-extrabold text-warm-500">
                {summary ? summary.total_delivered_units : '—'}
              </p>
              <p className="mt-1 text-xs text-ice-300">
                {summary ? `${summary.completed_deliveries} confirmed handoffs` : 'Loading...'}
              </p>
            </div>
            <div className="rounded-2xl border border-navy-700 bg-navy-800/80 p-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-ice-200">Verified Shelters</p>
              <p className="mt-2 text-3xl font-extrabold text-white">
                {summary ? summary.verified_shelters : '—'}
              </p>
              <p className="mt-1 text-xs text-ice-300">
                {summary ? `${summary.pending_requests} open requests needing help` : 'Loading...'}
              </p>
            </div>
            <div className="rounded-2xl border border-navy-700 bg-navy-800/80 p-5">
              <p className="text-xs font-semibold uppercase tracking-wider text-ice-200">Active Volunteers</p>
              <p className="mt-2 text-3xl font-extrabold text-white">
                {summary ? summary.active_volunteers : '—'}
              </p>
              <p className="mt-1 text-xs text-ice-300">Community drivers &amp; coordinators</p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works & Donor-to-Shelter Workflow */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <p className="text-xs font-bold uppercase tracking-wider text-warm-600">How Blanket Run Works</p>
          <h2 className="mt-2 text-3xl font-extrabold text-navy-900">
            From Closet to Shelter in Five Transparent Steps
          </h2>
          <p className="mt-3 text-sm text-slate-600 sm:text-base">
            Every pledge is atomically matched to real shelter demand and tracked until physical receipt is confirmed.
          </p>
        </div>

        <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
          {WORKFLOW_STEPS.map((item) => (
            <div key={item.step} className="card relative flex flex-col justify-between p-5">
              <div>
                <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-ice-100 text-xs font-extrabold text-navy-900">
                  {item.step}
                </span>
                <h3 className="mt-4 text-base font-bold text-navy-900">{item.title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-slate-600">{item.detail}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Donation Categories */}
      <section className="bg-ice-50/70 py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-warm-600">What You Can Give</p>
              <h2 className="mt-1 text-3xl font-extrabold text-navy-900">Winter Donation Categories</h2>
            </div>
            <Link to="/register?role=donor" className="btn-outline">
              Start a Donation
            </Link>
          </div>

          <div className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
            {CATEGORIES.map((cat) => {
              const Icon = cat.icon;
              return (
                <div key={cat.name} className="card flex flex-col justify-between p-5 transition-transform hover:-translate-y-0.5">
                  <div>
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-900 text-white">
                      <Icon className="h-5 w-5" />
                    </div>
                    <h3 className="mt-4 text-base font-bold text-navy-900">{cat.name}</h3>
                    <p className="mt-2 text-xs leading-relaxed text-slate-600">{cat.description}</p>
                  </div>
                  <Link
                    to="/register?role=donor"
                    className="mt-4 inline-flex items-center gap-1 text-xs font-bold text-warm-600 hover:text-warm-700"
                  >
                    Donate {cat.name.toLowerCase()} →
                  </Link>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Volunteer & Shelter Callout */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="rounded-3xl bg-navy-900 p-8 text-white sm:p-10">
            <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-warm-600 text-white">
              <Users className="h-6 w-6" />
            </div>
            <h3 className="mt-5 text-2xl font-extrabold">Drive Warmth Across Your City</h3>
            <p className="mt-3 text-sm leading-relaxed text-ice-200">
              Volunteers browse nearby matched pickups by neighborhood, accept tasks with one click, unlock verified
              pickup &amp; shelter contact details only when assigned, and upload delivery proof.
            </p>
            <div className="mt-6">
              <Link to="/register?role=volunteer" className="btn-primary">
                Become a Volunteer
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>

          <div className="rounded-3xl border border-ice-200 bg-ice-100/70 p-8 text-navy-900 sm:p-10">
            <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-navy-900 text-white">
              <Building2 className="h-6 w-6" />
            </div>
            <h3 className="mt-5 text-2xl font-extrabold">For Shelters &amp; Relief NGOs</h3>
            <p className="mt-3 text-sm leading-relaxed text-slate-700">
              Publish winter supply needs with urgency levels, receive automated partial or full matches from local
              donors, track volunteer transit, and confirm delivery receipt cleanly.
            </p>
            <div className="mt-6">
              <Link to="/register?role=shelter" className="btn-secondary">
                Register Shelter / NGO
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Testimonials (Explicitly Marked Demo Content) */}
      <section className="border-t border-slate-200 bg-white py-16">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-xs font-bold uppercase tracking-wider text-warm-600">Community Voices</p>
              <h2 className="mt-1 text-3xl font-extrabold text-navy-900">Built for Real-World Coordination</h2>
            </div>
            <span className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800">
              Clearly Labeled Sample Demo Testimonials
            </span>
          </div>

          <div className="mt-8 grid gap-6 md:grid-cols-3">
            {DEMO_TESTIMONIALS.map((t) => (
              <div key={t.author} className="card flex flex-col justify-between bg-slate-50/70 p-6">
                <p className="text-sm leading-relaxed text-slate-700">“{t.quote}”</p>
                <div className="mt-5 border-t border-slate-200 pt-4">
                  <p className="text-sm font-bold text-navy-900">{t.author}</p>
                  <p className="text-xs text-slate-500">{t.role}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};
