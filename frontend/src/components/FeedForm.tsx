import { useState } from 'react';
import type { FeedPreview } from '../types';
import { feedsApi } from '../api/client';

interface FeedFormProps {
  onSuccess: () => void;
}

export default function FeedForm({ onSuccess }: FeedFormProps) {
  const [url, setUrl] = useState('');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [fetchInterval, setFetchInterval] = useState(60);
  const [preview, setPreview] = useState<FeedPreview | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const handlePreview = async () => {
    if (!url) return;
    setLoading(true);
    setError('');
    try {
      const data = await feedsApi.preview(url);
      setPreview(data);
      setTitle(data.title);
      setDescription(data.description || '');
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to preview feed');
    } finally {
      setLoading(false);
    }
  };
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      await feedsApi.create({
        url,
        title: title || undefined,
        description: description || undefined,
        fetch_interval: fetchInterval,
      });
      onSuccess();
      setUrl('');
      setTitle('');
      setDescription('');
      setPreview(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to add feed');
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="block text-sm text-dark-muted mb-1">RSS URL</label>
        <div className="flex gap-2">
          <input
            type="url"
            value={url}
            onChange={e => setUrl(e.target.value)}
            placeholder="https://example.com/feed.xml"
            className="flex-1 bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
            required
          />
          <button
            type="button"
            onClick={handlePreview}
            disabled={!url || loading}
            className="px-4 py-2 bg-dark-border hover:bg-dark-border/70 rounded-lg disabled:opacity-50"
          >
            Preview
          </button>
        </div>
      </div>
      
      {preview && (
        <div className="bg-dark-bg rounded-lg p-4 space-y-3">
          <h4 className="font-medium">Recent Articles</h4>
          {preview.recent_articles.map((article, i) => (
            <div key={i} className="text-sm">
              <a href={article.url} target="_blank" rel="noopener noreferrer" className="text-blue-400 hover:underline">
                {article.title}
              </a>
            </div>
          ))}
        </div>
      )}
      
      <div>
        <label className="block text-sm text-dark-muted mb-1">Title</label>
        <input
          type="text"
          value={title}
          onChange={e => setTitle(e.target.value)}
          className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
        />
      </div>
      
      <div>
        <label className="block text-sm text-dark-muted mb-1">Description</label>
        <textarea
          value={description}
          onChange={e => setDescription(e.target.value)}
          rows={2}
          className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
        />
      </div>
      
      <div>
        <label className="block text-sm text-dark-muted mb-1">Fetch Interval (minutes)</label>
        <select
          value={fetchInterval}
          onChange={e => setFetchInterval(Number(e.target.value))}
          className="bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
        >
          <option value={15}>15 minutes</option>
          <option value={30}>30 minutes</option>
          <option value={60}>1 hour</option>
          <option value={120}>2 hours</option>
          <option value={1440}>Daily</option>
        </select>
      </div>
      
      {error && <p className="text-red-400 text-sm">{error}</p>}
      
      <button
        type="submit"
        disabled={loading || !url}
        className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded-lg disabled:opacity-50"
      >
        {loading ? 'Adding...' : 'Add Feed'}
      </button>
    </form>
  );
}
