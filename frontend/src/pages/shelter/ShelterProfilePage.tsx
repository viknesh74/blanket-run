import React from 'react';
import { ProfileForm } from '../../components/ProfileForm';

export const ShelterProfilePage: React.FC = () => (
  <div className="mx-auto max-w-3xl space-y-6">
    <div>
      <h1 className="text-2xl font-extrabold text-navy-900">Shelter / NGO Profile</h1>
      <p className="text-sm text-slate-600">Maintain your organization details, NGO ID, and delivery address.</p>
    </div>
    <ProfileForm />
  </div>
);
