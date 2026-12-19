import React from 'react';
import { ProfileForm } from '../../components/ProfileForm';

export const VolunteerProfilePage: React.FC = () => (
  <div className="mx-auto max-w-3xl space-y-6">
    <div>
      <h1 className="text-2xl font-extrabold text-navy-900">Volunteer Profile</h1>
      <p className="text-sm text-slate-600">Keep your vehicle, service city, and availability schedule current.</p>
    </div>
    <ProfileForm />
  </div>
);
