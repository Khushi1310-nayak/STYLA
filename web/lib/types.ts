export type WardrobeItem = {
  id: string;
  label: string;
  category: string;
  color: string;
  season_tags: string[];
  formality: number;
  image_path: string | null;
};

export type OutfitCandidate = {
  desc: string;
  score: number;
  items: string[];
  accessory_suggestion: string;
  makeup?: string;
  hair?: string;
  rationale?: string;
};

export type Evaluation = {
  ranked: { desc: string; score: number; verdict: string; rationale: string }[];
  winner: string | null;
  confidence: number;
  source: "llm" | "heuristic";
};

export type WardrobeScanDraft = {
  label: string;
  category: string;
  color: string;
  season_tags: string[];
  formality: number;
  confidence: number;
  image_path: string;
};

export type UserProfile = {
  user_id: string;
  preferred_colors: string[];
  disliked_items: string[];
  body_shape: string | null;
  wardrobe_size: number;
};

export type HistoryEntry = {
  outfit_id: number;
  event_type: string;
  temp_c: number | null;
  created_at: string;
  candidates: OutfitCandidate[];
  evaluation: Evaluation;
};

export type StylizeResponse = {
  outfit_id: number;
  final_recommendations: OutfitCandidate[];
  evaluation: Evaluation;
  weather: {
    location: string;
    temp_c: number;
    season_tags: string[];
    source: string;
  };
  trends: { trends: string[]; notes?: string; source: string };
};
