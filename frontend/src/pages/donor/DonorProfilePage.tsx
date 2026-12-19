import React from 'react';
import { ProfileForm } from '../../components/ProfileForm';

export const DonorProfilePage: React.FC = () => (
  <div className="mx-auto max-w-3xl space-y-6">
    <div>
      <h1 className="text-2xl font-extrabold text-navy-900">Donor Profile</h1>
      <p className="text-sm text-slate-600">Keep your default pickup address and contact number up to date.</p>
    </div>
    <ProfileForm />
  </div>
);
