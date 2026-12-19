import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { AlertCircle, LogIn } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { getRoleHomePath } from '../../utils/formatters';

interface LoginForm {
  email: string;
  password: string;
}

const DEMO_ACCOUNTS = [
  { label: 'Donor Demo', email: 'donor@blanketrun.org', pass: 'Warmth2026!', role: 'Donor' },
  { label: 'Shelter Demo', email: 'shelter@blanketrun.org', pass: 'Warmth2026!', role: 'Shelter' },
  { label: 'Volunteer Demo', email: 'volunteer@blanketrun.org', pass: 'Warmth2026!', role: 'Volunteer' },
  { label: 'Admin Demo', email: 'admin@blanketrun.org', pass: 'AdminWarmth2026!', role: 'Admin' },
];

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>();

  const onSubmit = async (values: LoginForm) => {
    setServerError(null);
    try {
      const user = await login(values.email, values.password);
      navigate(getRoleHomePath(user.role), { replace: true });
    } catch (err) {
      setServerError(err instanceof Error ? err.message : 'Unable to sign in');
    }
  };

  const quickFillAndLogin = async (email: string, password: string) => {
    setValue('email', email);
    setValue('password', password);
    setServerError(null);
    try {
      const user = await login(email, password);
      navigate(getRoleHomePath(user.role), { replace: true });
    } catch (err) {
      setServerError(err instanceof Error ? err.message : 'Unable to sign in');
    }
  };

  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="grid gap-8 lg:grid-cols-12">
        <div className="card lg:col-span-7">
          <h1 className="text-2xl font-extrabold text-navy-900">Sign in to Blanket Run</h1>
          <p className="mt-1 text-sm text-slate-600">
            Access your donor, shelter, volunteer, or administrator dashboard.
          </p>

          {serverError && (
            <div className="mt-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
              <AlertCircle className="h-4 w-4 shrink-0" />
              <span>{serverError}</span>
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
            <div>
              <label className="input-label" htmlFor="login-email">Email Address</label>
              <input
                id="login-email"
                type="email"
                className="input-field"
                placeholder="you@example.org"
                {...register('email', { required: 'Email is required' })}
              />
              {errors.email && <p className="mt-1 text-xs text-rose-600">{errors.email.message}</p>}
            </div>

            <div>
              <label className="input-label" htmlFor="login-password">Password</label>
              <input
                id="login-password"
                type="password"
                className="input-field"
                placeholder="Enter your password"
                {...register('password', { required: 'Password is required' })}
              />
              {errors.password && <p className="mt-1 text-xs text-rose-600">{errors.password.message}</p>}
            </div>

            <button type="submit" disabled={isSubmitting} className="btn-primary w-full py-3">
              <LogIn className="h-4 w-4" />
              {isSubmitting ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-600">
            New to Blanket Run?{' '}
            <Link to="/register" className="font-bold text-warm-600 hover:underline">
              Create an account
            </Link>
          </p>
        </div>

        <div className="card bg-ice-50/70 lg:col-span-5">
          <span className="rounded-full bg-navy-900 px-2.5 py-1 text-[11px] font-bold uppercase tracking-wider text-white">
            Hackathon Quick Access
          </span>
          <h2 className="mt-3 text-lg font-extrabold text-navy-900">Sample Demo Accounts</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Click any role below to sign in with pre-seeded demo credentials via the real JWT backend.
          </p>

          <div className="mt-4 space-y-2.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => quickFillAndLogin(acc.email, acc.pass)}
                className="flex w-full items-center justify-between rounded-xl border border-ice-200 bg-white px-4 py-3 text-left transition-all hover:border-warm-500 hover:shadow-sm"
              >
                <div>
                  <p className="text-sm font-bold text-navy-900">{acc.label}</p>
                  <p className="text-xs text-slate-500">{acc.email}</p>
                </div>
                <span className="rounded-lg bg-ice-100 px-2.5 py-1 text-xs font-bold text-navy-900">
                  Use {acc.role}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
