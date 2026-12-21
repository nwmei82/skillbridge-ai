export interface JobCreateRequest {
  job_title: string;
  company_name: string;
  description: string;
}

export interface JobResponse {
  id: number;
  user_id: number;
  job_title: string;
  company_name: string;
  description: string;
  created_at: string;
}

// Response สำหรับ Job List
export interface JobListItem {
  id: number;
  job_title: string;
  company_name: string;
  created_at: string;
}
