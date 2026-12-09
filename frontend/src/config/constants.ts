/**
 * Application Constants.
 */

export const ROLES = {
  VOLUNTEER: "volunteer",
  ORGANIZER: "organizer",
  ADMIN: "admin",
} as const;

export const STORAGE_KEYS = {
  AUTH_SESSION: "voluntra-auth-session",
  THEME: "voluntra-theme",
  SIDEBAR_STATE: "voluntra-sidebar-collapsed",
} as const;

export const API_ENDPOINTS = {
  AUTH: {
    LOGIN: "/auth/login",
    REGISTER: "/auth/register",
    REFRESH: "/auth/refresh",
    ME: "/auth/me",
    VERIFY_EMAIL: "/auth/verify-email",
    GOOGLE: "/auth/google",
  },
  ADMIN: {
    LOGIN: "/admin/login",
    STATS: "/admin/dashboard/stats",
    USERS: "/admin/users",
    ORGANIZERS: "/admin/organizers",
    VOLUNTEERS: "/admin/volunteers",
    EVENTS: "/admin/events",
    REPORTS: "/admin/reports",
    AUDIT_LOGS: "/admin/dashboard/activity-feed",
  },
  EVENTS: {
    LIST: "/events",
    DETAIL: (idOrSlug: string) => `/events/${idOrSlug}`,
    CREATE: "/events",
    UPDATE: (id: string) => `/events/${id}`,
    DELETE: (id: string) => `/events/${id}`,
  },
  APPLICATIONS: {
    LIST: "/applications",
    CREATE: "/applications",
    UPDATE_STATUS: (id: string) => `/applications/${id}/status`,
  },
  CERTIFICATES: {
    MY: "/certificates/my",
    ISSUE: "/certificates/issue",
    VERIFY: (certNum: string) => `/certificates/verify/${certNum}`,
  },
  VOLUNTEER_ID: {
    MY_CARD: "/volunteer/id-card",
    ADMIN_CARD: (id: string) => `/admin/volunteers/${id}/id-card`,
    PUBLIC_VERIFY: (volunteerId: string) => `/verify/${volunteerId}`,
  },
  AI: {
    EVENT_DESCRIPTION: "/ai/event-description",
    VOLUNTEER_MATCHING: "/ai/volunteer-matching",
    RECOMMENDATIONS: "/ai/event-recommendations",
    EMAIL_GENERATOR: "/ai/email-generator",
    DASHBOARD_INSIGHTS: "/ai/dashboard-insights",
    CHAT: "/ai/chat",
  },
} as const;

export const PAGINATION_DEFAULTS = {
  PAGE: 1,
  PAGE_SIZE: 10,
  MAX_PAGE_SIZE: 50,
} as const;
