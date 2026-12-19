import React, { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { AlertCircle, PackagePlus } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { api } from '../../services/api';
import { ITEM_CATEGORIES, ITEM_CONDITIONS } from '../../utils/formatters';
import { ImageUploader } from '../../components/ImageUploader';

interface DonationForm {
  category: string;
  quantity: number;
  condition: string;
  pickup_location: string;
  pickup_city: string;
  notes: string;
  auto_match: boolean;
}

export const CreateDonationPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const preferredRequestId = searchParams.get('requestId');
  const preselectedCategory = searchParams.get('category');

  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<DonationForm>({
    defaultValues: {
      category:
        preselectedCategory && ITEM_CATEGORIES.includes(preselectedCategory as any)
          ? preselectedCategory
          : 'Blankets',
      quantity: 10,
      condition: 'New',
      pickup_location: user?.address || '',
      pickup_city: user?.city || '',
      notes: '',
      auto_match: true,
    },
  });

  const onSubmit = async (values: DonationForm) => {
    setError(null);
    try {
      const payload: Record<string, unknown> = {
        ...values,
        quantity: Number(values.quantity),
        image_url: imageUrl,
      };
      if (preferredRequestId) {
        payload.preferred_request_id = preferredRequestId;
      }
      const res = await api.createDonation(payload);
      navigate(`/donor/donations/${res.donation.donation_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to register donation');
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-navy-900">Create Winter Donation</h1>
        <p className="text-sm text-slate-600">
          {preferredRequestId
            ? `Pledging directly to shelter request ${preferredRequestId}.`
            : 'Register your winter items to match automatically with shelters in need.'}
        </p>
      </div>

      <div className="card">
        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="input-label" htmlFor="don-cat">Item Category</label>
              <select id="don-cat" className="input-field" {...register('category')}>
                {ITEM_CATEGORIES.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="input-label" htmlFor="don-qty">Quantity</label>
              <input
                id="don-qty"
                type="number"
                min={1}
                max={10000}
                className="input-field"
                {...register('quantity', {
                  required: 'Quantity is required',
                  min: { value: 1, message: 'Minimum 1 item' },
                  max: { value: 10000, message: 'Max 10,000 items' },
                })}
              />
              {errors.quantity && <p className="mt-1 text-xs text-rose-600">{errors.quantity.message}</p>}
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="input-label" htmlFor="don-cond">Item Condition</label>
              <select id="don-cond" className="input-field" {...register('condition')}>
                {ITEM_CONDITIONS.map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="input-label" htmlFor="don-city">Pickup City</label>
              <input
                id="don-city"
                className="input-field"
                placeholder="Denver"
                {...register('pickup_city')}
              />
            </div>
          </div>

          <div>
            <label className="input-label" htmlFor="don-loc">Pickup Street Address</label>
            <input
              id="don-loc"
              className="input-field"
              placeholder="428 Pinecrest Ave, Denver, CO"
              {...register('pickup_location', { required: 'Pickup address is required' })}
            />
            {errors.pickup_location && (
              <p className="mt-1 text-xs text-rose-600">{errors.pickup_location.message}</p>
            )}
          </div>

          <div>
            <label className="input-label" htmlFor="don-notes">Packing Notes (Optional)</label>
            <textarea
              id="don-notes"
              rows={3}
              className="input-field"
              placeholder="Sizes, box count, or preferred pickup window..."
              {...register('notes')}
            />
          </div>

          <ImageUploader
            purpose="donations"
            value={imageUrl}
            onChange={setImageUrl}
            label="Donation Photo (Optional)"
          />

          {!preferredRequestId && (
            <label className="flex items-center gap-2.5 rounded-xl bg-ice-50 px-4 py-3 text-sm font-medium text-navy-900">
              <input type="checkbox" className="h-4 w-4 accent-warm-600" {...register('auto_match')} />
              Automatically match with urgent open shelter requests upon submission
            </label>
          )}

          <button type="submit" disabled={isSubmitting} className="btn-primary w-full py-3">
            <PackagePlus className="h-4 w-4" />
            {isSubmitting ? 'Submitting Donation...' : 'Register Donation'}
          </button>
        </form>
      </div>
    </div>
  );
};
