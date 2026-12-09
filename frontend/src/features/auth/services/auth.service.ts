/**
 * Authentication API Service Integration.
 */

import { API_ENDPOINTS } from "@/config/constants";
import { apiClient } from "@/lib/axios";
import { useAuthStore } from "@/stores/use-auth-store";
import { StandardResponse } from "@/types/api.types";
import { UserSession } from "@/types/user.types";
import {
  AdminLoginFormData,
  LoginFormData,
  RegisterFormData,
} from "../schemas/auth.schemas";

export interface TokenResponseData {
  access_token: string;
  refresh_token: string;
  expires_in: number;
}

export const authService = {
  /**
   * Login volunteer or organizer user.
   */
  async login(payload: LoginFormData): Promise<UserSession> {
    const res = await apiClient.post<StandardResponse<TokenResponseData>>(
      API_ENDPOINTS.AUTH.LOGIN,
      payload
    );

    const { access_token, refresh_token } = res.data.data;

    // Fetch user profile using the new access token
    const userRes = await apiClient.get<StandardResponse<UserSession>>(
      API_ENDPOINTS.AUTH.ME,
      {
        headers: { Authorization: `Bearer ${access_token}` },
      }
    );

    const user = userRes.data.data;
    useAuthStore.getState().setAuth(user, access_token, refresh_token);
    return user;
  },

  /**
   * Dedicated Admin Login.
   */
  async adminLogin(payload: AdminLoginFormData): Promise<UserSession> {
    const res = await apiClient.post<StandardResponse<TokenResponseData>>(
      API_ENDPOINTS.ADMIN.LOGIN,
      payload
    );

    const { access_token, refresh_token } = res.data.data;

    // Fetch profile
    const userRes = await apiClient.get<StandardResponse<UserSession>>(
      API_ENDPOINTS.AUTH.ME,
      {
        headers: { Authorization: `Bearer ${access_token}` },
      }
    );

    const user = userRes.data.data;
    useAuthStore.getState().setAuth(user, access_token, refresh_token);
    return user;
  },

  /**
   * Register new user (Volunteer or Organizer).
   */
  async register(payload: RegisterFormData): Promise<UserSession> {
    const registerPayload = { ...payload };
    delete (registerPayload as Partial<RegisterFormData>).confirm_password;
    const res = await apiClient.post<StandardResponse<UserSession>>(
      API_ENDPOINTS.AUTH.REGISTER,
      registerPayload
    );
    return res.data.data;
  },

  /**
   * Fetch currently authenticated user.
   */
  async getCurrentUser(): Promise<UserSession> {
    const res = await apiClient.get<StandardResponse<UserSession>>(
      API_ENDPOINTS.AUTH.ME
    );
    useAuthStore.getState().updateUser(res.data.data);
    return res.data.data;
  },

  /**
   * Verify email address using verification token.
   */
  async verifyEmail(token: string): Promise<void> {
    await apiClient.post("/auth/verify-email", { token });
  },

  /**
   * Resend email verification link.
   */
  async resendVerificationEmail(email: string): Promise<void> {
    await apiClient.post("/auth/resend-verification", { email });
  },

  /**
   * Request password reset email.
   */
  async forgotPassword(email: string): Promise<void> {
    // Standard endpoint call
    await apiClient.post("/auth/forgot-password", { email });
  },

  /**
   * Reset password with token.
   */
  async resetPassword(token: string, password: string): Promise<void> {
    await apiClient.post("/auth/reset-password", { token, password });
  },

  /**
   * Logout user.
   */
  logout(): void {
    useAuthStore.getState().clearAuth();
    if (typeof window !== "undefined") {
      window.location.href = "/login";
    }
  },
};
