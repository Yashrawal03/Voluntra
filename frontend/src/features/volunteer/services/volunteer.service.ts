/**
 * Volunteer API Integration Service.
 */

import { apiClient } from "@/lib/axios";
import { StandardResponse, PaginatedResponse } from "@/types/api.types";
import { EventItem } from "@/types/event.types";
import { ApplicationItem, ApplicationCreatePayload } from "@/types/application.types";
import { CertificateItem } from "@/types/certificate.types";
import { NotificationItem } from "@/types/notification.types";
import { VolunteerIDCardData } from "@/types/volunteer-id.types";
import { UserProfile, UserUpdatePayload } from "@/types/user.types";

export const volunteerService = {
  /**
   * Fetch events list with search, category, and status filter.
   */
  async getEvents(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    category?: string;
    status?: string;
  }): Promise<PaginatedResponse<EventItem>> {
    const res = await apiClient.get<PaginatedResponse<EventItem>>("/events/", { params });
    return res.data;
  },

  /**
   * Fetch single event details by ID or Slug.
   */
  async getEventById(idOrSlug: string): Promise<EventItem> {
    const res = await apiClient.get<StandardResponse<EventItem>>(`/events/${idOrSlug}`);
    return res.data.data;
  },

  /**
   * Apply for an event role.
   */
  async applyToEvent(payload: ApplicationCreatePayload): Promise<ApplicationItem> {
    const res = await apiClient.post<StandardResponse<ApplicationItem>>("/applications", payload);
    return res.data.data;
  },

  /**
   * Fetch volunteer's applications history.
   */
  async getMyApplications(): Promise<ApplicationItem[]> {
    const res = await apiClient.get<StandardResponse<ApplicationItem[]>>("/applications/my");
    return res.data.data;
  },

  /**
   * Withdraw/Cancel an application.
   */
  async cancelApplication(applicationId: string): Promise<ApplicationItem> {
    const res = await apiClient.patch<StandardResponse<ApplicationItem>>(
      `/applications/${applicationId}/status`,
      { status: "cancelled" }
    );
    return res.data.data;
  },

  /**
   * Fetch volunteer's certificates.
   */
  async getMyCertificates(): Promise<CertificateItem[]> {
    const res = await apiClient.get<StandardResponse<CertificateItem[]>>("/certificates/my");
    return res.data.data;
  },

  /**
   * Fetch Digital Volunteer ID Card.
   */
  async getVolunteerIDCard(): Promise<VolunteerIDCardData> {
    const res = await apiClient.get<StandardResponse<VolunteerIDCardData>>("/volunteer/id-card");
    return res.data.data;
  },

  /**
   * Fetch notifications.
   */
  async getNotifications(params?: { page?: number; page_size?: number }): Promise<PaginatedResponse<NotificationItem>> {
    const res = await apiClient.get<PaginatedResponse<NotificationItem>>("/notifications", { params });
    return res.data;
  },

  /**
   * Mark all notifications as read.
   */
  async markAllNotificationsRead(): Promise<void> {
    await apiClient.patch("/notifications/read-all");
  },

  /**
   * Update user profile.
   */
  async updateProfile(payload: UserUpdatePayload): Promise<UserProfile> {
    const res = await apiClient.patch<StandardResponse<UserProfile>>("/users/me", payload);
    return res.data.data;
  },

  /**
   * AI Chat Assistant.
   */
  async sendAIChat(message: string): Promise<{ reply: string }> {
    const res = await apiClient.post<StandardResponse<{ reply: string }>>("/ai/chat", { message });
    return res.data.data;
  },

  /**
   * AI Event Recommendations.
   */
  async getAIEventRecommendations(): Promise<EventItem[]> {
    const res = await apiClient.post<StandardResponse<{ recommendations: EventItem[] } | EventItem[]>>(
      "/ai/event-recommendations"
    );
    const data = res.data.data;
    return Array.isArray(data) ? data : data?.recommendations || [];
  },
};
