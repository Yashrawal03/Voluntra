/**
 * Organizer Portal API Integration Service.
 */

import { apiClient } from "@/lib/axios";
import { StandardResponse, PaginatedResponse } from "@/types/api.types";
import { EventItem, EventCreatePayload, EventUpdatePayload } from "@/types/event.types";
import { ApplicationItem } from "@/types/application.types";
import { NotificationItem } from "@/types/notification.types";
import { UserProfile, UserUpdatePayload } from "@/types/user.types";

export interface AIDescriptionResponse {
  description: string;
}

export interface AIEmailResponse {
  subject: string;
  body: string;
}

export interface AIDashboardInsightsResponse {
  insights: string[];
  recommendations: string[];
}

export const organizerService = {
  /**
   * Create a new event.
   */
  async createEvent(payload: EventCreatePayload): Promise<EventItem> {
    const res = await apiClient.post<StandardResponse<EventItem>>("/events/", payload);
    return res.data.data;
  },

  /**
   * Update an existing event.
   */
  async updateEvent(id: string, payload: EventUpdatePayload): Promise<EventItem> {
    const res = await apiClient.patch<StandardResponse<EventItem>>(`/events/${id}`, payload);
    return res.data.data;
  },

  /**
   * Delete an event.
   */
  async deleteEvent(id: string): Promise<void> {
    await apiClient.delete(`/events/${id}`);
  },

  /**
   * Fetch organizer's managed events.
   */
  async getMyEvents(params?: {
    page?: number;
    page_size?: number;
    search?: string;
    status?: string;
  }): Promise<PaginatedResponse<EventItem>> {
    const res = await apiClient.get<PaginatedResponse<EventItem>>("/events/", { params });
    return res.data;
  },

  /**
   * Fetch single event details.
   */
  async getEventById(id: string): Promise<EventItem> {
    const res = await apiClient.get<StandardResponse<EventItem>>(`/events/${id}`);
    return res.data.data;
  },

  /**
   * Fetch applications for a specific event.
   */
  async getEventApplications(eventId: string): Promise<ApplicationItem[]> {
    const res = await apiClient.get<StandardResponse<ApplicationItem[]>>(`/applications/event/${eventId}`);
    return res.data.data;
  },

  /**
   * Update application status (accepted / rejected / completed / cancelled).
   */
  async updateApplicationStatus(
    applicationId: string,
    status: "accepted" | "rejected" | "completed" | "cancelled"
  ): Promise<ApplicationItem> {
    const res = await apiClient.patch<StandardResponse<ApplicationItem>>(
      `/applications/${applicationId}/status`,
      { status }
    );
    return res.data.data;
  },

  /**
   * Generate AI event description.
   */
  async generateAIDescription(payload: { title: string; category: string; keywords?: string[] }): Promise<AIDescriptionResponse> {
    const res = await apiClient.post<StandardResponse<AIDescriptionResponse>>("/ai/event-description", payload);
    return res.data.data;
  },

  /**
   * Generate AI Email Draft.
   */
  async generateAIEmail(payload: {
    email_type: string;
    recipient_name: string;
    event_title: string;
    custom_notes?: string;
  }): Promise<AIEmailResponse> {
    const res = await apiClient.post<StandardResponse<AIEmailResponse>>("/ai/email-generator", payload);
    return res.data.data;
  },

  /**
   * Fetch AI Dashboard Insights for Organizer.
   */
  async getAIDashboardInsights(): Promise<AIDashboardInsightsResponse> {
    const res = await apiClient.get<StandardResponse<AIDashboardInsightsResponse>>("/ai/dashboard-insights");
    return res.data.data;
  },

  /**
   * Send message to AI Assistant.
   */
  async sendAIChat(message: string): Promise<{ reply: string }> {
    const res = await apiClient.post<StandardResponse<{ reply: string }>>("/ai/chat", { message });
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

  /**
   * Update organization profile.
   */
  async updateProfile(payload: UserUpdatePayload): Promise<UserProfile> {
    const res = await apiClient.patch<StandardResponse<UserProfile>>("/users/me", payload);
    return res.data.data;
  },
};
