export type BoundingBox = {
  x: number;
  y: number;
  width: number;
  height: number;
};

export type VideoMetadata = {
  id: string;
  original_name: string;
  width: number;
  height: number;
  fps: number;
  frame_count: number;
  duration: number;
  preview_url: string;
};

export type Observation = {
  code: string;
  level: "positive" | "attention" | "unavailable";
  title: string;
  detail: string;
  timestamp: number;
  measured: number | null;
  threshold: number | null;
};

export type RepResult = {
  number: number;
  start_time: number;
  bottom_time: number;
  end_time: number;
  confidence: number;
  metrics: Record<string, number | null>;
  observations: Observation[];
  evidence_image: string | null;
};

export type AnalysisReport = {
  config_version: string;
  duration: number;
  fps: number;
  frame_count: number;
  visible_side: "left" | "right";
  confidence: number;
  rep_count: number;
  reps: RepResult[];
  summary: Observation[];
  unavailable: string[];
  warnings: string[];
};

export type AnalysisJob = {
  id: string;
  video_id: string;
  status: "queued" | "processing" | "completed" | "failed";
  progress: number;
  message: string;
  error: string | null;
  report: AnalysisReport | null;
  artifacts?: {
    video_url: string;
    evidence_base_url: string;
  };
};

