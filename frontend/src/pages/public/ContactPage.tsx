import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { CheckCircle2, Mail, MapPin, Send } from 'lucide-react';
import { api } from '../../services/api';

interface ContactForm {
  name: string;
  email: string;
  subject: string;
  message: string;
}

export const ContactPage: React.FC = () => {
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<ContactForm>();

  const onSubmit = async (values: ContactForm) => {
    setError(null);
    try {
      await api.submitContact(values);
      setSubmitted(true);
      reset();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to send message');
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="grid gap-8 lg:grid-cols-12">
        <div className="lg:col-span-5">
          <p className="text-xs font-bold uppercase tracking-wider text-warm-600">Get in Touch</p>
          <h1 className="mt-2 text-3xl font-extrabold text-navy-900">Contact Blanket Run</h1>
          <p className="mt-3 text-sm leading-relaxed text-slate-600">
            Questions about shelter onboarding, bulk corporate blanket drives, or volunteer logistics? Reach our team
            directly below.
          </p>

          <div className="mt-6 space-y-4">
            <div className="card flex items-start gap-3 p-4">
              <Mail className="mt-0.5 h-5 w-5 text-warm-600" />
              <div>
                <p className="text-sm font-bold text-navy-900">Support Desk</p>
                <p className="text-xs text-slate-600">support@blanketrun.org</p>
              </div>
            </div>
            <div className="card flex items-start gap-3 p-4">
              <MapPin className="mt-0.5 h-5 w-5 text-navy-800" />
              <div>
                <p className="text-sm font-bold text-navy-900">Hackathon Demo Hub</p>
                <p className="text-xs text-slate-600">WeMakeDevs AWS Winter Hacks 2026</p>
              </div>
            </div>
          </div>
        </div>

        <div className="card lg:col-span-7">
          {submitted && (
            <div className="mb-5 flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800">
              <CheckCircle2 className="h-5 w-5 shrink-0" />
              Message received! Our admin team can review it in the Reports panel.
            </div>
          )}
          {error && (
            <div className="mb-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="input-label" htmlFor="c-name">Name</label>
                <input
                  id="c-name"
                  className="input-field"
                  placeholder="Your name"
                  {...register('name', { required: 'Name is required' })}
                />
                {errors.name && <p className="mt-1 text-xs text-rose-600">{errors.name.message}</p>}
              </div>
              <div>
                <label className="input-label" htmlFor="c-email">Email</label>
                <input
                  id="c-email"
                  type="email"
                  className="input-field"
                  placeholder="you@example.org"
                  {...register('email', { required: 'Email is required' })}
                />
                {errors.email && <p className="mt-1 text-xs text-rose-600">{errors.email.message}</p>}
              </div>
            </div>

            <div>
              <label className="input-label" htmlFor="c-subject">Subject</label>
              <input
                id="c-subject"
                className="input-field"
                placeholder="Bulk donation or shelter inquiry"
                {...register('subject', { required: 'Subject is required', minLength: { value: 3, message: 'Too short' } })}
              />
              {errors.subject && <p className="mt-1 text-xs text-rose-600">{errors.subject.message}</p>}
            </div>

            <div>
              <label className="input-label" htmlFor="c-msg">Message</label>
              <textarea
                id="c-msg"
                rows={4}
                className="input-field"
                placeholder="Tell us how we can help..."
                {...register('message', {
                  required: 'Message is required',
                  minLength: { value: 10, message: 'Please enter at least 10 characters' },
                })}
              />
              {errors.message && <p className="mt-1 text-xs text-rose-600">{errors.message.message}</p>}
            </div>

            <button type="submit" disabled={isSubmitting} className="btn-primary">
              <Send className="h-4 w-4" />
              {isSubmitting ? 'Sending...' : 'Send Message'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};
