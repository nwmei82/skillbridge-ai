import api from "./api";

import type { JobCreateRequest, JobResponse, JobListItem } from "../types/job";

// Create Job Description
export async function createJob(data: JobCreateRequest): Promise<JobResponse> {
  const response = await api.post<JobResponse>("/jobs", data);

  return response.data;
}

// Get all Jobs
export async function getJobs(): Promise<JobListItem[]> {
  const response = await api.get<JobListItem[]>("/jobs");

  return response.data;
}
