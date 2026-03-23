export interface Feed {
  id: number;
  title: string;
  url: string;
  description?: string;
  fetch_interval: number;
  enabled: boolean;
  created_at: string;
  updated_at: string;
  article_count: number;
}

export interface Article {
  id: number;
  feed_id: number;
  feed_title?: string;
  title: string;
  url: string;
  author?: string;
  published_at?: string;
  summary_level: string;
  needs_summarize: boolean;
  has_summary: boolean;
  created_at: string;
}

export interface ArticleDetail extends Article {
  content?: string;
  summarized_at?: string;
  summary?: Summary;
}

export interface Summary {
  id: number;
  summary_text: string;
  key_points: string | string[];
  model: string;
  tokens_used: number;
  created_at: string;
}

export interface FeedPreview {
  title: string;
  url: string;
  description?: string;
  recent_articles: Array<{
    title: string;
    url: string;
    published: string;
  }>;
}

export interface Settings {
  discord_webhook_url: string;
  discord_trigger_emoji: string;
  minimax_api_key: string;
  minimax_model: string;
  fetch_concurrency: number;
  fetch_timeout: number;
}

export interface Stats {
  feed_count: number;
  article_count: number;
  summary_count: number;
  articles_this_week: number;
}
