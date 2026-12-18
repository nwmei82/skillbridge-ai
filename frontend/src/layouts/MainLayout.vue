<script setup lang="ts">
import AppSidebar from "../components/layout/AppSidebar.vue";
import AppTopbar from "../components/layout/AppTopbar.vue";
</script>

<template>
  <div class="flex min-h-screen bg-warm-linen">
    <AppSidebar />

    <div class="flex min-w-0 flex-1 flex-col">
      <AppTopbar />

      <main class="min-w-0 flex-1 p-8">
        <RouterView />
      </main>
    </div>
  </div>
</template>
