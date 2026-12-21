export interface MatchedSkill {
  resume_skill: string;
  job_skill: string;
  match_type: string;
  similarity_score: number;
  importance: number;
  skill_type: string;
}

export interface RelatedSkill {
  resume_skill: string;
  job_skill: string;
  similarity_score: number;
  importance: number;
  skill_type: string;
  match_type: string;
  category: string;
  relationship: string;
  description: string;
}

export interface MissingSkill {
  skill_name: string;
  normalized_name: string;
  category: string;
  importance: number;
  skill_type: string;
}

export interface MatchingResponse {
  resume_id: number;
  job_id: number;
  job_title: string;
  total_resume_skills: number;
  total_job_skills: number;
  matched_count: number;
  exact_match_count: number;
  alias_match_count: number;
  semantic_match_count: number;
  related_skill_count: number;
  missing_count: number;
  match_percentage: number;
  matched_skills: MatchedSkill[];
  semantic_matches: RelatedSkill[];
  related_skills: RelatedSkill[];
  missing_skills: MissingSkill[];
}
