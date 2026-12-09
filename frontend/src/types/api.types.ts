/**
 * API Response Type Definitions.
 * Standardizes API data wrappers, pagination metadata, and error structures.
 */

export interface ApiErrorDetail {
  field?: string;
  message: string;
}

export interface ApiError {
  code: string;
  message: string;
  details?: ApiErrorDetail[] | null;
}

export interface StandardResponse<T> {
  success: boolean;
  message: string;
  data: T;
  meta?: Record<string, unknown> | null;
  error?: ApiError | null;
}

export interface PaginatedMeta {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_prev: boolean;
}

export interface PaginatedResponse<T> {
  success: boolean;
  data: T[];
  items?: T[];
  total_pages?: number;
  meta: PaginatedMeta;
  error?: ApiError | null;
}
