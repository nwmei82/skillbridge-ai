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

export interface SkillGap {
  skill_name: string;
  category: string;
  skill_type: string;
  importance: number;
  priority: string;
  learning_guidance: string;
}

export interface RelatedSkillInsight {
  existing_skill: string;
  target_skill: string;
  relationship: string;
  description: string;
  similarity_score: number;
  message: string;
}

export interface SkillGapAnalysis {
  total_gap_count: number;
  required_gap_count: number;
  preferred_gap_count: number;
  required_gaps: SkillGap[];
  preferred_gaps: SkillGap[];
  prioritized_gaps: SkillGap[];
  related_skill_insights: RelatedSkillInsight[];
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
  skill_gap_analysis: SkillGapAnalysis;
  learning_roadmap: LearningRoadmap;
}

export interface RoadmapRelatedSkill {
  existing_skill: string;
  relationship: string;
  description: string;
  learning_note: string;
}

export interface LearningStep {
  step: number;
  skill_name: string;
  skill_type: string;
  priority: string;
  importance: number;
  category: string;
  learning_objective: string;
  topics: string[];
  practice_task: string;
  related_skills: RoadmapRelatedSkill[];
}

export interface LearningRoadmap {
  total_learning_steps: number;
  required_step_count: number;
  preferred_step_count: number;
  learning_steps: LearningStep[];
}
