import React from "react";
import {
  LayoutDashboard,
  Calendar,
  FileCheck2,
  Award,
  QrCode,
  Bot,
  Bell,
  User,
  Settings,
  BarChart3,
  Users,
  Building2,
  UserCheck,
  FileText,
  ShieldAlert,
  Sparkles,
} from "lucide-react";

import { ROUTES } from "./routes";

export interface NavItem {
  title: string;
  href: string;
  icon: React.ElementType;
  badge?: string;
}

export const VOLUNTEER_NAV_ITEMS: NavItem[] = [
  { title: "Dashboard", href: ROUTES.VOLUNTEER.DASHBOARD, icon: LayoutDashboard },
  { title: "Browse Events", href: ROUTES.VOLUNTEER.EVENTS, icon: Calendar },
  { title: "My Applications", href: ROUTES.VOLUNTEER.APPLICATIONS, icon: FileCheck2 },
  { title: "Certificates", href: ROUTES.VOLUNTEER.CERTIFICATES, icon: Award },
  { title: "Digital ID Card", href: ROUTES.VOLUNTEER.ID_CARD, icon: QrCode, badge: "QR" },
  { title: "AI Assistant", href: ROUTES.VOLUNTEER.AI_ASSISTANT, icon: Bot, badge: "AI" },
  { title: "Notifications", href: ROUTES.VOLUNTEER.NOTIFICATIONS, icon: Bell },
  { title: "Profile", href: ROUTES.VOLUNTEER.PROFILE, icon: User },
  { title: "Settings", href: ROUTES.VOLUNTEER.SETTINGS, icon: Settings },
];

export const ORGANIZER_NAV_ITEMS: NavItem[] = [
  { title: "Dashboard", href: ROUTES.ORGANIZER.DASHBOARD, icon: LayoutDashboard },
  { title: "Managed Events", href: ROUTES.ORGANIZER.EVENTS, icon: Calendar },
  { title: "Applications", href: "/organizer/applications", icon: FileCheck2 },
  { title: "Analytics", href: ROUTES.ORGANIZER.ANALYTICS, icon: BarChart3 },
  { title: "AI Studio", href: ROUTES.ORGANIZER.AI_ASSISTANT, icon: Bot, badge: "AI" },
  { title: "Notifications", href: ROUTES.ORGANIZER.NOTIFICATIONS, icon: Bell },
  { title: "Organization Profile", href: ROUTES.ORGANIZER.PROFILE, icon: Building2 },
  { title: "Settings", href: ROUTES.ORGANIZER.SETTINGS, icon: Settings },
];

export const ADMIN_NAV_ITEMS: NavItem[] = [
  { title: "Master Dashboard", href: ROUTES.ADMIN.DASHBOARD, icon: LayoutDashboard },
  { title: "All Users", href: ROUTES.ADMIN.USERS, icon: Users },
  { title: "Organizers", href: ROUTES.ADMIN.ORGANIZERS, icon: Building2 },
  { title: "Volunteers", href: ROUTES.ADMIN.VOLUNTEERS, icon: UserCheck },
  { title: "Events Moderation", href: ROUTES.ADMIN.EVENTS, icon: Calendar },
  { title: "Applications", href: ROUTES.ADMIN.APPLICATIONS, icon: FileCheck2 },
  { title: "Reports & Data", href: ROUTES.ADMIN.REPORTS, icon: FileText },
  { title: "Audit Logs", href: ROUTES.ADMIN.AUDIT_LOGS, icon: ShieldAlert },
  { title: "AI Insights Engine", href: ROUTES.ADMIN.AI_INSIGHTS, icon: Sparkles, badge: "PRO" },
  { title: "System Settings", href: ROUTES.ADMIN.SETTINGS, icon: Settings },
];
