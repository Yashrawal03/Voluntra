/**
 * Certificate Type Definitions.
 */

export interface CertificateItem {
  id: string;
  application_id: string;
  certificate_number: string;
  title: string;
  issued_at: string;
  verification_url?: string | null;
  event_title?: string | null;
  volunteer_name?: string | null;
}
