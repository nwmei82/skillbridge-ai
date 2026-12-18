<script setup lang="ts">
import { ref, computed } from "vue";
import { useRouter, useRoute, RouterLink } from "vue-router";
import { useAuthStore } from "../stores/auth";
import { Sparkles, Mail, Lock, ArrowRight } from "lucide-vue-next";
import axios from "axios";

const route = useRoute();

const registeredMessage = computed(() => {
  return route.query.registered === "true"
    ? "Account created successfully! Please sign in."
    : "";
});

const router = useRouter();
const authStore = useAuthStore();

const email = ref("");
const password = ref("");
const loading = ref(false);
const errorMessage = ref("");

function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      return detail.map((item) => item.msg).join(", ");
    }

    if (error.response?.status === 401) {
      return "Invalid email or password.";
    }

    if (!error.response) {
      return "Cannot connect to the server. Please try again.";
    }
  }

  return "Something went wrong. Please try again.";
}

async function handleLogin() {
  errorMessage.value = "";

  if (!email.value || !password.value) {
    errorMessage.value = "Please enter your email and password.";
    return;
  }

  loading.value = true;

  try {
    await authStore.login(email.value, password.value);
    await router.push("/dashboard");
  } catch (error: unknown) {
    errorMessage.value = getErrorMessage(error);
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <main
    class="flex min-h-screen items-center justify-center bg-warm-linen px-4 py-10"
  >
    <section
      class="w-full max-w-md rounded-3xl border border-sandstone bg-white p-8 shadow-sm sm:p-10"
    >
      <div class="mb-8 text-center">
        <div
          class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-terracotta text-white"
        >
          <Sparkles :size="28" />
        </div>

        <h1 class="text-3xl font-bold text-espresso">Welcome Back</h1>

        <p class="mt-2 text-sm text-warm-taupe">
          Sign in to continue your career journey.
        </p>
      </div>
      <div
        v-if="registeredMessage"
        role="status"
        class="mb-5 rounded-xl border border-sage/30 bg-sage/10 p-3 text-sm text-sage"
      >
        {{ registeredMessage }}
      </div>

      <form class="space-y-5" @submit.prevent="handleLogin">
        <div>
          <label for="email" class="mb-2 block text-sm font-bold text-espresso">
            Email Address
          </label>

          <div class="relative">
            <Mail
              class="absolute left-4 top-1/2 -translate-y-1/2 text-warm-taupe"
              :size="18"
            />

            <input
              id="email"
              v-model.trim="email"
              type="email"
              autocomplete="email"
              placeholder="you@example.com"
              required
              class="w-full rounded-xl border border-sandstone bg-white py-3 pl-11 pr-4 text-sm outline-none transition focus:border-terracotta focus:ring-2 focus:ring-terracotta/15"
            />
          </div>
        </div>

        <div>
          <label
            for="password"
            class="mb-2 block text-sm font-bold text-espresso"
          >
            Password
          </label>

          <div class="relative">
            <Lock
              class="absolute left-4 top-1/2 -translate-y-1/2 text-warm-taupe"
              :size="18"
            />

            <input
              id="password"
              v-model="password"
              type="password"
              autocomplete="current-password"
              placeholder="Enter your password"
              required
              class="w-full rounded-xl border border-sandstone bg-white py-3 pl-11 pr-4 text-sm outline-none transition focus:border-terracotta focus:ring-2 focus:ring-terracotta/15"
            />
          </div>
        </div>

        <div
          v-if="errorMessage"
          role="alert"
          class="rounded-xl border border-clay-rose/30 bg-clay-rose/10 p-3 text-sm text-clay-rose"
        >
          {{ errorMessage }}
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="flex w-full items-center justify-center gap-2 rounded-xl bg-terracotta py-3 font-bold text-white transition hover:bg-sienna disabled:cursor-not-allowed disabled:opacity-60"
        >
          {{ loading ? "Signing in..." : "Sign In" }}
          <ArrowRight v-if="!loading" :size="18" />
        </button>
      </form>

      <p class="mt-8 text-center text-sm text-warm-taupe">
        Don't have an account?
        <RouterLink
          to="/register"
          class="font-bold text-terracotta hover:text-sienna"
        >
          Create account
        </RouterLink>
      </p>

      <p
        class="mt-8 border-t border-sandstone pt-5 text-center text-xs text-warm-taupe"
      >
        SkillBridge AI · Your AI Career Companion
      </p>
    </section>
  </main>
</template>
