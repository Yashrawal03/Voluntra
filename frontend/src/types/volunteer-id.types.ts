/**
 * Digital Volunteer ID Card Type Definitions.
 */

export interface VolunteerIDCardData {
  volunteer_id: string;
  volunteer_card_id?: string;
  full_name: string;
  volunteer_name?: string;
  profile_photo?: string | null;
  email: string;
  phone?: string | null;
  role: string;
  status: string;
  member_since: string;
  badge: "Bronze" | "Silver" | "Gold" | "Platinum";
  qr_code_url: string;
}

export interface PublicVolunteerVerificationData {
  volunteer_id: string;
  full_name: string;
  profile_photo?: string | null;
  role: string;
  status: string;
  member_since: string;
  badge: "Bronze" | "Silver" | "Gold" | "Platinum";
}
