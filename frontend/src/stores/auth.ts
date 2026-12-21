import { defineStore } from "pinia";
import { ref } from "vue";

import { loginUser, registerUser } from "../services/auth";

import type { RegisterRequest, RegisterResponse } from "../types/auth";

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

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(localStorage.getItem("access_token"));

  const user = ref<RegisterResponse | null>(null);

  const isAuthenticated = ref(false);

  // ตรวจสอบ Token ทุกครั้งที่เรียกใช้งาน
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

  async function login(email: string, password: string) {
    const response = await loginUser({
      username: email,
      password,
    });

    token.value = response.access_token;

    localStorage.setItem("access_token", response.access_token);

    // ตรวจสอบ Token หลัง Login
    if (!syncAuthState()) {
      throw new Error("Invalid or expired access token.");
    }

    return response;
  }

  async function register(data: RegisterRequest) {
    const response = await registerUser(data);

    user.value = response;

    return response;
  }

  function logout() {
    token.value = null;
    user.value = null;
    isAuthenticated.value = false;

    localStorage.removeItem("access_token");
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    register,
    logout,
    syncAuthState,
  };
});
