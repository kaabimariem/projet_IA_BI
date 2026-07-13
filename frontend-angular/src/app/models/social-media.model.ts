export interface SentimentData {
  positive: number;
  negative: number;
  neutral: number;
}

export interface EmotionData {
  happy: number;
  angry: number;
  sad: number;
  neutral: number;
}

export interface HashtagData {
  hashtag: string;
  count: number;
}

export interface EngagementData {
  total_posts: number;
  likes: number;
  comments: number;
  shares: number;
  average_engagement: number;
}

export interface PlatformEngagementData {
  name: string;
  likes: number;
  comments: number;
  shares: number;
  score: number;
}

export interface PredictResponse {
  sentiment: string;
  confidence: number;
}
