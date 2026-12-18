<script setup lang="ts">
import { computed } from "vue";
import { useRoute } from "vue-router";
import { Bell, ChevronRight } from "lucide-vue-next";

const route = useRoute();

const pageTitle = computed(() => {
  return (route.meta.title as string) || "Dashboard";
});
</script>

<template>
  <header
    class="flex h-20 items-center justify-between border-b border-sandstone bg-white px-8"
  >
    <div>
      <div class="mb-1 flex items-center gap-2 text-xs text-warm-taupe">
        <span>SkillBridge AI</span>
        <ChevronRight :size="14" />
        <span class="text-espresso">{{ pageTitle }}</span>
      </div>

      <h2 class="text-xl font-bold text-espresso">
        {{ pageTitle }}
      </h2>
    </div>

    <button
      class="relative rounded-xl p-3 text-warm-taupe transition hover:bg-warm-linen"
      aria-label="Notifications"
    >
      <Bell :size="20" />

      <span class="absolute right-2 top-2 h-2 w-2 rounded-full bg-terracotta" />
    </button>
  </header>
</template>
