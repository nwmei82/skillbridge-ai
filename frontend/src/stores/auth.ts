import { defineStore } from "pinia";
import { ref } from "vue";

import { loginUser, registerUser, getCurrentUser } from "../services/auth";

import type {
  RegisterRequest,
  RegisterResponse,
  UserResponse,
} from "../types/auth";

// ตรวจสอบว่า JWT หมดอายุหรือยัง
function isTokenExpired(token: string): boolean {
  try {
    const payload = token.split(".")[1];

    if (!payload) return true;

    const decoded = JSON.parse(
      atob(payload.replace(/-/g, "+").replace(/_/g, "/")),
    );

    if (!decoded.exp) return true;

    return decoded.exp * 1000 <= Date.now();
  } catch {
    return true;
  }
}

// โหลดข้อมูล User จาก LocalStorage
function getSavedUser(): UserResponse | null {
  try {
    const savedUser = localStorage.getItem("user");

    return savedUser ? JSON.parse(savedUser) : null;
  } catch {
    return null;
  }
}

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(localStorage.getItem("access_token"));

  const user = ref<UserResponse | null>(getSavedUser());

  const isAuthenticated = ref(false);

  // ตรวจสอบ Token
  function syncAuthState(): boolean {
    const savedToken = localStorage.getItem("access_token");

    if (!savedToken || isTokenExpired(savedToken)) {
      logout();
      return false;
    }

    token.value = savedToken;
    isAuthenticated.value = true;

    return true;
  }

  // ดึงข้อมูล User ปัจจุบันจาก Backend
  async function fetchUser() {
    if (!token.value) {
      user.value = null;
      return;
    }

    const currentUser = await getCurrentUser(token.value);

    user.value = currentUser;

    localStorage.setItem("user", JSON.stringify(currentUser));
  }

  // ใช้ตอนเริ่มต้น Application / Refresh หน้าเว็บ
  async function initializeAuth(): Promise<boolean> {
    if (!syncAuthState()) {
      return false;
    }

    try {
      await fetchUser();
      return true;
    } catch {
      logout();
      return false;
    }
  }

  // Login
  async function login(email: string, password: string) {
    const response = await loginUser({
      username: email,
      password,
    });

    token.value = response.access_token;

    localStorage.setItem("access_token", response.access_token);

    if (!syncAuthState()) {
      throw new Error("Invalid or expired access token.");
    }

    try {
      await fetchUser();
    } catch (error) {
      logout();
      throw error;
    }

    return response;
  }

  // Register
  async function register(data: RegisterRequest) {
    const response: RegisterResponse = await registerUser(data);

    return response;
  }

  // Logout
  function logout() {
    token.value = null;
    user.value = null;
    isAuthenticated.value = false;

    localStorage.removeItem("access_token");
    localStorage.removeItem("user");
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    register,
    logout,
    syncAuthState,
    fetchUser,
    initializeAuth,
  };
});
