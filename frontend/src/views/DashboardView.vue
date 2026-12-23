<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import {
  FileText,
  BriefcaseBusiness,
  Target,
  AlertCircle,
  Plus,
  Sparkles,
  ArrowRight,
  TrendingUp,
  Eye,
  LoaderCircle,
} from "lucide-vue-next";

import { getResumes } from "../services/resume";
import { getJobs } from "../services/job";
import { getLatestMatchingResult } from "../services/matching";

import type { ResumeListItem } from "../types/resume";
import type { JobListItem } from "../types/job";
import type { MatchingResponse } from "../types/matching";

const router = useRouter();

const resumes = ref<ResumeListItem[]>([]);
const jobs = ref<JobListItem[]>([]);
const matchingResult = ref<MatchingResponse | null>(null);

const loading = ref(true);
const errorMessage = ref("");

const activeResume = computed(() => {
  if (matchingResult.value) {
    return (
      resumes.value.find(
        (resume) => resume.id === matchingResult.value?.resume_id,
      ) ??
      resumes.value[0] ??
      null
    );
  }

  return resumes.value[0] ?? null;
});

const matchedJob = computed(() => {
  if (!matchingResult.value) return null;

  return (
    jobs.value.find((job) => job.id === matchingResult.value?.job_id) ?? null
  );
});

const latestMatchScore = computed(
  () => matchingResult.value?.match_percentage ?? null,
);

const topSkillGaps = computed(() => {
  return (
    matchingResult.value?.skill_gap_analysis?.prioritized_gaps?.slice(0, 3) ??
    []
  );
});

function formatDate(dateString: string) {
  if (!dateString) return "-";

  return new Intl.DateTimeFormat("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(new Date(dateString));
}

function formatFileName(fileName: string) {
  if (fileName.length > 25) {
    return `${fileName.slice(0, 22)}...`;
  }

  return fileName;
}

async function loadDashboard() {
  loading.value = true;
  errorMessage.value = "";

  const results = await Promise.allSettled([
    getResumes(),
    getJobs(),
    getLatestMatchingResult(),
  ]);

  if (results[0].status === "fulfilled") {
    resumes.value = results[0].value;
  } else {
    resumes.value = [];
    errorMessage.value = "Unable to load your resumes.";
  }

  if (results[1].status === "fulfilled") {
    jobs.value = results[1].value;
  } else {
    jobs.value = [];
    errorMessage.value = errorMessage.value
      ? `${errorMessage.value} Unable to load jobs.`
      : "Unable to load your jobs.";
  }

  if (results[2].status === "fulfilled") {
    matchingResult.value = results[2].value;
  } else {
    matchingResult.value = null;
  }

  loading.value = false;
}

function goToWorkspace() {
  router.push("/workspace");
}

function goToMatching() {
  router.push("/matching");
}

function goToSkillGap() {
  if (!matchingResult.value) {
    router.push("/matching");
    return;
  }

  router.push({
    path: "/skill-gap",
    query: {
      resume_id: matchingResult.value.resume_id,
      job_id: matchingResult.value.job_id,
    },
  });
}

function goToRoadmap() {
  if (!matchingResult.value) {
    router.push("/matching");
    return;
  }

  router.push({
    path: "/roadmap",
    query: {
      resume_id: matchingResult.value.resume_id,
      job_id: matchingResult.value.job_id,
    },
  });
}

function goToLatestAnalysis() {
  if (!matchingResult.value) return;

  router.push({
    path: "/matching",
    query: {
      resume_id: matchingResult.value.resume_id,
      job_id: matchingResult.value.job_id,
    },
  });
}

onMounted(loadDashboard);
</script>

<template>
  <section class="space-y-8">
    <!-- Dashboard Header -->
    <div class="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div>
        <p class="mb-2 text-sm font-semibold tracking-wide text-warm-taupe">
          OVERVIEW
        </p>

        <h1 class="text-3xl font-bold text-espresso">Dashboard Overview</h1>

        <p class="mt-2 text-sm text-warm-taupe">
          Welcome to SkillBridge AI. Track your career development and matching
          progress.
        </p>
      </div>

      <button
        @click="goToMatching"
        class="inline-flex items-center justify-center gap-2 rounded-xl bg-terracotta px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-sienna"
      >
        <Plus :size="18" />
        New Job Analysis
      </button>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="flex flex-col items-center justify-center rounded-2xl border border-sandstone bg-white py-16"
    >
      <LoaderCircle :size="32" class="animate-spin text-terracotta" />

      <p class="mt-3 text-sm text-warm-taupe">Loading your dashboard...</p>
    </div>

    <template v-else>
      <!-- Summary Cards -->
      <div class="grid grid-cols-1 gap-5 xl:grid-cols-3">
        <!-- Active Resume -->
        <div class="rounded-2xl border border-sandstone bg-white p-6 shadow-sm">
          <div class="mb-5 flex items-start justify-between">
            <div>
              <p class="text-sm font-medium text-warm-taupe">Active Resume</p>

              <h2 class="mt-1 text-lg font-bold text-espresso">
                {{ activeResume ? "Current Resume" : "No Resume Yet" }}
              </h2>
            </div>

            <div class="rounded-xl bg-terracotta/10 p-3">
              <FileText :size="22" class="text-terracotta" />
            </div>
          </div>

          <template v-if="activeResume">
            <p
              class="truncate text-base font-semibold text-espresso"
              :title="activeResume.file_name"
            >
              {{ formatFileName(activeResume.file_name) }}
            </p>

            <div class="mt-4 flex flex-wrap items-center gap-2">
              <span
                class="rounded-full bg-sage/10 px-3 py-1 text-xs font-semibold text-sage"
              >
                {{ resumes.length }} Resume{{ resumes.length === 1 ? "" : "s" }}
              </span>

              <span class="text-xs text-warm-taupe">
                Uploaded {{ formatDate(activeResume.created_at) }}
              </span>
            </div>
          </template>

          <template v-else>
            <p class="text-sm text-warm-taupe">
              Upload your resume to start analyzing your skills.
            </p>

            <button
              @click="goToWorkspace"
              class="mt-4 text-sm font-semibold text-terracotta hover:text-sienna"
            >
              Upload Resume <ArrowRight :size="14" class="inline" />
            </button>
          </template>
        </div>

        <!-- Latest Match Score -->
        <div class="rounded-2xl border border-sandstone bg-white p-6 shadow-sm">
          <div class="mb-5 flex items-start justify-between">
            <div>
              <p class="text-sm font-medium text-warm-taupe">
                Latest Match Score
              </p>

              <h2 class="mt-1 text-lg font-bold text-espresso">
                Matching Performance
              </h2>
            </div>

            <div class="rounded-xl bg-sage/10 p-3">
              <TrendingUp :size="22" class="text-sage" />
            </div>
          </div>

          <template v-if="latestMatchScore !== null">
            <div class="flex items-baseline gap-2">
              <p class="text-4xl font-bold text-espresso">
                {{ latestMatchScore.toFixed(2) }}%
              </p>

              <span class="text-xs font-medium text-sage">
                Latest analysis
              </span>
            </div>

            <div class="mt-4 h-2 overflow-hidden rounded-full bg-sandstone">
              <div
                class="h-full rounded-full bg-sage transition-all"
                :style="{
                  width: `${Math.min(100, Math.max(0, latestMatchScore))}%`,
                }"
              ></div>
            </div>

            <p class="mt-3 text-xs text-warm-taupe">
              {{ matchedJob?.job_title ?? matchingResult?.job_title }}
            </p>
          </template>

          <template v-else>
            <p class="text-3xl font-bold text-espresso">--</p>

            <p class="mt-3 text-sm text-warm-taupe">
              Analyze a resume and job to see your match score.
            </p>
          </template>
        </div>

        <!-- Top Skill Gaps -->
        <div class="rounded-2xl border border-sandstone bg-white p-6 shadow-sm">
          <div class="mb-5 flex items-start justify-between">
            <div>
              <p class="text-sm font-medium text-warm-taupe">Top Skill Gaps</p>

              <h2 class="mt-1 text-lg font-bold text-espresso">
                Skills to Improve
              </h2>
            </div>

            <div class="rounded-xl bg-clay-rose/10 p-3">
              <AlertCircle :size="22" class="text-clay-rose" />
            </div>
          </div>

          <template v-if="topSkillGaps.length > 0">
            <div class="flex flex-wrap gap-2">
              <span
                v-for="gap in topSkillGaps"
                :key="gap.skill_name"
                class="rounded-lg border border-clay-rose/15 bg-clay-rose/5 px-3 py-2 text-sm font-medium text-clay-rose"
              >
                {{ gap.skill_name }}
              </span>
            </div>

            <button
              @click="goToSkillGap"
              class="mt-5 text-sm font-semibold text-terracotta transition hover:text-sienna"
            >
              View Skill Gap Analysis
              <ArrowRight :size="14" class="inline" />
            </button>
          </template>

          <p v-else class="text-sm text-warm-taupe">
            Your skill gaps will appear here after matching analysis.
          </p>
        </div>
      </div>

      <!-- Call to Action Banner -->
      <div
        class="flex flex-col items-start justify-between gap-6 rounded-2xl border border-sandstone bg-white p-8 shadow-sm md:flex-row md:items-center"
      >
        <div class="max-w-2xl">
          <div class="mb-3 flex items-center gap-2">
            <Sparkles :size="20" class="text-terracotta" />

            <span class="text-xs font-bold tracking-wider text-terracotta">
              SKILLBRIDGE AI
            </span>
          </div>

          <h2 class="text-2xl font-bold leading-snug text-espresso">
            Ready for your next career opportunity?
          </h2>

          <p class="mt-3 max-w-xl text-sm leading-7 text-warm-taupe">
            Upload a resume and explore a job opportunity. Let AI analyze your
            skills and discover what you need to improve.
          </p>
        </div>

        <button
          @click="goToWorkspace"
          class="inline-flex shrink-0 items-center gap-2 rounded-xl bg-terracotta px-6 py-3 font-semibold text-white shadow-sm transition hover:bg-sienna"
        >
          <Sparkles :size="18" />
          Start New Analysis
        </button>
      </div>

      <!-- Recent Analysis -->
      <div
        class="overflow-hidden rounded-2xl border border-sandstone bg-white shadow-sm"
      >
        <div
          class="flex flex-col justify-between gap-2 border-b border-sandstone p-6 sm:flex-row sm:items-center"
        >
          <div>
            <h2 class="text-xl font-bold text-espresso">Recent Analysis</h2>

            <p class="mt-1 text-sm text-warm-taupe">
              Your latest resume and job matching result.
            </p>
          </div>

          <span class="text-sm text-warm-taupe"> Latest result </span>
        </div>

        <!-- Table -->
        <div v-if="matchingResult" class="overflow-x-auto">
          <table class="w-full min-w-760px text-left">
            <thead class="bg-warm-linen">
              <tr
                class="text-xs font-semibold uppercase tracking-wide text-warm-taupe"
              >
                <th class="px-6 py-4">Position / Company</th>
                <th class="px-6 py-4">Resume</th>
                <th class="px-6 py-4">Match Score</th>
                <th class="px-6 py-4">Skill Gaps</th>
                <th class="px-6 py-4 text-right">Action</th>
              </tr>
            </thead>

            <tbody>
              <tr class="border-t border-sandstone">
                <td class="px-6 py-5">
                  <p class="font-semibold text-espresso">
                    {{ matchedJob?.job_title ?? matchingResult.job_title }}
                  </p>

                  <p class="mt-1 text-sm text-warm-taupe">
                    {{ matchedJob?.company_name ?? "Company not available" }}
                  </p>
                </td>

                <td class="px-6 py-5">
                  <p class="max-w-180px truncate text-sm text-espresso">
                    {{
                      activeResume?.file_name ??
                      `Resume #${matchingResult.resume_id}`
                    }}
                  </p>
                </td>

                <td class="px-6 py-5">
                  <div class="flex items-center gap-3">
                    <div
                      class="h-2 w-24 overflow-hidden rounded-full bg-sandstone"
                    >
                      <div
                        class="h-full rounded-full bg-sage"
                        :style="{
                          width: `${Math.min(100, Math.max(0, matchingResult.match_percentage))}%`,
                        }"
                      ></div>
                    </div>

                    <span class="text-sm font-bold text-sage">
                      {{ matchingResult.match_percentage.toFixed(2) }}%
                    </span>
                  </div>
                </td>

                <td class="px-6 py-5">
                  <div class="flex max-w-220px flex-wrap gap-1.5">
                    <span
                      v-for="gap in topSkillGaps"
                      :key="gap.skill_name"
                      class="rounded-md bg-clay-rose/10 px-2 py-1 text-xs font-medium text-clay-rose"
                    >
                      {{ gap.skill_name }}
                    </span>

                    <span
                      v-if="topSkillGaps.length === 0"
                      class="text-xs text-warm-taupe"
                    >
                      No gaps available
                    </span>
                  </div>
                </td>

                <td class="px-6 py-5 text-right">
                  <button
                    @click="goToLatestAnalysis"
                    class="inline-flex items-center gap-2 rounded-xl bg-terracotta/10 px-4 py-2.5 text-sm font-semibold text-terracotta transition hover:bg-terracotta/15"
                  >
                    <Eye :size="16" />
                    View
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Empty State -->
        <div v-else class="px-6 py-14 text-center">
          <div
            class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-sandstone/60"
          >
            <BriefcaseBusiness :size="26" class="text-warm-taupe" />
          </div>

          <h3 class="font-bold text-espresso">No Matching Analysis Yet</h3>

          <p class="mx-auto mt-2 max-w-md text-sm text-warm-taupe">
            Your recent matching results will appear here after you analyze a
            resume with a job description.
          </p>

          <button
            @click="goToMatching"
            class="mt-5 rounded-xl bg-terracotta px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-sienna"
          >
            Analyze a Job
          </button>
        </div>
      </div>

      <!-- Quick Access -->
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <button
          @click="goToSkillGap"
          class="flex items-center justify-between rounded-2xl border border-sandstone bg-white p-5 text-left transition hover:border-terracotta/40 hover:shadow-sm"
        >
          <div class="flex items-center gap-3">
            <div class="rounded-xl bg-terracotta/10 p-3">
              <Target :size="21" class="text-terracotta" />
            </div>

            <div>
              <h3 class="font-bold text-espresso">Skill Gap Analysis</h3>

              <p class="mt-1 text-xs text-warm-taupe">
                Discover skills you need to improve.
              </p>
            </div>
          </div>

          <ArrowRight :size="18" class="text-warm-taupe" />
        </button>

        <button
          @click="goToRoadmap"
          class="flex items-center justify-between rounded-2xl border border-sandstone bg-white p-5 text-left transition hover:border-terracotta/40 hover:shadow-sm"
        >
          <div class="flex items-center gap-3">
            <div class="rounded-xl bg-sage/10 p-3">
              <TrendingUp :size="21" class="text-sage" />
            </div>

            <div>
              <h3 class="font-bold text-espresso">Learning Roadmap</h3>

              <p class="mt-1 text-xs text-warm-taupe">
                Follow your personalized learning path.
              </p>
            </div>
          </div>

          <ArrowRight :size="18" class="text-warm-taupe" />
        </button>
      </div>

      <!-- Partial Loading Error -->
      <p v-if="errorMessage" class="text-sm text-clay-rose">
        {{ errorMessage }}
      </p>
    </template>
  </section>
</template>
