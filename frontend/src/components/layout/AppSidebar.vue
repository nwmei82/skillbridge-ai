<script setup lang="ts">
import { computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  LayoutDashboard,
  BriefcaseBusiness,
  ChartNoAxesCombined,
  Target,
  BookOpen,
  Sparkles,
} from "lucide-vue-next";

import { useAuthStore } from "../../stores/auth";

const route = useRoute();
const router = useRouter();

const authStore = useAuthStore();

const menuItems = [
  {
    label: "Dashboard",
    path: "/dashboard",
    icon: LayoutDashboard,
  },
  {
    label: "Workspace",
    path: "/workspace",
    icon: BriefcaseBusiness,
  },
  {
    label: "Matching",
    path: "/matching",
    icon: ChartNoAxesCombined,
  },
  {
    label: "Skill Gap",
    path: "/skill-gap",
    icon: Target,
  },
  {
    label: "Learning Roadmap",
    path: "/roadmap",
    icon: BookOpen,
  },
];
const userName = computed(() => {
  return authStore.user?.full_name || "User";
});

const userInitial = computed(() => {
  return userName.value.trim().charAt(0).toUpperCase() || "U";
});
function navigateTo(path: string) {
  router.push(path);
}
</script>

<template>
  <aside
    class="sticky top-0 flex min-h-screen w-64 shrink-0 flex-col self-start border-r border-sandstone bg-white"
  >
    <!-- Brand -->
    <div class="flex h-20 items-center gap-3 border-b border-sandstone px-6">
      <div
        class="flex h-10 w-10 items-center justify-center rounded-xl bg-terracotta text-white"
      >
        <Sparkles :size="22" />
      </div>

      <div>
        <h1 class="text-lg font-bold text-espresso">SkillBridge</h1>
        <p class="text-xs text-warm-taupe">AI Career Companion</p>
      </div>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 space-y-2 px-4 py-6">
      <p
        class="mb-4 px-3 text-xs font-bold uppercase tracking-wider text-warm-taupe"
      >
        Workspace
      </p>

      <button
        v-for="item in menuItems"
        :key="item.path"
        @click="navigateTo(item.path)"
        class="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm transition"
        :class="
          route.path === item.path
            ? 'bg-terracotta text-white'
            : 'text-warm-taupe hover:bg-warm-linen hover:text-espresso'
        "
      >
        <component :is="item.icon" :size="19" />
        <span>{{ item.label }}</span>
      </button>
    </nav>

    <!-- Footer -->
    <div class="border-t border-sandstone p-4">
      <div class="flex items-center gap-3 rounded-xl bg-warm-linen p-3">
        <div
          class="flex h-9 w-9 items-center justify-center rounded-full bg-sandstone font-bold text-espresso"
        >
          {{ userInitial }}
        </div>

        <div class="min-w-0 flex-1">
          <p class="truncate text-sm font-bold text-espresso">
            {{ userName }}
          </p>
        </div>
      </div>
    </div>
  </aside>
</template>
