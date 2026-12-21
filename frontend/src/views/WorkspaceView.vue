<script setup lang="ts">
import { ref } from "vue";
import type { AxiosError } from "axios";
import { useRouter } from "vue-router";

import { uploadResume } from "../services/resume";
import { createJob } from "../services/job";

import type { ResumeResponse } from "../types/resume";
import type { JobResponse } from "../types/job";

const selectedFile = ref<File | null>(null);
const resumeResult = ref<ResumeResponse | null>(null);
const jobResult = ref<JobResponse | null>(null);

const jobTitle = ref("");
const companyName = ref("");
const jobDescription = ref("");

const isUploading = ref(false);
const isCreatingJob = ref(false);

const resumeError = ref("");
const jobError = ref("");
const successMessage = ref("");

function handleFileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];

  resumeError.value = "";
  resumeResult.value = null;

  if (!file) {
    selectedFile.value = null;
    return;
  }

  if (file.type !== "application/pdf") {
    resumeError.value = "Please select a PDF file.";
    selectedFile.value = null;
    input.value = "";
    return;
  }

  if (file.size > 5 * 1024 * 1024) {
    resumeError.value = "File size must not exceed 5 MB.";
    selectedFile.value = null;
    input.value = "";
    return;
  }

  selectedFile.value = file;
}

const router = useRouter();
function goToMatching() {
  router.push({ name: "matching" });
}

async function handleResumeUpload() {
  if (!selectedFile.value) {
    resumeError.value = "Please select a resume PDF first.";
    return;
  }

  isUploading.value = true;
  resumeError.value = "";
  resumeResult.value = null;
  successMessage.value = "";

  try {
    resumeResult.value = await uploadResume(selectedFile.value);
    successMessage.value = "Resume uploaded and analyzed successfully.";
  } catch (error) {
    const axiosError = error as AxiosError<{ detail?: string }>;
    resumeError.value =
      axiosError.response?.data?.detail ||
      "Unable to upload resume. Please try again.";
  } finally {
    isUploading.value = false;
  }
}

async function handleCreateJob() {
  jobError.value = "";
  jobResult.value = null;
  successMessage.value = "";

  if (
    !jobTitle.value.trim() ||
    !companyName.value.trim() ||
    !jobDescription.value.trim()
  ) {
    jobError.value = "Please fill in all job information.";
    return;
  }

  isCreatingJob.value = true;

  try {
    jobResult.value = await createJob({
      job_title: jobTitle.value.trim(),
      company_name: companyName.value.trim(),
      description: jobDescription.value.trim(),
    });

    successMessage.value = "Job description saved successfully.";
  } catch (error) {
    const axiosError = error as AxiosError<{ detail?: string }>;
    jobError.value =
      axiosError.response?.data?.detail ||
      "Unable to save job description. Please try again.";
  } finally {
    isCreatingJob.value = false;
  }
}

function formatDate(date: string) {
  return new Date(date).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}
</script>

<template>
  <div class="workspace-page">
    <header class="page-header">
      <div>
        <span class="eyebrow">GET STARTED</span>
        <h1>Your Workspace</h1>
        <p class="page-description">
          Upload your resume and add a job description to discover how well your
          skills match the role.
        </p>
      </div>
    </header>

    <div v-if="successMessage" class="success-message">
      {{ successMessage }}
    </div>

    <div class="workspace-grid">
      <!-- Resume Upload -->
      <section class="workspace-card">
        <div class="card-heading">
          <div class="section-icon resume-icon">CV</div>
          <div>
            <h2>Your Resume</h2>
            <p>Upload your latest resume in PDF format.</p>
          </div>
        </div>

        <div class="upload-area">
          <div class="upload-symbol">↑</div>
          <h3>Upload your resume</h3>
          <p>PDF files only · Maximum 5 MB</p>

          <label class="file-button">
            Choose PDF file
            <input
              type="file"
              accept=".pdf,application/pdf"
              @change="handleFileChange"
            />
          </label>

          <div v-if="selectedFile" class="selected-file">
            <span>📄</span>
            <span class="file-name">{{ selectedFile.name }}</span>
          </div>
        </div>

        <p v-if="resumeError" class="error-message">
          {{ resumeError }}
        </p>

        <button
          class="primary-button"
          :disabled="!selectedFile || isUploading"
          @click="handleResumeUpload"
        >
          <span v-if="isUploading" class="loading-spinner"></span>
          {{ isUploading ? "Analyzing resume..." : "Upload & Analyze Resume" }}
        </button>

        <div v-if="isUploading" class="loading-status">
          <strong>Analyzing your resume...</strong>
          <span>Please wait while we extract your skills and experience.</span>
        </div>

        <div v-if="resumeResult" class="result-section">
          <div class="result-heading">
            <h3>Resume Analysis</h3>
            <span class="result-tag">Completed</span>
          </div>

          <div class="info-item">
            <span class="info-label">Candidate</span>
            <strong>{{ resumeResult.analysis.full_name }}</strong>
          </div>

          <div class="info-item">
            <span class="info-label">Resume ID</span>
            <strong>#{{ resumeResult.id }}</strong>
          </div>

          <div class="info-item">
            <span class="info-label">Uploaded</span>
            <strong>{{ formatDate(resumeResult.created_at) }}</strong>
          </div>

          <div class="skills-heading">
            <h3>Extracted Skills</h3>
            <span>{{ resumeResult.analysis.skills.length }} skills</span>
          </div>

          <div class="skill-list">
            <span
              v-for="skill in resumeResult.analysis.skills"
              :key="skill.normalized_name"
              class="skill-chip"
            >
              {{ skill.skill_name }}
            </span>
          </div>

          <div class="summary-block">
            <h3>Experience Summary</h3>
            <p>{{ resumeResult.analysis.experience_summary }}</p>
          </div>

          <div class="summary-block">
            <h3>Education Summary</h3>
            <p>{{ resumeResult.analysis.education_summary }}</p>
          </div>
        </div>
      </section>

      <!-- Job Description -->
      <section class="workspace-card">
        <div class="card-heading">
          <div class="section-icon job-icon">JD</div>
          <div>
            <h2>Target Job</h2>
            <p>Tell us about the position you are interested in.</p>
          </div>
        </div>

        <form class="job-form" @submit.prevent="handleCreateJob">
          <div class="form-group">
            <label for="job-title">Job Title</label>
            <input
              id="job-title"
              v-model="jobTitle"
              type="text"
              placeholder="e.g. Junior Backend Developer"
            />
          </div>

          <div class="form-group">
            <label for="company-name">Company Name</label>
            <input
              id="company-name"
              v-model="companyName"
              type="text"
              placeholder="e.g. ABC Company"
            />
          </div>

          <div class="form-group">
            <label for="job-description">Job Description</label>
            <textarea
              id="job-description"
              v-model="jobDescription"
              rows="10"
              placeholder="Paste the full job description here..."
            ></textarea>
          </div>

          <p v-if="jobError" class="error-message">
            {{ jobError }}
          </p>

          <button
            type="submit"
            class="primary-button"
            :disabled="isCreatingJob"
          >
            <span v-if="isCreatingJob" class="loading-spinner"></span>
            {{
              isCreatingJob
                ? "Analyzing job description..."
                : "Save Job Description"
            }}
          </button>

          <div v-if="isCreatingJob" class="loading-status">
            <strong>Processing job description...</strong>
            <span
              >We are identifying the skills required for this position.</span
            >
          </div>
        </form>

        <div v-if="jobResult" class="result-section">
          <div class="result-heading">
            <h3>Job Saved</h3>
            <span class="result-tag">Completed</span>
          </div>

          <div class="info-item">
            <span class="info-label">Job ID</span>
            <strong>#{{ jobResult.id }}</strong>
          </div>

          <div class="info-item">
            <span class="info-label">Position</span>
            <strong>{{ jobResult.job_title }}</strong>
          </div>

          <div class="info-item">
            <span class="info-label">Company</span>
            <strong>{{ jobResult.company_name }}</strong>
          </div>

          <div class="summary-block">
            <h3>Job Description</h3>
            <p>{{ jobResult.description }}</p>
          </div>
        </div>
      </section>
    </div>
    <div class="matching-action">
      <div>
        <h2>Ready to analyze your match?</h2>
        <p>Compare your resume with your target job requirements.</p>
      </div>

      <button
        class="primary-button"
        :disabled="!resumeResult || !jobResult"
        @click="goToMatching"
      >
        Run Matching
        <span>→</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.workspace-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 12px 0 40px;
}

.page-header {
  margin-bottom: 28px;
}

.eyebrow {
  color: var(--color-terracotta);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.8px;
}

.page-header h1 {
  margin: 7px 0;
  font-size: 34px;
}

.page-description {
  max-width: 650px;
  color: var(--color-warm-taupe);
  line-height: 1.7;
}

.workspace-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 22px;
  align-items: start;
}

.workspace-card,
.next-step-card {
  padding: 26px;
  background: white;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
}

.card-heading {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 24px;
}

.card-heading h2 {
  margin: 0 0 4px;
  font-size: 23px;
}

.card-heading p {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 13px;
}

.section-icon {
  width: 46px;
  height: 46px;
  display: grid;
  place-items: center;
  border-radius: 13px;
  font-weight: 700;
}

.resume-icon {
  color: var(--color-sienna);
  background: #f8e9e2;
}

.job-icon {
  color: var(--color-sage);
  background: #eaf1e9;
}

.upload-area {
  min-height: 235px;
  padding: 25px 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  border: 1.5px dashed #d8b9aa;
  border-radius: 13px;
  background: #fcf8f5;
}

.upload-symbol {
  width: 48px;
  height: 48px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #f3dfd5;
  color: var(--color-sienna);
  font-size: 28px;
}

.upload-area h3 {
  margin: 12px 0 4px;
  font-size: 19px;
}

.upload-area p {
  margin: 0 0 15px;
  color: var(--color-warm-taupe);
  font-size: 12px;
}

.file-button {
  padding: 9px 17px;
  color: white;
  background: var(--color-terracotta);
  border-radius: var(--radius-button);
  font-size: 13px;
  cursor: pointer;
}

.file-button input {
  display: none;
}

.selected-file {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 15px;
  max-width: 100%;
  font-size: 12px;
}

.file-name {
  overflow-wrap: anywhere;
}

.job-form {
  display: flex;
  flex-direction: column;
  gap: 17px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.form-group label {
  font-size: 13px;
  font-weight: 700;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 11px 13px;
  border: 1px solid var(--color-sandstone);
  border-radius: 9px;
  outline: none;
  color: var(--color-espresso);
  background: #fff;
  font-size: 13px;
}

.form-group input:focus,
.form-group textarea:focus {
  border-color: var(--color-terracotta);
}

.form-group textarea {
  resize: vertical;
  line-height: 1.6;
}

.primary-button {
  width: 100%;
  margin-top: 18px;
  padding: 12px 16px;
  border: none;
  border-radius: var(--radius-button);
  background: var(--color-terracotta);
  color: white;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s;
}

.primary-button:hover:not(:disabled) {
  background: var(--color-sienna);
}

.primary-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.error-message {
  margin: 12px 0 0;
  color: var(--color-clay-rose);
  font-size: 13px;
}

.success-message {
  margin-bottom: 18px;
  padding: 12px 15px;
  border-radius: 9px;
  color: var(--color-sage);
  background: #edf4ed;
  font-size: 13px;
}

.result-section {
  margin-top: 25px;
  padding-top: 22px;
  border-top: 1px solid var(--color-sandstone);
}

.result-heading,
.skills-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-bottom: 17px;
}

.result-heading h3,
.skills-heading h3 {
  margin: 0;
  font-size: 19px;
}

.result-tag {
  padding: 5px 9px;
  border-radius: 20px;
  color: var(--color-sage);
  background: #edf4ed;
  font-size: 11px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid #f0ece7;
  font-size: 12px;
}

.info-label {
  color: var(--color-warm-taupe);
}

.info-item strong {
  text-align: right;
  overflow-wrap: anywhere;
}

.skills-heading {
  margin-top: 22px;
}

.skills-heading span {
  color: var(--color-warm-taupe);
  font-size: 12px;
}

.skill-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.skill-chip {
  padding: 6px 10px;
  border-radius: 20px;
  color: var(--color-sienna);
  background: #f8e9e2;
  font-size: 11px;
}

.summary-block {
  margin-top: 20px;
}

.summary-block h3 {
  margin: 0 0 7px;
  font-size: 16px;
}

.summary-block p {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 12px;
  line-height: 1.8;
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.primary-button {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
}

.loading-spinner {
  width: 17px;
  height: 17px;
  border: 2px solid rgba(255, 255, 255, 0.4);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  flex-shrink: 0;
}

.loading-status {
  display: flex;
  flex-direction: column;
  gap: 5px;
  margin-top: 13px;
  padding: 13px;
  border-radius: 10px;
  background: #fcf4ef;
  color: var(--color-sienna);
  font-size: 12px;
}

.loading-status span {
  color: var(--color-warm-taupe);
  line-height: 1.6;
}
.matching-action {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-top: 22px;
  padding: 24px;
  border: 1px solid var(--color-sandstone);
  border-radius: var(--radius-card);
  background: white;
}

.matching-action h2 {
  margin: 0 0 5px;
  font-size: 21px;
}

.matching-action p {
  margin: 0;
  color: var(--color-warm-taupe);
  font-size: 12px;
}

.matching-action .primary-button {
  display: flex;
  align-items: center;
  gap: 10px;
  width: auto;
  margin: 0;
  white-space: nowrap;
}

.matching-action .primary-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

@media (max-width: 600px) {
  .matching-action {
    align-items: stretch;
    flex-direction: column;
  }

  .matching-action .primary-button {
    justify-content: center;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 900px) {
  .workspace-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 600px) {
  .workspace-page {
    padding-top: 5px;
  }

  .page-header h1 {
    font-size: 29px;
  }

  .workspace-card,
  .next-step-card {
    padding: 18px;
  }
}
</style>
