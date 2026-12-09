/**
 * Event and EventRole Type Definitions.
 */

import { UserSession } from "./user.types";

export type EventStatus =
  | "draft"
  | "published"
  | "approved"
  | "rejected"
  | "cancelled"
  | "completed"
  | "archived";

export interface EventRoleItem {
  id: string;
  event_id: string;
  role_title: string;
  description?: string | null;
  required_skills?: string[] | null;
  slots_total: number;
  slots_filled: number;
}

export interface EventItem {
  id: string;
  title: string;
  slug: string;
  description: string;
  category: string;
  location_name: string;
  latitude?: number | null;
  longitude?: number | null;
  start_time: string;
  end_time: string;
  application_deadline: string;
  status: EventStatus;
  cover_image_url?: string | null;
  organizer_id: string;
  organizer?: UserSession | null;
  is_featured: boolean;
  skills_required?: string[] | null;
  roles?: EventRoleItem[];
  created_at: string;
  updated_at?: string;
}

export interface EventCreateRolePayload {
  role_title: string;
  description?: string;
  required_skills?: string[];
  slots_total: number;
}

export interface EventCreatePayload {
  title: string;
  description: string;
  category: string;
  location_name: string;
  latitude?: number;
  longitude?: number;
  start_time: string;
  end_time: string;
  application_deadline: string;
  cover_image_url?: string;
  roles: EventCreateRolePayload[];
}

export interface EventUpdatePayload {
  title?: string;
  description?: string;
  category?: string;
  location_name?: string;
  latitude?: number;
  longitude?: number;
  start_time?: string;
  end_time?: string;
  application_deadline?: string;
  cover_image_url?: string;
  status?: EventStatus;
}
