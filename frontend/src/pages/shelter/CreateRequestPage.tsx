import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { AlertCircle, PlusCircle } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';
import { ITEM_CATEGORIES, URGENCY_LEVELS } from '../../utils/formatters';

interface RequestForm {
  category: string;
  requested_quantity: number;
  urgency: string;
  delivery_location: string;
  delivery_city: string;
  contact_name: string;
  contact_phone: string;
  notes: string;
  auto_match: boolean;
}

export const CreateRequestPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RequestForm>({
    defaultValues: {
      category: 'Blankets',
      requested_quantity: 20,
      urgency: 'high',
      delivery_location: user?.address || '',
      delivery_city: user?.city || '',
      contact_name: user?.name || '',
      contact_phone: user?.phone || '',
      notes: '',
      auto_match: true,
    },
  });

  const onSubmit = async (values: RequestForm) => {
    setError(null);
    try {
      await api.createRequest({
        ...values,
        requested_quantity: Number(values.requested_quantity),
      });
      navigate('/shelter/requests');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to create request');
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Request Winter Supplies</h1>
        <p className="text-sm text-slate-600">
          Specify needed items and urgency so Blanket Run can match available donor inventory immediately.
        </p>
      </div>

      <div className="card">
        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-3">
            <div>
              <label className="input-label">Category</label>
              <select className="input-field" {...register('category')}>
                {ITEM_CATEGORIES.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="input-label">Required Quantity</label>
              <input
                type="number"
                min={1}
                max={10000}
                className="input-field"
                {...register('requested_quantity', {
                  required: 'Quantity required',
                  min: { value: 1, message: 'At least 1' },
                })}
              />
              {errors.requested_quantity && (
                <p className="mt-1 text-xs text-rose-600">{errors.requested_quantity.message}</p>
              )}
            </div>
            <div>
              <label className="input-label">Urgency Level</label>
              <select className="input-field" {...register('urgency')}>
                {URGENCY_LEVELS.map((u) => (
                  <option key={u.value} value={u.value}>{u.label}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="sm:col-span-2">
              <label className="input-label">Delivery Address</label>
              <input
                className="input-field"
                {...register('delivery_location', { required: 'Delivery address is required' })}
              />
              {errors.delivery_location && (
                <p className="mt-1 text-xs text-rose-600">{errors.delivery_location.message}</p>
              )}
            </div>
            <div>
              <label className="input-label">City</label>
              <input className="input-field" {...register('delivery_city')} />
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="input-label">Receiving Contact Name</label>
              <input
                className="input-field"
                {...register('contact_name', { required: 'Contact name is required' })}
              />
              {errors.contact_name && (
                <p className="mt-1 text-xs text-rose-600">{errors.contact_name.message}</p>
              )}
            </div>
            <div>
              <label className="input-label">Receiving Contact Phone</label>
              <input
                className="input-field"
                {...register('contact_phone', { required: 'Contact phone is required' })}
              />
              {errors.contact_phone && (
                <p className="mt-1 text-xs text-rose-600">{errors.contact_phone.message}</p>
              )}
            </div>
          </div>

          <div>
            <label className="input-label">Receiving Notes (Optional)</label>
            <textarea
              rows={3}
              className="input-field"
              placeholder="Loading dock instructions or preferred receiving hours..."
              {...register('notes')}
            />
          </div>

          <label className="flex items-center gap-2.5 rounded-xl bg-ice-50 px-4 py-3 text-sm font-medium text-navy-900">
            <input type="checkbox" className="h-4 w-4 accent-warm-600" {...register('auto_match')} />
            Run matching engine automatically upon publishing request
          </label>

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full py-3">
            <PlusCircle className="h-4 w-4" />
            {isSubmitting ? 'Submitting Request...' : 'Publish Supply Request'}
          </button>
        </form>
      </div>
    </div>
  );
};
