import type { Feed, Article, ArticleDetail, FeedPreview, Settings, Stats } from '../types';

const API_BASE = '/api';

async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });
  
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }
  
  return response.json();
}

// Feeds API
export const feedsApi = {
  list: () => fetchApi<Feed[]>('/feeds'),
  
  get: (id: number) => fetchApi<Feed>(`/feeds/${id}`),
  
  create: (data: { url: string; title?: string; description?: string; fetch_interval?: number }) =>
    fetchApi<Feed>('/feeds', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  
  update: (id: number, data: Partial<Feed>) =>
    fetchApi<Feed>(`/feeds/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  delete: (id: number) =>
    fetchApi<{ message: string }>(`/feeds/${id}`, { method: 'DELETE' }),
  
  fetch: (id: number) =>
    fetchApi<{ message: string; new_articles: number }>(`/feeds/${id}/fetch`, { method: 'POST' }),
  
  preview: (url: string) =>
    fetchApi<FeedPreview>('/feeds/preview?url=' + encodeURIComponent(url)),
  
  importOpml: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return fetch(`${API_BASE}/feeds/import-opml`, {
      method: 'POST',
      body: formData,
    }).then(r => r.json());
  },
};

// Articles API
export const articlesApi = {
  list: (params?: { feed_id?: number; status?: string; search?: string; page?: number; limit?: number }) => {
    const searchParams = new URLSearchParams();
    if (params?.feed_id) searchParams.set('feed_id', String(params.feed_id));
    if (params?.status) searchParams.set('status', params.status);
    if (params?.search) searchParams.set('search', params.search);
    if (params?.page) searchParams.set('page', String(params.page));
    if (params?.limit) searchParams.set('limit', String(params.limit));
    const query = searchParams.toString();
    return fetchApi<Article[]>(`/articles${query ? '?' + query : ''}`);
  },
  
  recent: (limit = 10) => fetchApi<Article[]>(`/articles/recent?limit=${limit}`),
  
  get: (id: number) => fetchApi<ArticleDetail>(`/articles/${id}`),
  
  getContent: (id: number) => fetchApi<{ content: string }>(`/articles/${id}/content`),
  
  summarize: (id: number) =>
    fetchApi<{ message: string; summary_id: number }>(`/articles/${id}/summarize`, { method: 'POST' }),
};

// Settings API
export const settingsApi = {
  get: () => fetchApi<Settings>('/settings'),
  
  update: (data: Partial<Settings>) =>
    fetchApi<Settings>('/settings', {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  
  getStats: () => fetchApi<Stats>('/settings/stats'),
  
  testWebhook: (url: string) =>
    fetchApi<{ success: boolean }>('/settings/test-webhook?webhook_url=' + encodeURIComponent(url)),
  
  export: () => fetchApi<unknown>('/settings/export'),
};

// Fetch all feeds
export const fetchAll = () =>
  fetchApi<{ feeds_fetched: number; new_articles: number; errors: unknown[] }>('/fetch-all', { method: 'POST' });
