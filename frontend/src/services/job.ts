import api from "./api";
import type { JobCreateRequest, JobResponse } from "../types/job";

export async function createJob(data: JobCreateRequest): Promise<JobResponse> {
  const response = await api.post<JobResponse>("/jobs", data);

  return response.data;
}
