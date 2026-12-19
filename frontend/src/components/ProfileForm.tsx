import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { CheckCircle2, Save } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import { StatusBadge } from './StatusBadge';

interface ProfileFormValues {
  name: string;
  phone: string;
  address: string;
  city: string;
  shelter_name?: string;
  registration_number?: string;
  vehicle_type?: string;
  availability?: string;
}

export const ProfileForm: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ProfileFormValues>({
    defaultValues: {
      name: user?.name || '',
      phone: user?.phone || '',
      address: user?.address || '',
      city: user?.city || '',
      shelter_name: user?.shelter_name || '',
      registration_number: user?.registration_number || '',
      vehicle_type: user?.vehicle_type || '',
      availability: user?.availability || '',
    },
  });

  if (!user) return null;

  const onSubmit = async (values: ProfileFormValues) => {
    setSaved(false);
    setError(null);
    try {
      await api.updateProfile(values as unknown as Record<string, unknown>);
      await refreshUser();
      setSaved(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to save profile');
    }
  };

  return (
    <div className="card">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
        <div>
          <h2 className="text-lg font-extrabold text-navy-900">Account Profile</h2>
          <p className="text-xs text-slate-500">{user.email} · Role: {user.role.toUpperCase()}</p>
        </div>
        <div className="flex items-center gap-2">
          <StatusBadge value={user.account_status} />
          {user.role === 'shelter' && user.verification_status && (
            <StatusBadge value={user.verification_status} />
          )}
        </div>
      </div>

      {saved && (
        <div className="mt-4 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
          <CheckCircle2 className="h-4 w-4" />
          Profile updated successfully.
        </div>
      )}
      {error && (
        <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit(onSubmit)} className="mt-5 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="input-label">Full Name</label>
            <input
              className="input-field"
              {...register('name', { required: 'Name is required' })}
            />
            {errors.name && <p className="mt-1 text-xs text-rose-600">{errors.name.message}</p>}
          </div>
          <div>
            <label className="input-label">Phone Number</label>
            <input
              className="input-field"
              {...register('phone', { required: 'Phone is required' })}
            />
            {errors.phone && <p className="mt-1 text-xs text-rose-600">{errors.phone.message}</p>}
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div className="sm:col-span-2">
            <label className="input-label">Address</label>
            <input
              className="input-field"
              {...register('address', { required: 'Address is required' })}
            />
          </div>
          <div>
            <label className="input-label">City</label>
            <input className="input-field" {...register('city')} />
          </div>
        </div>

        {user.role === 'shelter' && (
          <div className="grid gap-4 rounded-xl bg-ice-50 p-4 sm:grid-cols-2">
            <div>
              <label className="input-label">Shelter / NGO Name</label>
              <input className="input-field" {...register('shelter_name')} />
            </div>
            <div>
              <label className="input-label">NGO Registration ID</label>
              <input className="input-field" {...register('registration_number')} />
            </div>
          </div>
        )}

        {user.role === 'volunteer' && (
          <div className="grid gap-4 rounded-xl bg-ice-50 p-4 sm:grid-cols-2">
            <div>
              <label className="input-label">Vehicle Type</label>
              <input className="input-field" {...register('vehicle_type')} />
            </div>
            <div>
              <label className="input-label">Availability</label>
              <input className="input-field" {...register('availability')} />
            </div>
          </div>
        )}

        <button type="submit" disabled={isSubmitting} className="btn-primary">
          <Save className="h-4 w-4" />
          {isSubmitting ? 'Saving...' : 'Save Changes'}
        </button>
      </form>
    </div>
  );
};
