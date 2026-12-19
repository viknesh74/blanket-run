import React from 'react';
import { Link } from 'react-router-dom';
import { Cloud, Database, Lock, ShieldCheck, Sparkles, ArrowRight } from 'lucide-react';

export const AboutPage: React.FC = () => {
  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="card bg-gradient-to-br from-navy-900 to-navy-800 p-8 text-white sm:p-12">
        <p className="text-xs font-bold uppercase tracking-wider text-warm-500">About Blanket Run</p>
        <h1 className="mt-2 text-3xl font-extrabold sm:text-4xl">Donate Warmth. Deliver Hope.</h1>
        <p className="mt-4 max-w-3xl text-base leading-relaxed text-ice-100">
          Every winter, thousands of households want to donate unused blankets and coats, while local shelters face
          sudden shortages during cold snaps. Blanket Run bridges that gap with real-time demand matching,
          privacy-preserving volunteer dispatch, and verified shelter confirmation.
        </p>
      </div>

      <div className="mt-10 grid gap-6 md:grid-cols-2">
        <div className="card">
          <Sparkles className="h-6 w-6 text-warm-600" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">Our Mission</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Built for WeMakeDevs AWS Winter Hacks 2026, Blanket Run eliminates uncoordinated drop-offs and duplicate
            promises. Donors see open shelter requests, shelters prioritize urgent needs, and volunteers bridge the
            last mile cleanly.
          </p>
        </div>

        <div className="card">
          <ShieldCheck className="h-6 w-6 text-navy-800" />
          <h2 className="mt-3 text-lg font-bold text-navy-900">Privacy &amp; Accountability</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Personal phone numbers and exact pickup addresses are hidden from public listings and unclaimed volunteer
            queues. Contact details unlock strictly for the volunteer who claims a task, and admins verify shelters
            with full audit trails.
          </p>
        </div>
      </div>

      <div className="card mt-8">
        <h2 className="text-xl font-extrabold text-navy-900">AWS Serverless Architecture</h2>
        <div className="mt-5 grid gap-5 sm:grid-cols-3">
          <div className="rounded-xl border border-slate-200 bg-ice-50/50 p-4">
            <Cloud className="h-5 w-5 text-navy-800" />
            <h3 className="mt-2 text-sm font-bold text-navy-900">API Gateway &amp; Lambda</h3>
            <p className="mt-1 text-xs text-slate-600">
              Stateless Python Lambda handlers run matching, RBAC checks, and CloudWatch logging.
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-ice-50/50 p-4">
            <Database className="h-5 w-5 text-warm-600" />
            <h3 className="mt-2 text-sm font-bold text-navy-900">DynamoDB Transactions</h3>
            <p className="mt-1 text-xs text-slate-600">
              Conditional atomic writes prevent double-allocation of blankets and concurrent volunteer claiming.
            </p>
          </div>
          <div className="rounded-xl border border-slate-200 bg-ice-50/50 p-4">
            <Lock className="h-5 w-5 text-emerald-700" />
            <h3 className="mt-2 text-sm font-bold text-navy-900">Cognito, S3 &amp; SNS</h3>
            <p className="mt-1 text-xs text-slate-600">
              Role-scoped authentication, private encrypted image storage, and instant status notifications.
            </p>
          </div>
        </div>
        <div className="mt-6">
          <Link to="/register" className="btn-primary">
            Join Blanket Run Today
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </div>
    </div>
  );
};
