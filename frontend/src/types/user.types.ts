/**
 * User and Profile Type Definitions.
 */

export type UserRole = "volunteer" | "organizer" | "admin";

export interface UserSession {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_verified: boolean;
  is_active: boolean;
  profile_image_url?: string | null;
  phone?: string | null;
  trust_score?: number;
  volunteer_card_id?: string | null;
  created_at?: string;
  bio?: string | null;
  skills?: string[] | null;
}

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  phone?: string | null;
  role: UserRole;
  is_active: boolean;
  is_verified: boolean;
  is_suspended?: boolean;
  trust_score: number;
  bio?: string | null;
  skills?: string[] | null;
  profile_image_url?: string | null;
  volunteer_card_id?: string | null;
  created_at: string;
  last_login?: string | null;
}

export interface UserUpdatePayload {
  full_name?: string;
  phone?: string;
  bio?: string;
  skills?: string[];
  profile_image_url?: string;
}
