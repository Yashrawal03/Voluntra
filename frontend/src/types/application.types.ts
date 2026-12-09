/**
 * Application Type Definitions.
 */

import { EventItem, EventRoleItem } from "./event.types";
import { UserSession } from "./user.types";

export type ApplicationStatus =
  | "pending"
  | "accepted"
  | "rejected"
  | "completed"
  | "cancelled";

export interface ApplicationItem {
  id: string;
  volunteer_id: string;
  volunteer?: UserSession | null;
  event_id: string;
  event?: EventItem | null;
  role_id: string;
  role?: EventRoleItem | null;
  status: ApplicationStatus;
  motivation_statement?: string | null;
  rating?: number | null;
  feedback?: string | null;
  created_at: string;
}

export interface ApplicationCreatePayload {
  event_id: string;
  role_id: string;
  motivation_statement?: string;
}
