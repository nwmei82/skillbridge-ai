import api from "./api";
import type { MatchingResponse } from "../types/matching";

export async function getMatchingResult(
  resumeId: number,
  jobId: number,
): Promise<MatchingResponse> {
  const response = await api.get<MatchingResponse>(
    `/matching/${resumeId}/${jobId}`,
  );

  return response.data;
}

// เก็บฟังก์ชันเดิมไว้ เผื่อมีส่วนอื่นเรียกใช้งาน
export async function getLatestMatchingResult(): Promise<MatchingResponse> {
  const response = await api.get<MatchingResponse>("/matching/latest");

  return response.data;
}
