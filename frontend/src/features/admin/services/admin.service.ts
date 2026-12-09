/**
 * Enterprise Admin Portal API Integration Service.
 */

import { apiClient } from "@/lib/axios";
import { StandardResponse, PaginatedResponse } from "@/types/api.types";
import { UserProfile } from "@/types/user.types";
import { EventItem } from "@/types/event.types";
import { ApplicationItem } from "@/types/application.types";
import { NotificationItem } from "@/types/notification.types";

export interface AdminDashboardStats {
  total_users: number;
  total_volunteers: number;
  total_organizers: number;
  total_events: number;
  total_applications: number;
  total_certificates: number;
  active_events: number;
  pending_applications: number;
  average_trust_score: number;
}

export interface MonthlyGrowthItem {
  month: string;
  volunteers: number;
  events: number;
  applications: number;
  certificates: number;
}

export interface AuditLogItem {
  id: string;
  user_id: string;
  user_email: string;
  action: string;
  module: string;
  ip_address?: string;
  details?: string;
  created_at: string;
}

export const adminService = {
  /**
   * Fetch admin overview statistics.
   */
  async getDashboardStats(): Promise<AdminDashboardStats> {
    const res = await apiClient.get<StandardResponse<AdminDashboardStats>>("/admin/dashboard");
    return res.data.data;
  },

  /**
   * Fetch 12-month platform growth analytics.
   */
  async getGrowthAnalytics(): Promise<MonthlyGrowthItem[]> {
    const res = await apiClient.get<StandardResponse<MonthlyGrowthItem[]>>("/admin/dashboard/growth");
    return res.data.data;
  },

  /**
   * Fetch all users (volunteers, organizers, admins).
   */
  async getUsers(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    role?: string;
  }): Promise<PaginatedResponse<UserProfile>> {
    const res = await apiClient.get<PaginatedResponse<UserProfile>>("/admin/users", { params });
    return res.data;
  },

  /**
   * Fetch volunteers list.
   */
  async getVolunteers(params?: {
    page?: number;
    page_size?: number;
    search?: string;
  }): Promise<PaginatedResponse<UserProfile>> {
    const res = await apiClient.get<PaginatedResponse<UserProfile>>("/admin/volunteers", { params });
    return res.data;
  },

  /**
   * Fetch organizers list.
   */
  async getOrganizers(params?: {
    page?: number;
    page_size?: number;
    search?: string;
  }): Promise<PaginatedResponse<UserProfile>> {
    const res = await apiClient.get<PaginatedResponse<UserProfile>>("/admin/organizers", { params });
    return res.data;
  },

  /**
   * Fetch all platform events for moderation.
   */
  async getEvents(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
  }): Promise<PaginatedResponse<EventItem>> {
    const res = await apiClient.get<PaginatedResponse<EventItem>>("/admin/events", { params });
    return res.data;
  },

  /**
   * Fetch all platform applications.
   */
  async getApplications(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
  }): Promise<PaginatedResponse<ApplicationItem>> {
    const res = await apiClient.get<PaginatedResponse<ApplicationItem>>("/admin/applications", { params });
    return res.data;
  },

  /**
   * Fetch system audit logs.
   */
  async getAuditLogs(params?: {
    page?: number;
    page_size?: number;
    search?: string;
  }): Promise<PaginatedResponse<AuditLogItem>> {
    const res = await apiClient.get<PaginatedResponse<AuditLogItem>>("/admin/audit-logs", { params });
    return res.data;
  },

  /**
   * Toggle user suspension.
   */
  async toggleSuspendUser(userId: string): Promise<UserProfile> {
    const res = await apiClient.patch<StandardResponse<UserProfile>>(`/admin/users/${userId}/suspend`);
    return res.data.data;
  },

  /**
   * Delete user account.
   */
  async deleteUser(userId: string): Promise<void> {
    await apiClient.delete(`/admin/users/${userId}`);
  },

  /**
   * Fetch AI Insights for Admin.
   */
  async getAIInsights(): Promise<{ insights: string[]; recommendations: string[] }> {
    const res = await apiClient.get<StandardResponse<{ insights: string[]; recommendations: string[] }>>(
      "/ai/dashboard-insights"
    );
    return res.data.data;
  },

  /**
   * Fetch notifications.
   */
  async getNotifications(): Promise<PaginatedResponse<NotificationItem>> {
    const res = await apiClient.get<PaginatedResponse<NotificationItem>>("/notifications");
    return res.data;
  },

  /**
   * Mark all notifications read.
   */
  async markAllNotificationsRead(): Promise<void> {
    await apiClient.patch("/notifications/read-all");
  },
};
