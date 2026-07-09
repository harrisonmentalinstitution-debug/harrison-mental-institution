export interface Role {
  id: number;
  name: string;
  description: string;
}

export interface TherapistProfile {
  id: number;
  title: string;
  specialties: string[];
  languages: string[];
  years_experience: number;
  accepting_new_patients: boolean;
  session_fee: number;
  rating: number;
  review_count: number;
  headline: string;
  about: string;
}

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  phone?: string | null;
  avatar_url?: string | null;
  bio?: string | null;
  timezone: string;
  is_active: boolean;
  is_email_verified: boolean;
  is_2fa_enabled: boolean;
  marketing_opt_in: boolean;
  last_login_at?: string | null;
  created_at: string;
  roles: Role[];
  therapist_profile?: TherapistProfile | null;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface Service {
  id: number;
  slug: string;
  name: string;
  short_description: string;
  description: string;
  icon: string;
  category: string;
  hero_image_url?: string | null;
  base_price: number;
  is_active: boolean;
  approaches: string[];
  symptoms: string[];
}

export interface AssessmentTemplate {
  id: number;
  slug: string;
  title: string;
  subtitle: string;
  description: string;
  category: string;
  estimated_minutes: number;
  is_active: boolean;
  question_count: number;
  disclaimer?: string;
  questions?: AssessmentQuestion[];
}

export interface AssessmentQuestion {
  id: number;
  order: number;
  text: string;
  dimension?: string | null;
}

export type AssessmentStatus =
  | "in_progress"
  | "submitted"
  | "under_review"
  | "info_requested"
  | "approved"
  | "rejected";

export interface PatientSubmission {
  id: number;
  template_id: number;
  status: AssessmentStatus;
  progress: number;
  submitted_at?: string | null;
  released_at?: string | null;
  released_report?: string | null;
  recommend_appointment: boolean;
  disclaimer: string;
}

export interface ReviewerSubmission extends PatientSubmission {
  patient_id: number;
  answers: Record<string, number>;
  raw_score?: number | null;
  normalized_score?: number | null;
  severity?: string | null;
  dimension_scores: Record<string, number>;
  priority_flag: boolean;
  reviewer_id?: number | null;
  reviews: ReviewAction[];
}

export interface ReviewAction {
  id: number;
  reviewer_id?: number | null;
  decision: string;
  patient_note?: string | null;
  internal_note?: string | null;
  created_at: string;
}

export interface Appointment {
  id: number;
  patient_id: number;
  therapist_id: number;
  service_id?: number | null;
  appointment_type: "in_person" | "online" | "home_visit";
  status: string;
  scheduled_start: string;
  scheduled_end: string;
  timezone: string;
  reason: string;
  location?: string | null;
  video_room_url?: string | null;
  price: number;
  is_paid: boolean;
  created_at: string;
  patient?: Partial<User> | null;
  therapist?: Partial<User> | null;
}

export interface BlogPost {
  id: number;
  slug: string;
  title: string;
  excerpt: string;
  content: string;
  cover_image_url?: string | null;
  status: string;
  is_featured: boolean;
  tags: string[];
  reading_minutes: number;
  view_count: number;
  published_at?: string | null;
  created_at: string;
}

export interface NotificationItem {
  id: number;
  type: string;
  channel: string;
  title: string;
  body: string;
  link?: string | null;
  is_read: boolean;
  created_at: string;
}

export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface DashboardOverview {
  cards: { label: string; value: number; delta_pct?: number | null; unit?: string }[];
  appointments_trend: { label: string; value: number }[];
  assessments_by_type: { label: string; value: number }[];
  revenue_trend: { label: string; value: number }[];
  service_popularity: { label: string; value: number }[];
  therapist_utilization: { label: string; value: number }[];
}
