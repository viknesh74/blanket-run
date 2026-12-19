export type UserRole = 'donor' | 'shelter' | 'volunteer' | 'admin';
export type AccountStatus = 'active' | 'suspended';
export type VerificationStatus = 'pending' | 'verified' | 'rejected';

export type ItemCategory =
  | 'Blankets'
  | 'Jackets'
  | 'Sweaters'
  | 'Winter clothing'
  | 'Other winter essentials';

export type ItemCondition = 'New' | 'Like New' | 'Gently Used' | 'Good';
export type UrgencyLevel = 'critical' | 'high' | 'medium' | 'low';

export type MatchStatus =
  | 'Pending'
  | 'Matched'
  | 'Pickup Assigned'
  | 'Collected'
  | 'In Transit'
  | 'Delivered'
  | 'Cancelled';

export interface User {
  user_id: string;
  email: string;
  name: string;
  role: UserRole;
  phone: string;
  address: string;
  city?: string;
  shelter_name?: string | null;
  registration_number?: string | null;
  verification_status?: VerificationStatus | null;
  vehicle_type?: string | null;
  availability?: string | null;
  account_status: AccountStatus;
  created_at: string;
  updated_at?: string;
}

export interface AssignmentSummary {
  assignment_id: string;
  volunteer_id?: string;
  match_id?: string;
  pickup_status: 'assigned' | 'collected' | 'cancelled';
  delivery_status: 'pending' | 'in_transit' | 'delivered' | 'confirmed' | 'cancelled';
  proof_image_url?: string | null;
  delivery_notes?: string | null;
  assigned_at?: string | null;
  collected_at?: string | null;
  delivered_at?: string | null;
  completed_at?: string | null;
}

export interface MatchRecord {
  match_id: string;
  donation_id: string;
  request_id: string;
  donor_id: string;
  shelter_id: string;
  volunteer_id?: string | null;
  category: ItemCategory;
  allocated_quantity: number;
  status: MatchStatus;
  shelter_confirmed: boolean;
  confirmed_at?: string | null;
  match_score?: number;
  created_at: string;
  updated_at?: string;
  shelter_name?: string;
  donor_name?: string;
  pickup_area?: string;
  delivery_area?: string;
  pickup_city?: string;
  delivery_city?: string;
  condition?: string;
  volunteer_name?: string | null;
  assignment?: AssignmentSummary | null;
}

export interface Donation {
  donation_id: string;
  donor_id: string;
  donor_name?: string;
  category: ItemCategory;
  quantity: number;
  available_quantity: number;
  condition: ItemCondition;
  pickup_location: string;
  pickup_city?: string;
  pickup_area?: string;
  notes?: string;
  image_url?: string | null;
  status: string;
  is_completed?: boolean;
  is_demo?: boolean;
  created_at: string;
  updated_at?: string;
  matches?: MatchRecord[];
}

export interface ShelterRequest {
  request_id: string;
  shelter_id: string;
  shelter_name?: string;
  shelter_verification_status?: VerificationStatus;
  category: ItemCategory;
  requested_quantity: number;
  remaining_quantity: number;
  urgency: UrgencyLevel;
  delivery_location?: string;
  delivery_city?: string;
  delivery_area?: string;
  contact_name?: string;
  contact_phone?: string;
  notes?: string;
  status: string;
  is_demo?: boolean;
  created_at: string;
  updated_at?: string;
}

export interface VolunteerAvailableTask {
  match_id: string;
  category: ItemCategory;
  allocated_quantity: number;
  status: MatchStatus;
  match_score: number;
  condition: string;
  pickup_area: string;
  delivery_area: string;
  shelter_name: string;
  urgency: UrgencyLevel;
  created_at: string;
}

export interface VolunteerAssignment extends AssignmentSummary {
  match?: MatchRecord | null;
  category?: ItemCategory;
  allocated_quantity?: number;
  match_status?: MatchStatus;
  shelter_confirmed?: boolean;
  pickup_details: {
    location?: string;
    area?: string;
    condition?: string;
    notes?: string;
    donor_name?: string;
    donor_phone?: string;
  };
  delivery_details: {
    shelter_name?: string;
    location?: string;
    area?: string;
    urgency?: UrgencyLevel;
    contact_name?: string;
    contact_phone?: string;
  };
}

export interface AppNotification {
  notification_id: string;
  user_id: string;
  title: string;
  message: string;
  event_type?: string;
  related_id?: string | null;
  read_status: boolean;
  created_at: string;
}

export interface AnalyticsSummary {
  total_donations: number;
  total_items_pledged: number;
  total_blankets_collected: number;
  total_jackets_collected: number;
  total_delivered_units: number;
  total_shelter_requests: number;
  fulfilled_requests: number;
  pending_requests: number;
  verified_shelters: number;
  pending_shelters: number;
  active_volunteers: number;
  total_donors: number;
  completed_deliveries: number;
  active_assignments: number;
}

export interface PlatformAnalytics {
  summary: AnalyticsSummary;
  category_distribution: Array<{ category: string; donated: number; requested: number }>;
  monthly_trends: Array<{ month: string; donated: number; delivered: number; requests: number }>;
  has_demo_data: boolean;
  recent_audit_logs?: AuditLog[];
}

export interface AuditLog {
  log_id: string;
  actor_id: string;
  actor_role: string;
  action: string;
  target_type: string;
  target_id: string;
  details: string;
  created_at: string;
}

export interface ContactMessage {
  message_id: string;
  name: string;
  email: string;
  subject: string;
  message: string;
  status: string;
  created_at: string;
}

export interface PaginatedResult<T> {
  items: T[];
  next_cursor: string | null;
  total: number;
}
