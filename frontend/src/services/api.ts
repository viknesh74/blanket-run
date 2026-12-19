import {
  AppNotification,
  AuditLog,
  ContactMessage,
  Donation,
  MatchRecord,
  PaginatedResult,
  PlatformAnalytics,
  ShelterRequest,
  User,
  VolunteerAssignment,
  VolunteerAvailableTask,
} from '../types';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
const TOKEN_KEY = 'blanket_run_token';

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(message: string, status: number, code = 'API_ERROR') {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    localStorage.removeItem(TOKEN_KEY);
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((options.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  const payload = await res.json().catch(() => null);
  if (!res.ok || !payload?.success) {
    const errMsg = payload?.error?.message || `Request failed (${res.status})`;
    const errCode = payload?.error?.code || 'ERROR';
    throw new ApiError(errMsg, res.status, errCode);
  }

  return payload.data as T;
}

export const api = {
  // Public
  health: () => request<{ status: string; storage_backend: string; auth_mode: string }>('/api/public/health'),
  publicStats: () => request<PlatformAnalytics>('/api/public/stats'),
  submitContact: (body: { name: string; email: string; subject: string; message: string }) =>
    request<{ message: ContactMessage }>('/api/public/contact', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  // Auth
  register: (body: Record<string, unknown>) =>
    request<{ user: User; token: string | null; auth_mode: string }>('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  login: (body: { email: string; password: string }) =>
    request<{ user: User; token: string | null; auth_mode: string }>('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  me: () => request<{ user: User }>('/api/auth/me'),
  updateProfile: (body: Record<string, unknown>) =>
    request<{ user: User }>('/api/auth/profile', {
      method: 'PUT',
      body: JSON.stringify(body),
    }),

  // Uploads
  uploadImage: (body: { image_data: string; content_type: string; purpose: 'donations' | 'proofs' }) =>
    request<{ object_key: string; url: string }>('/api/uploads/image', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  // Donations
  createDonation: (body: Record<string, unknown>) =>
    request<{ donation: Donation; matches: MatchRecord[] }>('/api/donations', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  myDonations: (params = '') => request<PaginatedResult<Donation>>(`/api/donations/my${params}`),
  availableDonations: (params = '') =>
    request<PaginatedResult<Donation>>(`/api/donations/available${params}`),
  donationDetails: (id: string) =>
    request<{ donation: Donation; matches: MatchRecord[] }>(`/api/donations/${id}`),
  updateDonation: (id: string, body: Record<string, unknown>) =>
    request<{ donation: Donation }>(`/api/donations/${id}`, {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  cancelDonation: (id: string) =>
    request<{ donation: Donation }>(`/api/donations/${id}/cancel`, { method: 'POST' }),

  // Shelter Requests
  createRequest: (body: Record<string, unknown>) =>
    request<{ request: ShelterRequest; matches: MatchRecord[] }>('/api/requests', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  myRequests: (params = '') => request<PaginatedResult<ShelterRequest>>(`/api/requests/my${params}`),
  openRequests: (params = '') =>
    request<PaginatedResult<ShelterRequest>>(`/api/requests/open${params}`),
  requestDetails: (id: string) =>
    request<{ request: ShelterRequest; matches?: MatchRecord[] }>(`/api/requests/${id}`),
  updateRequest: (id: string, body: Record<string, unknown>) =>
    request<{ request: ShelterRequest }>(`/api/requests/${id}`, {
      method: 'PUT',
      body: JSON.stringify(body),
    }),
  cancelRequest: (id: string) =>
    request<{ request: ShelterRequest }>(`/api/requests/${id}/cancel`, { method: 'POST' }),
  shelterMatches: () => request<PaginatedResult<MatchRecord>>('/api/shelter/matches'),
  confirmShelterDelivery: (matchId: string) =>
    request<{ match: MatchRecord }>(`/api/shelter/matches/${matchId}/confirm`, {
      method: 'POST',
    }),

  // Matching
  runMatching: (body: Record<string, unknown> = {}) =>
    request<{ matches_created: number; total_units_allocated: number; matches: MatchRecord[] }>(
      '/api/matches/run',
      { method: 'POST', body: JSON.stringify(body) }
    ),
  allocateMatch: (body: { donation_id: string; request_id: string; quantity?: number }) =>
    request<{ match: MatchRecord }>('/api/matches/allocate', {
      method: 'POST',
      body: JSON.stringify(body),
    }),
  listMatches: (params = '') => request<PaginatedResult<MatchRecord>>(`/api/matches${params}`),

  // Volunteer
  volunteerTasks: () => request<PaginatedResult<VolunteerAvailableTask>>('/api/volunteer/tasks'),
  acceptVolunteerTask: (matchId: string) =>
    request<{ assignment: VolunteerAssignment }>(`/api/volunteer/tasks/${matchId}/accept`, {
      method: 'POST',
    }),
  volunteerAssignments: (params = '') =>
    request<PaginatedResult<VolunteerAssignment>>(`/api/volunteer/assignments${params}`),
  updatePickupStatus: (assignmentId: string, body: { status: string; notes?: string }) =>
    request<{ assignment: VolunteerAssignment }>(`/api/volunteer/assignments/${assignmentId}/pickup`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    }),
  updateDeliveryStatus: (
    assignmentId: string,
    body: { status: string; notes?: string; proof_image_url?: string }
  ) =>
    request<{ assignment: VolunteerAssignment }>(`/api/volunteer/assignments/${assignmentId}/delivery`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    }),
  volunteerStats: () =>
    request<{
      total_assignments: number;
      active_assignments: number;
      completed_deliveries: number;
      confirmed_deliveries: number;
      total_units_delivered: number;
    }>('/api/volunteer/stats'),

  // Notifications
  notifications: () =>
    request<PaginatedResult<AppNotification> & { unread_count: number }>('/api/notifications'),
  markNotificationRead: (id: string) =>
    request<{ notification: AppNotification }>(`/api/notifications/${id}/read`, { method: 'POST' }),
  markAllNotificationsRead: () =>
    request<{ marked_read: number }>('/api/notifications/read-all', { method: 'POST' }),

  // Admin
  adminStats: () => request<PlatformAnalytics>('/api/admin/stats'),
  adminUsers: (params = '') => request<PaginatedResult<User>>(`/api/admin/users${params}`),
  adminUpdateUser: (userId: string, body: Record<string, unknown>) =>
    request<{ user: User }>(`/api/admin/users/${userId}`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    }),
  adminDonations: (params = '') => request<PaginatedResult<Donation>>(`/api/admin/donations${params}`),
  adminRequests: (params = '') =>
    request<PaginatedResult<ShelterRequest>>(`/api/admin/requests${params}`),
  adminDeliveries: (params = '') =>
    request<PaginatedResult<MatchRecord>>(`/api/admin/deliveries${params}`),
  adminAssignVolunteer: (matchId: string, volunteerId: string) =>
    request<{ assignment: VolunteerAssignment }>(`/api/admin/matches/${matchId}/assign`, {
      method: 'POST',
      body: JSON.stringify({ volunteer_id: volunteerId }),
    }),
  adminReports: () =>
    request<
      PlatformAnalytics & {
        audit_logs: AuditLog[];
        contact_messages: ContactMessage[];
        volunteer_performance: Array<{
          user_id: string;
          name: string;
          city: string;
          vehicle_type: string;
          total_assignments: number;
          completed_deliveries: number;
        }>;
      }
    >('/api/admin/reports'),
};
