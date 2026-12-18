import { defineStore } from "pinia";
import { ref } from "vue";

import { loginUser, registerUser } from "../services/auth";

import type { RegisterRequest, RegisterResponse } from "../types/auth";

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(localStorage.getItem("access_token"));

  const user = ref<RegisterResponse | null>(null);

  const isAuthenticated = ref(!!token.value);

  async function login(email: string, password: string) {
    const response = await loginUser({
      username: email,
      password,
    });

    token.value = response.access_token;
    isAuthenticated.value = true;

    localStorage.setItem("access_token", response.access_token);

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
  };
});
