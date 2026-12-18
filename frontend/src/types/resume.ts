export interface ResumeSkill {
  skill_name: string;
  normalized_name: string;
  category: string;
  proficiency: string | null;
}

export interface ResumeAnalysis {
  full_name: string;
  skills: ResumeSkill[];
  experience_summary: string;
  education_summary: string;
}

export interface ResumeResponse {
  id: number;
  file_name: string;
  created_at: string;
  analysis: ResumeAnalysis;
}
