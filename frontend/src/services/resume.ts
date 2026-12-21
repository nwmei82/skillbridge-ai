import api from "./api";
import type { ResumeResponse, ResumeListItem } from "../types/resume";

export async function uploadResume(file: File): Promise<ResumeResponse> {
  const formData = new FormData();

  formData.append("file", file);

  const response = await api.post<ResumeResponse>("/resumes", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });

  return response.data;
}

// Get all Resumes
export async function getResumes(): Promise<ResumeListItem[]> {
  const response = await api.get<ResumeListItem[]>("/resumes");

  return response.data;
}
