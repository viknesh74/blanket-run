import React, { useState } from 'react';
import { ImagePlus, Loader2, X } from 'lucide-react';
import { api } from '../services/api';

interface ImageUploaderProps {
  purpose: 'donations' | 'proofs';
  value?: string | null;
  onChange: (url: string | null) => void;
  label?: string;
}

export const ImageUploader: React.FC<ImageUploaderProps> = ({
  purpose,
  value,
  onChange,
  label = 'Upload Image (Optional)',
}) => {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setError(null);

    const allowed = ['image/jpeg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      setError('Only JPEG, PNG, or WebP images are supported.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError('Image must be 5 MB or smaller.');
      return;
    }

    setUploading(true);
    try {
      const dataUrl = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result));
        reader.onerror = () => reject(new Error('Failed to read image file'));
        reader.readAsDataURL(file);
      });
      const res = await api.uploadImage({
        image_data: dataUrl,
        content_type: file.type,
        purpose,
      });
      onChange(res.url);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <label className="input-label">{label}</label>
      {value ? (
        <div className="relative inline-block overflow-hidden rounded-xl border border-slate-200 bg-slate-50">
          <img src={value} alt="Uploaded preview" className="h-36 w-56 object-cover" />
          <button
            type="button"
            onClick={() => onChange(null)}
            aria-label="Remove image"
            className="absolute right-2 top-2 rounded-full bg-navy-900/80 p-1 text-white hover:bg-navy-900"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      ) : (
        <label className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-slate-300 bg-ice-50/50 px-4 py-6 text-center transition-colors hover:border-navy-700 hover:bg-ice-50">
          {uploading ? (
            <Loader2 className="h-7 w-7 animate-spin text-navy-700" />
          ) : (
            <ImagePlus className="h-7 w-7 text-navy-700" />
          )}
          <span className="mt-2 text-sm font-semibold text-navy-900">
            {uploading ? 'Uploading securely...' : 'Click to upload JPEG, PNG, or WebP'}
          </span>
          <span className="mt-0.5 text-xs text-slate-500">Max 5 MB · Encrypted storage</span>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handleFile}
            className="hidden"
            disabled={uploading}
          />
        </label>
      )}
      {error && <p className="mt-1.5 text-xs font-medium text-rose-600">{error}</p>}
    </div>
  );
};
