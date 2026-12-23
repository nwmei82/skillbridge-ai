<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { useRoute } from "vue-router";
import {
  Target,
  AlertCircle,
  CheckCircle2,
  BookOpen,
  Lightbulb,
  ArrowUpRight,
} from "lucide-vue-next";

import {
  getMatchingResult,
  getLatestMatchingResult,
} from "../services/matching";

import type { MatchingResponse } from "../types/matching";

const route = useRoute();

const result = ref<MatchingResponse | null>(null);
const isLoading = ref(true);
const errorMessage = ref("");

const requiredGaps = computed(
  () => result.value?.skill_gap_analysis.required_gaps ?? [],
);

const preferredGaps = computed(
  () => result.value?.skill_gap_analysis.preferred_gaps ?? [],
);

const relatedInsights = computed(
  () => result.value?.skill_gap_analysis.related_skill_insights ?? [],
);

const totalGaps = computed(
  () => result.value?.skill_gap_analysis.total_gap_count ?? 0,
);

async function loadSkillGap() {
  isLoading.value = true;
  errorMessage.value = "";
  result.value = null;

  try {
    const resumeId = Number(route.query.resume_id);
    const jobId = Number(route.query.job_id);

    if (
      route.query.resume_id &&
      route.query.job_id &&
      Number.isInteger(resumeId) &&
      Number.isInteger(jobId) &&
      resumeId > 0 &&
      jobId > 0
    ) {
      result.value = await getMatchingResult(resumeId, jobId);
    } else {
      result.value = await getLatestMatchingResult();
    }
  } catch (error: unknown) {
    console.error("Failed to load skill gap:", error);

    errorMessage.value =
      "Unable to load Skill Gap Analysis. Please make sure you have analyzed a Resume and Job first.";
  } finally {
    isLoading.value = false;
  }
}

onMounted(loadSkillGap);

watch(
  () => [route.query.resume_id, route.query.job_id],
  () => loadSkillGap(),
);
</script>

<template>
  <div class="space-y-8">
    <!-- Header -->
    <section>
      <p class="mb-2 text-sm font-semibold tracking-wider text-warm-taupe">
        SKILL ANALYSIS
      </p>

      <h1 class="text-3xl font-bold text-espresso">Skill Gap Analysis</h1>

      <p class="mt-2 text-warm-taupe">
        Discover the skills you already have and the skills you need to develop.
      </p>

      <p v-if="result" class="mt-3 text-sm text-warm-taupe">
        Analyzing for:
        <span class="font-semibold text-espresso">
          {{ result.job_title }}
        </span>
      </p>
    </section>

    <!-- Loading -->
    <div
      v-if="isLoading"
      class="flex flex-col items-center justify-center rounded-2xl border border-sandstone bg-white py-16"
    >
      <div class="loading-spinner"></div>
      <p class="mt-4 text-sm text-warm-taupe">Loading Skill Gap Analysis...</p>
    </div>

    <!-- Error -->
    <div
      v-else-if="errorMessage"
      class="rounded-2xl border border-red-200 bg-white p-8 text-center"
    >
      <AlertCircle class="mx-auto h-10 w-10 text-clay-rose" />

      <h2 class="mt-4 text-lg font-bold text-espresso">
        No Skill Gap Data Available
      </h2>

      <p class="mx-auto mt-2 max-w-md text-sm text-warm-taupe">
        {{ errorMessage }}
      </p>

      <button class="primary-button mt-6" @click="loadSkillGap">
        Try Again
      </button>
    </div>

    <!-- Content -->
    <template v-else-if="result">
      <!-- Overview -->
      <section class="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div class="overview-card">
          <div class="overview-icon bg-clay-rose/10 text-clay-rose">
            <Target class="h-5 w-5" />
          </div>

          <p class="overview-label">Total Skill Gaps</p>

          <p class="overview-value">
            {{ totalGaps }}
          </p>

          <p class="overview-description">Skills to develop</p>
        </div>

        <div class="overview-card">
          <div class="overview-icon bg-clay-rose/10 text-clay-rose">
            <AlertCircle class="h-5 w-5" />
          </div>

          <p class="overview-label">Required Skills</p>

          <p class="overview-value">
            {{ result.skill_gap_analysis.required_gap_count }}
          </p>

          <p class="overview-description">High priority</p>
        </div>

        <div class="overview-card">
          <div class="overview-icon bg-ochre/10 text-ochre">
            <BookOpen class="h-5 w-5" />
          </div>

          <p class="overview-label">Preferred Skills</p>

          <p class="overview-value">
            {{ result.skill_gap_analysis.preferred_gap_count }}
          </p>

          <p class="overview-description">Medium priority</p>
        </div>
      </section>

      <!-- Required Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <div class="flex items-center gap-2">
              <h2 class="section-title">Required Skills</h2>
              <span class="section-count">
                {{ requiredGaps.length }}
              </span>
            </div>

            <p class="section-description">
              Essential skills required for this position.
            </p>
          </div>

          <span class="priority-badge priority-high"> High Priority </span>
        </div>

        <div v-if="requiredGaps.length" class="space-y-3">
          <div
            v-for="skill in requiredGaps"
            :key="skill.skill_name"
            class="skill-item"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h3 class="font-bold text-espresso">
                {{ skill.skill_name }}
              </h3>

              <span class="category-tag">
                {{ skill.category }}
              </span>
            </div>

            <div class="mt-3 flex items-start gap-2">
              <Lightbulb class="mt-0.5 h-4 w-4 shrink-0 text-terracotta" />

              <p class="text-sm leading-relaxed text-warm-taupe">
                {{ skill.learning_guidance }}
              </p>
            </div>
          </div>
        </div>

        <div v-else class="empty-state">
          <CheckCircle2 class="h-6 w-6 text-sage" />
          <p>All required skills are covered!</p>
        </div>
      </section>

      <!-- Preferred Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <div class="flex items-center gap-2">
              <h2 class="section-title">Preferred Skills</h2>
              <span class="section-count">
                {{ preferredGaps.length }}
              </span>
            </div>

            <p class="section-description">
              Additional skills that can strengthen your profile.
            </p>
          </div>

          <span class="priority-badge priority-medium"> Medium Priority </span>
        </div>

        <div v-if="preferredGaps.length" class="space-y-3">
          <div
            v-for="skill in preferredGaps"
            :key="skill.skill_name"
            class="skill-item"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <h3 class="font-bold text-espresso">
                {{ skill.skill_name }}
              </h3>

              <span class="category-tag">
                {{ skill.category }}
              </span>
            </div>

            <div class="mt-3 flex items-start gap-2">
              <Lightbulb class="mt-0.5 h-4 w-4 shrink-0 text-terracotta" />

              <p class="text-sm leading-relaxed text-warm-taupe">
                {{ skill.learning_guidance }}
              </p>
            </div>
          </div>
        </div>

        <div v-else class="empty-state">
          <CheckCircle2 class="h-6 w-6 text-sage" />
          <p>No preferred skill gaps found.</p>
        </div>
      </section>

      <!-- Related Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <h2 class="section-title">Related Skills & Insights</h2>

            <p class="section-description">
              Existing skills that may help you learn missing skills.
            </p>
          </div>

          <span class="section-count">
            {{ relatedInsights.length }}
          </span>
        </div>

        <div v-if="relatedInsights.length" class="space-y-3">
          <div
            v-for="insight in relatedInsights"
            :key="`${insight.existing_skill}-${insight.target_skill}`"
            class="related-item"
          >
            <div class="flex flex-wrap items-center gap-2">
              <span class="related-skill">
                {{ insight.existing_skill }}
              </span>

              <ArrowUpRight class="h-4 w-4 text-warm-taupe" />

              <span class="related-target">
                {{ insight.target_skill }}
              </span>
            </div>

            <p class="mt-3 text-sm leading-relaxed text-warm-taupe">
              {{ insight.message }}
            </p>

            <p class="mt-2 text-xs text-warm-taupe">
              {{ insight.description }}
            </p>
          </div>
        </div>

        <div v-else class="empty-state">
          <p>No related skill insights available.</p>
        </div>
      </section>

      <!-- Footer -->
      <div
        class="flex items-start gap-3 rounded-xl border border-sandstone bg-white p-5"
      >
        <Lightbulb class="mt-0.5 h-5 w-5 shrink-0 text-terracotta" />

        <div>
          <h3 class="font-bold text-espresso">Your next step</h3>

          <p class="mt-1 text-sm leading-relaxed text-warm-taupe">
            Start with Required Skills before moving on to Preferred Skills.
            Follow your Learning Roadmap to develop these skills step by step.
          </p>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
@reference "../assets/styles/main.css";
.overview-card {
  @apply rounded-2xl border border-sandstone bg-white p-5;
}

.overview-icon {
  @apply mb-4 flex h-10 w-10 items-center justify-center rounded-xl;
}

.overview-label {
  @apply text-sm text-warm-taupe;
}

.overview-value {
  @apply mt-2 text-3xl font-bold text-espresso;
}

.overview-description {
  @apply mt-1 text-xs text-warm-taupe;
}

.content-card {
  @apply rounded-2xl border border-sandstone bg-white p-6;
}

.section-heading {
  @apply mb-5 flex flex-wrap items-start justify-between gap-3;
}

.section-title {
  @apply text-lg font-bold text-espresso;
}

.section-description {
  @apply mt-1 text-sm text-warm-taupe;
}

.section-count {
  @apply rounded-full bg-warm-linen px-3 py-1 text-xs font-bold text-espresso;
}

.priority-badge {
  @apply rounded-full px-3 py-1 text-xs font-semibold;
}

.priority-high {
  @apply bg-red-50 text-clay-rose;
}

.priority-medium {
  @apply bg-amber-50 text-ochre;
}

.skill-item {
  @apply rounded-xl border border-sandstone bg-warm-linen/50 p-4;
}

.category-tag {
  @apply rounded-md bg-white px-2 py-1 text-xs text-warm-taupe;
}

.related-item {
  @apply rounded-xl border border-sandstone p-4;
}

.related-skill {
  @apply rounded-lg bg-sage/10 px-3 py-2 text-sm font-semibold text-sage;
}

.related-target {
  @apply rounded-lg bg-terracotta/10 px-3 py-2 text-sm font-semibold text-terracotta;
}

.empty-state {
  @apply flex items-center gap-3 rounded-xl bg-warm-linen p-5 text-sm text-warm-taupe;
}

.primary-button {
  @apply rounded-xl bg-terracotta px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-sienna;
}

.loading-spinner {
  @apply h-8 w-8 animate-spin rounded-full border-4 border-sandstone border-t-terracotta;
}
</style>
