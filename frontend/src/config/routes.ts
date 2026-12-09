/**
 * Application Route Hierarchy Constants.
 * Centralizes all frontend navigation paths to prevent hardcoded URL bugs.
 */

export const ROUTES = {
  PUBLIC: {
    HOME: "/",
    ABOUT: "/about",
    FEATURES: "/features",
    CONTACT: "/contact",
    FAQ: "/faq",
    PRIVACY: "/privacy",
    TERMS: "/terms",
    VERIFY: (id: string) => `/verify/${id}`,
  },
  AUTH: {
    LOGIN: "/login",
    REGISTER: "/register",
    FORGOT_PASSWORD: "/forgot-password",
    RESET_PASSWORD: "/reset-password",
  },
  VOLUNTEER: {
    DASHBOARD: "/dashboard",
    EVENTS: "/events",
    EVENT_DETAILS: (slug: string) => `/events/${slug}`,
    APPLICATIONS: "/applications",
    CERTIFICATES: "/certificates",
    ID_CARD: "/id-card",
    NOTIFICATIONS: "/notifications",
    PROFILE: "/profile",
    SETTINGS: "/settings",
    AI_ASSISTANT: "/ai-assistant",
  },
  ORGANIZER: {
    DASHBOARD: "/organizer/dashboard",
    EVENTS: "/organizer/events",
    CREATE_EVENT: "/organizer/events/create",
    EDIT_EVENT: (id: string) => `/organizer/events/${id}/edit`,
    EVENT_APPLICATIONS: (id: string) => `/organizer/events/${id}/applications`,
    ANALYTICS: "/organizer/analytics",
    NOTIFICATIONS: "/organizer/notifications",
    PROFILE: "/organizer/profile",
    SETTINGS: "/organizer/settings",
    AI_ASSISTANT: "/organizer/ai-assistant",
  },
  ADMIN: {
    LOGIN: "/admin/login",
    DASHBOARD: "/admin/dashboard",
    USERS: "/admin/users",
    ORGANIZERS: "/admin/organizers",
    VOLUNTEERS: "/admin/volunteers",
    EVENTS: "/admin/events",
    APPLICATIONS: "/admin/applications",
    REPORTS: "/admin/reports",
    AUDIT_LOGS: "/admin/audit-logs",
    AI_INSIGHTS: "/admin/ai-insights",
    SETTINGS: "/admin/settings",
  },
} as const;
