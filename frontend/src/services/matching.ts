import api from "./api";
import type { MatchingResponse } from "../types/matching";

export async function getLatestMatchingResult(): Promise<MatchingResponse> {
  const response = await api.get<MatchingResponse>("/matching/latest");

  return response.data;
}
