<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import type { AxiosError } from "axios";

import {
  Target,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  Sparkles,
} from "lucide-vue-next";

import { getResumes } from "../services/resume";
import { getJobs } from "../services/job";
import { getMatchingResult } from "../services/matching";

import type { ResumeListItem } from "../types/resume";
import type { JobListItem } from "../types/job";
import type { MatchingResponse } from "../types/matching";

// Available Resume and Job lists
const resumes = ref<ResumeListItem[]>([]);
const jobs = ref<JobListItem[]>([]);

// Selected IDs
const selectedResumeId = ref<number | null>(null);
const selectedJobId = ref<number | null>(null);

// Loading states
const isLoadingOptions = ref(false);
const isAnalyzing = ref(false);

// Error states
const optionsError = ref("");
const errorMessage = ref("");

// Matching result
const result = ref<MatchingResponse | null>(null);

// Currently selected items
const selectedResume = computed(
  () =>
    resumes.value.find((resume) => resume.id === selectedResumeId.value) ??
    null,
);

const selectedJob = computed(
  () => jobs.value.find((job) => job.id === selectedJobId.value) ?? null,
);

// Load all Resumes and Jobs
async function loadOptions() {
  isLoadingOptions.value = true;
  optionsError.value = "";

  try {
    const [resumeData, jobData] = await Promise.all([getResumes(), getJobs()]);

    resumes.value = resumeData;
    jobs.value = jobData;

    // Auto Select Latest Resume and Job
    selectedResumeId.value = resumeData[0]?.id ?? null;
    selectedJobId.value = jobData[0]?.id ?? null;
  } catch (error) {
    const axiosError = error as AxiosError<{ detail?: string }>;

    optionsError.value =
      axiosError.response?.data?.detail ||
      "Unable to load your resumes and jobs. Please try again.";
  } finally {
    isLoadingOptions.value = false;
  }
}

// Clear previous result when selection changes
watch([selectedResumeId, selectedJobId], () => {
  result.value = null;
  errorMessage.value = "";
});

// Analyze selected Resume and Job
async function analyzeMatching() {
  if (selectedResumeId.value === null || selectedJobId.value === null) {
    errorMessage.value = "Please select both a resume and a job.";
    return;
  }

  isAnalyzing.value = true;
  errorMessage.value = "";
  result.value = null;

  try {
    result.value = await getMatchingResult(
      selectedResumeId.value,
      selectedJobId.value,
    );
  } catch (error) {
    const axiosError = error as AxiosError<{ detail?: string }>;

    errorMessage.value =
      axiosError.response?.data?.detail ||
      "Unable to analyze matching results. Please try again.";
  } finally {
    isAnalyzing.value = false;
  }
}

function formatPercentage(value: number) {
  return `${value.toFixed(2)}%`;
}

onMounted(loadOptions);
</script>
<template>
  <div class="matching-page">
    <header class="page-header">
      <p class="eyebrow">ANALYSIS</p>
      <h1>Job Matching</h1>
      <p class="page-description">
        See how well your skills match the job requirements.
      </p>
    </header>

    <!-- Loading -->
    <div v-if="isLoadingOptions" class="state-card">
      <div class="loading-spinner"></div>
      <h2>Loading your documents...</h2>
      <p>Fetching your resumes and job descriptions.</p>
    </div>

    <!-- Options Error -->
    <div v-else-if="optionsError" class="state-card error-state">
      <AlertCircle :size="32" />
      <h2>Unable to load documents</h2>
      <p>{{ optionsError }}</p>
      <button class="primary-button" @click="loadOptions">Try Again</button>
    </div>

    <!-- Resume and Job Selection -->
    <section v-else class="selection-card">
      <div class="selection-heading">
        <div>
          <h2>Choose Your Documents</h2>
          <p>Select the resume and job description you want to compare.</p>
        </div>

        <span class="auto-badge">AUTO SELECT LATEST</span>
      </div>

      <div class="selection-grid">
        <!-- Resume Selection -->
        <div class="field-group">
          <label for="resume-select" class="field-label">
            <span>Resume</span>
            <span class="field-count"> {{ resumes.length }} available </span>
          </label>

          <select
            id="resume-select"
            v-model="selectedResumeId"
            class="select-input"
            :disabled="resumes.length === 0 || isAnalyzing"
          >
            <option :value="null" disabled>Select a resume</option>

            <option
              v-for="resume in resumes"
              :key="resume.id"
              :value="resume.id"
            >
              {{ resume.file_name }}
            </option>
          </select>

          <p v-if="selectedResume" class="selection-meta">
            Uploaded:
            {{ new Date(selectedResume.created_at).toLocaleDateString() }}
          </p>

          <p v-else class="selection-meta">
            No resume available. Please upload a resume first.
          </p>
        </div>

        <!-- Job Selection -->
        <div class="field-group">
          <label for="job-select" class="field-label">
            <span>Job Description</span>
            <span class="field-count"> {{ jobs.length }} available </span>
          </label>

          <select
            id="job-select"
            v-model="selectedJobId"
            class="select-input"
            :disabled="jobs.length === 0 || isAnalyzing"
          >
            <option :value="null" disabled>Select a job</option>

            <option v-for="job in jobs" :key="job.id" :value="job.id">
              {{ job.job_title }} - {{ job.company_name }}
            </option>
          </select>

          <p v-if="selectedJob" class="selection-meta">
            Created:
            {{ new Date(selectedJob.created_at).toLocaleDateString() }}
          </p>

          <p v-else class="selection-meta">
            No job available. Please create a job first.
          </p>
        </div>
      </div>

      <div class="selection-actions">
        <button
          class="primary-button"
          :disabled="
            selectedResumeId === null || selectedJobId === null || isAnalyzing
          "
          @click="analyzeMatching"
        >
          <span v-if="isAnalyzing">Analyzing...</span>
          <span v-else>Analyze Matching</span>
          <ArrowRight v-if="!isAnalyzing" :size="16" />
        </button>
      </div>
    </section>

    <!-- Analysis Loading -->
    <div v-if="isAnalyzing" class="state-card">
      <div class="loading-spinner"></div>
      <h2>Analyzing your skills...</h2>
      <p>
        Comparing your selected resume with the job requirements. This may take
        a moment.
      </p>
    </div>

    <!-- Analysis Error -->
    <div v-else-if="errorMessage" class="state-card error-state">
      <AlertCircle :size="32" />
      <h2>Unable to load matching results</h2>
      <p>{{ errorMessage }}</p>
      <button class="primary-button" @click="analyzeMatching">Try Again</button>
    </div>

    <!-- Results -->
    <template v-else-if="result">
      <section class="match-overview">
        <div class="score-section">
          <div
            class="score-circle"
            :style="{
              '--score': `${result.match_percentage}%`,
            }"
          >
            <div class="score-inner">
              <strong>{{ Math.round(result.match_percentage) }}%</strong>
              <span>Match Score</span>
            </div>
          </div>
        </div>

        <div class="score-details">
          <span class="result-label">
            <Sparkles :size="15" />
            ANALYSIS COMPLETED
          </span>

          <h2>{{ result.job_title }}</h2>
          <p>
            Your resume matches
            {{ formatPercentage(result.match_percentage) }}
            of the job requirements.
          </p>

          <div class="score-progress">
            <div
              class="score-progress-fill"
              :style="{ width: `${result.match_percentage}%` }"
            ></div>
          </div>

          <div class="score-caption">
            <span>{{ result.matched_count }} matched skills</span>
            <span>{{ result.missing_count }} missing skills</span>
          </div>
        </div>
      </section>

      <!-- Documents used for this analysis -->
      <section class="content-card analyzed-documents">
        <div class="section-heading">
          <div>
            <h2>Documents Analyzed</h2>
            <p>This result was generated using the following documents.</p>
          </div>
        </div>

        <div class="analyzed-document-list">
          <div class="analyzed-document-item">
            <span class="document-label">Resume</span>
            <strong>{{
              selectedResume?.file_name ?? "Resume unavailable"
            }}</strong>
          </div>
          <div class="analyzed-document-item">
            <span class="document-label">Job Description</span>
            <strong>
              {{ selectedJob?.job_title ?? result.job_title }}
              <template v-if="selectedJob?.company_name">
                — {{ selectedJob.company_name }}
              </template>
            </strong>
          </div>
        </div>
      </section>

      <!-- Summary Cards -->
      <section class="summary-grid">
        <div class="summary-card">
          <div class="summary-icon matched">
            <CheckCircle2 :size="20" />
          </div>
          <div>
            <strong>{{ result.matched_count }}</strong>
            <span>Matched Skills</span>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon related">
            <Target :size="20" />
          </div>
          <div>
            <strong>{{ result.related_skill_count }}</strong>
            <span>Related Skills</span>
          </div>
        </div>

        <div class="summary-card">
          <div class="summary-icon missing">
            <AlertCircle :size="20" />
          </div>
          <div>
            <strong>{{ result.missing_count }}</strong>
            <span>Missing Skills</span>
          </div>
        </div>
      </section>

      <!-- Matched Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <h2>Matched Skills</h2>
            <p>Skills found in both your resume and the job requirements.</p>
          </div>
          <span class="count-label">
            {{ result.matched_skills.length }} skills
          </span>
        </div>

        <div v-if="result.matched_skills.length" class="skill-list">
          <div
            v-for="(skill, index) in result.matched_skills"
            :key="`${skill.job_skill}-${index}`"
            class="skill-row"
          >
            <div class="skill-name">
              <CheckCircle2 :size="17" />
              <span>{{ skill.job_skill }}</span>
            </div>

            <div class="skill-meta">
              <span class="match-badge"> {{ skill.match_type }} match </span>
              <span class="skill-type">{{ skill.skill_type }}</span>
            </div>
          </div>
        </div>

        <p v-else class="empty-message">No matched skills found.</p>
      </section>

      <!-- Related Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <h2>Related Skills</h2>
            <p>
              Your existing skills may help you learn these job requirements.
            </p>
          </div>
        </div>

        <div
          v-for="(skill, index) in result.related_skills"
          :key="`${skill.resume_skill}-${skill.job_skill}-${index}`"
          class="related-row"
        >
          <div>
            <strong>{{ skill.resume_skill }}</strong>
            <ArrowRight :size="16" />
            <strong>{{ skill.job_skill }}</strong>
          </div>
          <p>{{ skill.description }}</p>
          <span class="similarity-label">
            Similarity: {{ (skill.similarity_score * 100).toFixed(1) }}%
          </span>
        </div>

        <p v-if="!result.related_skills.length" class="empty-message">
          No related skills found.
        </p>
      </section>

      <!-- Missing Skills -->
      <section class="content-card">
        <div class="section-heading">
          <div>
            <h2>Skills to Develop</h2>
            <p>
              Skills required or preferred by the employer that were not found
              in your resume.
            </p>
          </div>
          <span class="count-label">
            {{ result.missing_skills.length }} skills
          </span>
        </div>

        <div class="skill-list">
          <div
            v-for="skill in result.missing_skills"
            :key="skill.normalized_name"
            class="skill-row"
          >
            <div class="skill-name missing-name">
              <AlertCircle :size="17" />
              <span>{{ skill.skill_name }}</span>
            </div>

            <div class="skill-meta">
              <span
                :class="
                  skill.skill_type === 'required'
                    ? 'required-badge'
                    : 'preferred-badge'
                "
              >
                {{ skill.skill_type }}
              </span>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.matching-page {
  max-width: 1100px;
  margin: 0 auto;
  padding-bottom: 40px;
}

.page-header {
  margin-bottom: 28px;
}

.eyebrow {
  margin-bottom: 8px;
  color: var(--color-terracotta);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.8px;
}

.page-header h1 {
  margin: 0 0 8px;
  color: var(--color-espresso);
  font-size: 34px;
}

.page-description {
  color: var(--color-warm-taupe);
  font-size: 14px;
}

.match-overview {
  display: flex;
  align-items: center;
  gap: 35px;
  padding: 30px;
  background: white;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
}

.score-section {
  flex-shrink: 0;
}

.score-circle {
  width: 160px;
  height: 160px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: conic-gradient(
    var(--color-terracotta) var(--score),
    var(--color-sandstone) var(--score)
  );
}

.score-inner {
  width: 132px;
  height: 132px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  background: white;
}

.score-inner strong {
  color: var(--color-espresso);
  font-size: 34px;
}

.score-inner span {
  color: var(--color-warm-taupe);
  font-size: 12px;
}

.score-details {
  flex: 1;
  min-width: 0;
}

.result-label {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--color-sage);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1px;
}

.score-details h2 {
  margin: 12px 0 5px;
  color: var(--color-espresso);
  font-size: 25px;
}

.score-details p {
  color: var(--color-warm-taupe);
  font-size: 13px;
}

.score-progress {
  height: 9px;
  margin-top: 22px;
  overflow: hidden;
  border-radius: 20px;
  background: var(--color-sandstone);
}

.score-progress-fill {
  height: 100%;
  border-radius: 20px;
  background: var(--color-terracotta);
}

.score-caption {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  margin-top: 9px;
  color: var(--color-warm-taupe);
  font-size: 11px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin: 22px 0;
}

.summary-card {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 20px;
  border: 1px solid var(--color-sandstone);
  border-radius: 14px;
  background: white;
}

.summary-icon {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 12px;
}

.summary-icon.matched {
  color: var(--color-sage);
  background: #edf4ed;
}

.summary-icon.related {
  color: var(--color-ochre);
  background: #fbf2df;
}

.summary-icon.missing {
  color: var(--color-clay-rose);
  background: #faeeee;
}

.summary-card strong,
.summary-card span {
  display: block;
}

.summary-card strong {
  color: var(--color-espresso);
  font-size: 24px;
}

.summary-card span {
  color: var(--color-warm-taupe);
  font-size: 11px;
}

.content-card {
  margin-bottom: 20px;
  padding: 24px;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
  background: white;
}

.analyzed-documents {
  margin-top: 20px;
}

.analyzed-document-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.analyzed-document-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
  padding: 14px;
  border-radius: 12px;
  background: #fcf8f2;
}

.document-label {
  color: var(--color-warm-taupe);
  font-size: 11px;
}

.analyzed-document-item strong {
  overflow-wrap: anywhere;
  color: var(--color-espresso);
  font-size: 13px;
}

.section-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 20px;
}

.section-heading h2 {
  margin: 0 0 5px;
  color: var(--color-espresso);
  font-size: 21px;
}

.section-heading p {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 12px;
  line-height: 1.6;
}

.count-label {
  padding: 5px 10px;
  border-radius: 20px;
  color: var(--color-sienna);
  background: #f8e9e2;
  font-size: 11px;
  white-space: nowrap;
}

.skill-list {
  display: flex;
  flex-direction: column;
}

.skill-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
  padding: 13px 0;
  border-bottom: 1px solid #f0ece7;
}

.skill-row:last-child {
  border-bottom: none;
}

.skill-name {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--color-sage);
  font-size: 13px;
  font-weight: 700;
}

.missing-name {
  color: var(--color-clay-rose);
}

.skill-meta {
  display: flex;
  align-items: center;
  gap: 9px;
}

.match-badge,
.required-badge,
.preferred-badge {
  padding: 5px 9px;
  border-radius: 20px;
  font-size: 10px;
  font-weight: 700;
}

.match-badge {
  color: var(--color-sage);
  background: #edf4ed;
}

.required-badge {
  color: var(--color-clay-rose);
  background: #faeeee;
}

.preferred-badge {
  color: #94691f;
  background: #fbf2df;
}

.skill-type {
  color: var(--color-warm-taupe);
  font-size: 11px;
  text-transform: capitalize;
}

.related-row {
  padding: 15px;
  margin-bottom: 10px;
  border-radius: 12px;
  background: #fcf8f2;
}

.related-row > div {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--color-espresso);
  font-size: 13px;
}

.related-row > div svg {
  color: var(--color-ochre);
}

.related-row p {
  margin: 9px 0;
  color: var(--color-warm-taupe);
  font-size: 12px;
  line-height: 1.6;
}

.similarity-label {
  color: var(--color-sienna);
  font-size: 11px;
  font-weight: 700;
}

.empty-message {
  color: var(--color-warm-taupe);
  font-size: 13px;
}

.state-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 280px;
  padding: 30px;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
  background: white;
  text-align: center;
}

.state-card h2 {
  margin: 0;
  color: var(--color-espresso);
  font-size: 21px;
}

.state-card p {
  max-width: 450px;
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 13px;
  line-height: 1.7;
}

.error-state > svg {
  color: var(--color-clay-rose);
}

.loading-spinner {
  width: 36px;
  height: 36px;
  border: 3px solid var(--color-sandstone);
  border-top-color: var(--color-terracotta);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

.primary-button {
  margin-top: 8px;
  padding: 10px 18px;
  border: none;
  border-radius: var(--radius-button);
  background: var(--color-terracotta);
  color: white;
  font-weight: 700;
  cursor: pointer;
}
.selection-card {
  margin-bottom: 24px;
  padding: 24px;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
  background: white;
}

.selection-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 15px;
  margin-bottom: 22px;
}

.selection-heading h2 {
  margin: 0 0 6px;
  color: var(--color-espresso);
  font-size: 21px;
}

.selection-heading p {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 12px;
  line-height: 1.6;
}

.auto-badge {
  flex-shrink: 0;
  padding: 6px 10px;
  border-radius: 20px;
  color: var(--color-sage);
  background: #edf4ed;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.selection-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 9px;
  min-width: 0;
}

.field-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  color: var(--color-espresso);
  font-size: 13px;
  font-weight: 700;
}

.field-count {
  color: var(--color-warm-taupe);
  font-size: 11px;
  font-weight: 400;
}

.select-input {
  width: 100%;
  min-height: 46px;
  padding: 10px 12px;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-button);
  outline: none;
  background: white;
  color: var(--color-espresso);
  font-family: inherit;
  font-size: 13px;
  cursor: pointer;
}

.select-input:focus {
  border-color: var(--color-terracotta);
}

.select-input:disabled {
  background: #f5f2ed;
  cursor: not-allowed;
  opacity: 0.7;
}

.selection-meta {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 11px;
}

.selection-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 15px;
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid #f0ece7;
}

.selection-hint {
  display: flex;
  align-items: center;
  gap: 7px;
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 11px;
}

.selection-hint svg {
  color: var(--color-terracotta);
  flex-shrink: 0;
}

.selection-actions .primary-button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.primary-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 700px) {
  .selection-grid,
  .analyzed-document-list {
    grid-template-columns: 1fr;
  }

  .selection-heading {
    flex-direction: column;
  }

  .selection-actions {
    align-items: stretch;
    flex-direction: column;
  }

  .selection-actions .primary-button {
    width: 100%;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 700px) {
  .match-overview {
    flex-direction: column;
    align-items: flex-start;
    padding: 22px;
  }

  .score-section {
    align-self: center;
  }

  .summary-grid {
    grid-template-columns: 1fr;
  }

  .skill-row {
    align-items: flex-start;
    flex-direction: column;
  }

  .skill-meta {
    flex-wrap: wrap;
  }

  .content-card {
    padding: 18px;
  }
}
</style>
