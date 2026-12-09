/**
 * Dashboard and Admin Analytics Type Definitions.
 */

export interface OverviewStats {
  total_users: number;
  total_volunteers: number;
  total_organizers: number;
  total_admins: number;
  total_events: number;
  upcoming_events: number;
  ongoing_events: number;
  completed_events: number;
  cancelled_events: number;
  active_events: number;
  published_events: number;
  draft_events: number;
  total_applications: number;
  pending_applications: number;
  accepted_applications: number;
  rejected_applications: number;
  total_certificates_issued: number;
  total_notifications_sent: number;
}

export interface ActivityItem {
  id: string;
  admin_id?: string;
  action: string;
  detail?: Record<string, unknown> | null;
  created_at: string;
}
