import React, { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { AlertCircle, Building2, HeartHandshake, Truck, UserPlus } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { UserRole } from '../../types';
import { getRoleHomePath } from '../../utils/formatters';

interface RegisterForm {
  name: string;
  email: string;
  password: string;
  role: Exclude<UserRole, 'admin'>;
  phone: string;
  address: string;
  city?: string;
  shelter_name?: string;
  registration_number?: string;
  vehicle_type?: string;
  availability?: string;
}

const ROLES: Array<{ id: Exclude<UserRole, 'admin'>; label: string; desc: string; icon: React.ComponentType<{ className?: string }> }> = [
  { id: 'donor', label: 'Donor', desc: 'Give blankets & winter wear', icon: HeartHandshake },
  { id: 'shelter', label: 'Shelter / NGO', desc: 'Request winter supplies', icon: Building2 },
  { id: 'volunteer', label: 'Volunteer', desc: 'Pick up & deliver items', icon: Truck },
];

export const RegisterPage: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialRoleParam = searchParams.get('role');
  const initialRole: Exclude<UserRole, 'admin'> =
    initialRoleParam === 'shelter' || initialRoleParam === 'volunteer' ? initialRoleParam : 'donor';

  const { register: registerUser } = useAuth();
  const navigate = useNavigate();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<RegisterForm>({
    defaultValues: { role: initialRole },
  });

  const selectedRole = watch('role');

  const onSubmit = async (values: RegisterForm) => {
    setServerError(null);
    try {
      const user = await registerUser(values as unknown as Record<string, unknown>);
      navigate(getRoleHomePath(user.role), { replace: true });
    } catch (err) {
      setServerError(err instanceof Error ? err.message : 'Registration failed');
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="card">
        <h1 className="text-2xl font-extrabold text-navy-900">Create Your Blanket Run Account</h1>
        <p className="mt-1 text-sm text-slate-600">
          Choose your role below to join the winter donation network.
        </p>

        {serverError && (
          <div className="mt-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{serverError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-5">
          <div>
            <label className="input-label">Account Role</label>
            <div className="grid gap-3 sm:grid-cols-3">
              {ROLES.map((r) => {
                const Icon = r.icon;
                const active = selectedRole === r.id;
                return (
                  <button
                    key={r.id}
                    type="button"
                    onClick={() => setValue('role', r.id)}
                    className={`rounded-xl border p-3.5 text-left transition-all ${
                      active
                        ? 'border-warm-600 bg-warm-50 ring-2 ring-warm-500/20'
                        : 'border-slate-200 bg-white hover:border-navy-700'
                    }`}
                  >
                    <Icon className={`h-5 w-5 ${active ? 'text-warm-600' : 'text-navy-800'}`} />
                    <p className="mt-2 text-sm font-bold text-navy-900">{r.label}</p>
                    <p className="text-xs text-slate-500">{r.desc}</p>
                  </button>
                );
              })}
            </div>
            <input type="hidden" {...register('role')} />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="input-label" htmlFor="reg-name">Full Name</label>
              <input
                id="reg-name"
                className="input-field"
                placeholder="Your full name"
                {...register('name', { required: 'Name is required', minLength: { value: 2, message: 'At least 2 characters' } })}
              />
              {errors.name && <p className="mt-1 text-xs text-rose-600">{errors.name.message}</p>}
            </div>

            <div>
              <label className="input-label" htmlFor="reg-email">Email Address</label>
              <input
                id="reg-email"
                type="email"
                className="input-field"
                placeholder="name@example.org"
                {...register('email', { required: 'Email is required' })}
              />
              {errors.email && <p className="mt-1 text-xs text-rose-600">{errors.email.message}</p>}
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="input-label" htmlFor="reg-phone">Phone Number</label>
              <input
                id="reg-phone"
                className="input-field"
                placeholder="+1-555-0123"
                {...register('phone', { required: 'Phone is required' })}
              />
              {errors.phone && <p className="mt-1 text-xs text-rose-600">{errors.phone.message}</p>}
            </div>

            <div>
              <label className="input-label" htmlFor="reg-password">Password</label>
              <input
                id="reg-password"
                type="password"
                className="input-field"
                placeholder="Min 8 chars, letters + numbers"
                {...register('password', {
                  required: 'Password is required',
                  minLength: { value: 8, message: 'Minimum 8 characters' },
                })}
              />
              {errors.password && <p className="mt-1 text-xs text-rose-600">{errors.password.message}</p>}
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="sm:col-span-2">
              <label className="input-label" htmlFor="reg-address">Street Address</label>
              <input
                id="reg-address"
                className="input-field"
                placeholder="742 Aurora Blvd, Denver, CO"
                {...register('address', { required: 'Address is required' })}
              />
              {errors.address && <p className="mt-1 text-xs text-rose-600">{errors.address.message}</p>}
            </div>
            <div>
              <label className="input-label" htmlFor="reg-city">City</label>
              <input
                id="reg-city"
                className="input-field"
                placeholder="Denver"
                {...register('city')}
              />
            </div>
          </div>

          {selectedRole === 'shelter' && (
            <div className="grid gap-4 rounded-xl border border-ice-200 bg-ice-50/70 p-4 sm:grid-cols-2">
              <div>
                <label className="input-label" htmlFor="reg-shelter-name">Shelter / NGO Name</label>
                <input
                  id="reg-shelter-name"
                  className="input-field"
                  placeholder="Haven Hope Winter Shelter"
                  {...register('shelter_name', { required: 'Shelter name is required' })}
                />
                {errors.shelter_name && (
                  <p className="mt-1 text-xs text-rose-600">{errors.shelter_name.message}</p>
                )}
              </div>
              <div>
                <label className="input-label" htmlFor="reg-ngo-num">NGO Registration ID (Optional)</label>
                <input
                  id="reg-ngo-num"
                  className="input-field"
                  placeholder="NGO-CO-12345"
                  {...register('registration_number')}
                />
              </div>
            </div>
          )}

          {selectedRole === 'volunteer' && (
            <div className="grid gap-4 rounded-xl border border-ice-200 bg-ice-50/70 p-4 sm:grid-cols-2">
              <div>
                <label className="input-label" htmlFor="reg-vehicle">Vehicle Type</label>
                <input
                  id="reg-vehicle"
                  className="input-field"
                  placeholder="Sedan / SUV / Van"
                  {...register('vehicle_type')}
                />
              </div>
              <div>
                <label className="input-label" htmlFor="reg-avail">Availability</label>
                <input
                  id="reg-avail"
                  className="input-field"
                  placeholder="Weekends & Evenings"
                  {...register('availability')}
                />
              </div>
            </div>
          )}

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full py-3">
            <UserPlus className="h-4 w-4" />
            {isSubmitting ? 'Creating account...' : 'Register & Continue'}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600">
          Already have an account?{' '}
          <Link to="/login" className="font-bold text-warm-600 hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
};
