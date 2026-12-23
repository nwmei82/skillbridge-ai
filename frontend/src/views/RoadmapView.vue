<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import {
  BookOpen,
  CheckCircle2,
  Clock,
  GraduationCap,
  Lightbulb,
  ListChecks,
  Target,
} from "lucide-vue-next";

import {
  getLatestMatchingResult,
  getMatchingResult,
} from "../services/matching";

import type { MatchingResponse } from "../types/matching";

const route = useRoute();

const matchingResult = ref<MatchingResponse | null>(null);
const loading = ref(false);
const errorMessage = ref("");

const roadmap = computed(() => matchingResult.value?.learning_roadmap);

const learningSteps = computed(() => roadmap.value?.learning_steps ?? []);

function getRouteId(value: unknown): number | null {
  if (typeof value !== "string" || !value.trim()) {
    return null;
  }

  const id = Number(value);

  return Number.isInteger(id) && id > 0 ? id : null;
}

async function loadRoadmap() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const resumeId = getRouteId(route.query.resume_id);
    const jobId = getRouteId(route.query.job_id);

    if (resumeId && jobId) {
      matchingResult.value = await getMatchingResult(resumeId, jobId);
    } else {
      matchingResult.value = await getLatestMatchingResult();
    }
  } catch (error: any) {
    matchingResult.value = null;

    if (error.response?.status === 404) {
      errorMessage.value =
        "No matching result found. Please analyze a resume and job first.";
    } else {
      errorMessage.value =
        error.response?.data?.detail ||
        "Unable to load your learning roadmap. Please try again.";
    }
  } finally {
    loading.value = false;
  }
}

function getPriorityClass(priority: string) {
  switch (priority.toLowerCase()) {
    case "high":
      return "bg-clay-rose/10 text-clay-rose";

    case "medium":
      return "bg-warm-ochre/15 text-espresso";

    default:
      return "bg-sandstone text-warm-taupe";
  }
}

function getSkillTypeClass(skillType: string) {
  return skillType.toLowerCase() === "required"
    ? "bg-terracotta/10 text-sienna"
    : "bg-sage/10 text-sage";
}

function getSkillTypeLabel(skillType: string) {
  return skillType.toLowerCase() === "required" ? "Required" : "Preferred";
}

onMounted(loadRoadmap);

watch(() => [route.query.resume_id, route.query.job_id], loadRoadmap);
</script>

<template>
  <section class="space-y-8">
    <!-- Page Header -->
    <div>
      <p class="mb-2 text-sm font-semibold tracking-wide text-warm-taupe">
        YOUR LEARNING PLAN
      </p>

      <h1 class="mb-3 text-3xl font-bold text-espresso">Learning Roadmap</h1>

      <p class="text-warm-taupe">
        Follow your personalized learning path to close your skill gaps.
      </p>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="flex flex-col items-center justify-center rounded-2xl border border-sandstone bg-white py-16"
    >
      <div
        class="mb-4 h-10 w-10 animate-spin rounded-full border-4 border-sandstone border-t-terracotta"
      ></div>

      <p class="font-medium text-espresso">
        Preparing your learning roadmap...
      </p>

      <p class="mt-1 text-sm text-warm-taupe">Please wait a moment.</p>
    </div>

    <!-- Error -->
    <div
      v-else-if="errorMessage"
      class="rounded-2xl border border-clay-rose/20 bg-white p-8 text-center"
    >
      <div
        class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-clay-rose/10"
      >
        <BookOpen :size="26" class="text-clay-rose" />
      </div>

      <h2 class="mb-2 text-lg font-bold text-espresso">
        Unable to Load Roadmap
      </h2>

      <p class="mb-5 text-sm text-warm-taupe">
        {{ errorMessage }}
      </p>

      <button
        @click="loadRoadmap"
        class="rounded-xl bg-terracotta px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-sienna"
      >
        Try Again
      </button>
    </div>

    <!-- No Roadmap -->
    <div
      v-else-if="!roadmap || learningSteps.length === 0"
      class="rounded-2xl border border-sandstone bg-white p-10 text-center"
    >
      <GraduationCap :size="36" class="mx-auto mb-4 text-warm-taupe" />

      <h2 class="mb-2 text-lg font-bold text-espresso">
        No Learning Steps Yet
      </h2>

      <p class="text-sm text-warm-taupe">
        Analyze a resume and job description to generate your learning roadmap.
      </p>
    </div>

    <!-- Roadmap Content -->
    <template v-else>
      <!-- Summary -->
      <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <div class="rounded-2xl border border-sandstone bg-white p-5">
          <div class="mb-4 flex items-center justify-between">
            <span class="text-sm text-warm-taupe"> Total Learning Steps </span>

            <div class="rounded-xl bg-terracotta/10 p-2">
              <ListChecks :size="20" class="text-terracotta" />
            </div>
          </div>

          <p class="text-3xl font-bold text-espresso">
            {{ roadmap.total_learning_steps }}
          </p>

          <p class="mt-1 text-xs text-warm-taupe">Skills to develop</p>
        </div>

        <div class="rounded-2xl border border-sandstone bg-white p-5">
          <div class="mb-4 flex items-center justify-between">
            <span class="text-sm text-warm-taupe"> Required Skills </span>

            <div class="rounded-xl bg-terracotta/10 p-2">
              <Target :size="20" class="text-terracotta" />
            </div>
          </div>

          <p class="text-3xl font-bold text-espresso">
            {{ roadmap.required_step_count }}
          </p>

          <p class="mt-1 text-xs text-warm-taupe">
            High-priority learning steps
          </p>
        </div>

        <div class="rounded-2xl border border-sandstone bg-white p-5">
          <div class="mb-4 flex items-center justify-between">
            <span class="text-sm text-warm-taupe"> Preferred Skills </span>

            <div class="rounded-xl bg-sage/10 p-2">
              <GraduationCap :size="20" class="text-sage" />
            </div>
          </div>

          <p class="text-3xl font-bold text-espresso">
            {{ roadmap.preferred_step_count }}
          </p>

          <p class="mt-1 text-xs text-warm-taupe">
            Additional skills to strengthen
          </p>
        </div>
      </div>

      <!-- Learning Plan Introduction -->
      <div class="rounded-2xl border border-sandstone bg-white p-6">
        <div class="flex items-start gap-4">
          <div class="rounded-xl bg-terracotta/10 p-3">
            <Lightbulb :size="24" class="text-terracotta" />
          </div>

          <div>
            <h2 class="mb-1 text-lg font-bold text-espresso">
              Your Personalized Learning Path
            </h2>

            <p class="text-sm leading-6 text-warm-taupe">
              Start with required skills to address the most important skill
              gaps. Then continue with preferred skills to strengthen your
              qualifications for this position.
            </p>
          </div>
        </div>
      </div>

      <!-- Learning Steps -->
      <div>
        <div class="mb-5">
          <h2 class="text-xl font-bold text-espresso">Learning Steps</h2>

          <p class="mt-1 text-sm text-warm-taupe">
            Follow the recommended sequence to build your skills.
          </p>
        </div>

        <div class="space-y-5">
          <article
            v-for="step in learningSteps"
            :key="step.step"
            class="relative rounded-2xl border border-sandstone bg-white p-6"
          >
            <!-- Step Header -->
            <div class="mb-5 flex items-start gap-4">
              <div
                class="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-terracotta text-lg font-bold text-white"
              >
                {{ step.step }}
              </div>

              <div class="min-w-0 flex-1">
                <div class="mb-2 flex flex-wrap items-center gap-2">
                  <h3 class="text-lg font-bold text-espresso">
                    {{ step.skill_name }}
                  </h3>

                  <span
                    class="rounded-full px-3 py-1 text-xs font-semibold"
                    :class="getSkillTypeClass(step.skill_type)"
                  >
                    {{ getSkillTypeLabel(step.skill_type) }}
                  </span>

                  <span
                    class="rounded-full px-3 py-1 text-xs font-semibold"
                    :class="getPriorityClass(step.priority)"
                  >
                    {{ step.priority }} Priority
                  </span>
                </div>

                <p class="text-sm text-warm-taupe">
                  {{ step.category }}
                </p>
              </div>
            </div>

            <!-- Learning Objective -->
            <div class="mb-5 rounded-xl bg-warm-linen p-4">
              <div class="mb-2 flex items-center gap-2">
                <Target :size="17" class="text-terracotta" />

                <h4 class="text-sm font-bold text-espresso">
                  Learning Objective
                </h4>
              </div>

              <p class="text-sm leading-6 text-warm-taupe">
                {{ step.learning_objective }}
              </p>
            </div>

            <!-- Topics -->
            <div class="mb-5">
              <div class="mb-3 flex items-center gap-2">
                <BookOpen :size="17" class="text-terracotta" />

                <h4 class="text-sm font-bold text-espresso">Topics to Learn</h4>
              </div>

              <div class="grid grid-cols-1 gap-2 sm:grid-cols-2">
                <div
                  v-for="(topic, topicIndex) in step.topics"
                  :key="topicIndex"
                  class="flex items-start gap-2 rounded-lg border border-sandstone px-3 py-2.5"
                >
                  <CheckCircle2 :size="16" class="mt-0.5 shrink-0 text-sage" />

                  <span class="text-sm text-espresso">
                    {{ topic }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Practice Task -->
            <div class="mb-5">
              <div class="mb-3 flex items-center gap-2">
                <ListChecks :size="17" class="text-terracotta" />

                <h4 class="text-sm font-bold text-espresso">Practice Task</h4>
              </div>

              <div class="rounded-xl border border-sage/20 bg-sage/5 p-4">
                <p class="text-sm leading-6 text-espresso">
                  {{ step.practice_task }}
                </p>
              </div>
            </div>

            <!-- Related Skills -->
            <div v-if="step.related_skills && step.related_skills.length > 0">
              <div class="mb-3 flex items-center gap-2">
                <Lightbulb :size="17" class="text-warm-ochre" />

                <h4 class="text-sm font-bold text-espresso">
                  Skills You Can Build On
                </h4>
              </div>

              <div
                v-for="(related, relatedIndex) in step.related_skills"
                :key="relatedIndex"
                class="rounded-xl border border-warm-ochre/30 bg-warm-ochre/5 p-4"
              >
                <div class="mb-2 flex flex-wrap items-center gap-2">
                  <span class="text-sm font-bold text-espresso">
                    {{ related.existing_skill }}
                  </span>

                  <span class="text-xs text-warm-taupe">
                    can help you learn
                  </span>

                  <span class="text-sm font-bold text-terracotta">
                    {{ step.skill_name }}
                  </span>
                </div>

                <p class="mb-2 text-sm text-warm-taupe">
                  {{ related.description }}
                </p>

                <p class="text-sm leading-6 text-espresso">
                  {{ related.learning_note }}
                </p>
              </div>
            </div>
          </article>
        </div>
      </div>

      <!-- Bottom Note -->
      <div
        class="flex items-start gap-3 rounded-2xl border border-sandstone bg-white p-5"
      >
        <Clock :size="20" class="mt-0.5 shrink-0 text-warm-taupe" />

        <div>
          <h3 class="mb-1 text-sm font-bold text-espresso">
            Learning at Your Own Pace
          </h3>

          <p class="text-sm leading-6 text-warm-taupe">
            Complete each learning step and practice task before moving forward.
            You can adjust your study pace based on your availability and
            learning progress.
          </p>
        </div>
      </div>
    </template>
  </section>
</template>
