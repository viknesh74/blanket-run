import React from 'react';
import { Link } from 'react-router-dom';
import { Building2, HeartHandshake, ShieldAlert, Truck, ArrowRight } from 'lucide-react';
import { TrackingTimeline } from '../../components/TrackingTimeline';

export const HowItWorksPage: React.FC = () => {
  return (
    <div className="mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="max-w-3xl">
        <p className="text-xs font-bold uppercase tracking-wider text-warm-600">Platform Guide</p>
        <h1 className="mt-2 text-3xl font-extrabold text-navy-900 sm:text-4xl">
          How Blanket Run Coordinates Every Delivery
        </h1>
        <p className="mt-3 text-base text-slate-600">
          Four dedicated roles collaborate inside one unified matching and tracking workflow.
        </p>
      </div>

      <div className="mt-10 grid gap-6 md:grid-cols-2">
        <div className="card">
          <HeartHandshake className="h-6 w-6 text-warm-600" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">1. Donors</h2>
          <p className="mt-2 text-sm text-slate-600">
            Register winter items by category, quantity, condition, pickup location, and optional photo. Auto-matching
            immediately pairs available supplies with urgent shelter requests—or donors can browse open shelter needs
            and pledge directly.
          </p>
        </div>

        <div className="card">
          <Building2 className="h-6 w-6 text-navy-800" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">2. Shelters &amp; NGOs</h2>
          <p className="mt-2 text-sm text-slate-600">
            Submit requests specifying item category, needed units, urgency (Critical to Low), and delivery details.
            Track incoming matches and confirm final physical receipt to complete the donation lifecycle.
          </p>
        </div>

        <div className="card">
          <Truck className="h-6 w-6 text-warm-600" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">3. Volunteers</h2>
          <p className="mt-2 text-sm text-slate-600">
            Browse matched tasks by city area, claim pickups atomically so two drivers never collide, unlock donor and
            shelter contact details once assigned, and update Collected → In Transit → Delivered with photo proof.
          </p>
        </div>

        <div className="card">
          <ShieldAlert className="h-6 w-6 text-navy-800" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">4. Administrators</h2>
          <p className="mt-2 text-sm text-slate-600">
            Verify legitimate shelter accounts, monitor live platform analytics, manage volunteer assignments, review
            audit logs, and suspend fraudulent users immediately.
          </p>
        </div>
      </div>

      <div className="card mt-8">
        <h2 className="text-lg font-bold text-navy-900">Smart Partial Matching Engine</h2>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">
          When a shelter requests 20 blankets and Donor A offers 15 while Donor B offers 10, Blanket Run atomically
          allocates 15 blankets from Donor A and 5 from Donor B—leaving 5 blankets available on Donor B for the next
          shelter in need. Critical urgency and same-city proximity are prioritized first.
        </p>
        <div className="mt-6">
          <p className="mb-3 text-xs font-bold uppercase tracking-wider text-slate-500">
            Standard 6-Stage Match Lifecycle
          </p>
          <TrackingTimeline status="In Transit" />
        </div>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link to="/register" className="btn-primary">
            Create an Account
            <ArrowRight className="h-4 w-4" />
          </Link>
          <Link to="/impact" className="btn-outline">
            Explore Live Impact
          </Link>
        </div>
      </div>
    </div>
  );
};
