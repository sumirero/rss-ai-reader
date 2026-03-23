import { useEffect, useState, useRef } from 'react';
import FeedForm from '../components/FeedForm';
import { feedsApi } from '../api/client';
import type { Feed } from '../types';

export default function Feeds() {
  const [feeds, setFeeds] = useState<Feed[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  useEffect(() => {
    loadFeeds();
  }, []);
  
  const loadFeeds = async () => {
    setLoading(true);
    try {
      const data = await feedsApi.list();
      setFeeds(data);
    } catch (e) {
      console.error('Failed to load feeds:', e);
    } finally {
      setLoading(false);
    }
  };
  
  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this feed?')) return;
    try {
      await feedsApi.delete(id);
      await loadFeeds();
    } catch (e) {
      console.error('Failed to delete feed:', e);
    }
  };
  
  const handleFetch = async (id: number) => {
    try {
      await feedsApi.fetch(id);
      await loadFeeds();
    } catch (e) {
      console.error('Failed to fetch feed:', e);
    }
  };
  
  const handleImportOpml = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    
    try {
      await feedsApi.importOpml(file);
      await loadFeeds();
    } catch (e) {
      console.error('Failed to import OPML:', e);
    }
    
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full"></div>
      </div>
    );
  }
  
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">RSS Feeds</h1>
        <div className="flex gap-2">
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleImportOpml}
            accept=".opml"
            className="hidden"
          />
          <button
            onClick={() => fileInputRef.current?.click()}
            className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-dark-muted"
          >
            Import OPML
          </button>
          <button
            onClick={() => setShowAddForm(true)}
            className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
          >
            + Add Feed
          </button>
        </div>
      </div>
      
      {/* Add Form */}
      {showAddForm && (
        <div className="bg-dark-card rounded-lg p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-medium">Add New Feed</h2>
            <button
              onClick={() => setShowAddForm(false)}
              className="text-dark-muted hover:text-dark-text"
            >
              Cancel
            </button>
          </div>
          <FeedForm onSuccess={() => {
            setShowAddForm(false);
            loadFeeds();
          }} />
        </div>
      )}
      
      {/* Feeds Table */}
      {feeds.length === 0 ? (
        <div className="bg-dark-card rounded-lg p-8 text-center text-dark-muted">
          <p className="text-lg mb-2">No feeds yet</p>
          <p className="text-sm">Add your first RSS feed to get started</p>
        </div>
      ) : (
        <div className="bg-dark-card rounded-lg overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="text-left text-dark-muted text-sm border-b border-dark-border">
                <th className="p-4 font-medium">Name</th>
                <th className="p-4 font-medium">URL</th>
                <th className="p-4 font-medium">Interval</th>
                <th className="p-4 font-medium">Articles</th>
                <th className="p-4 font-medium">Status</th>
                <th className="p-4 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {feeds.map(feed => (
                <tr key={feed.id} className="border-b border-dark-border/50 hover:bg-dark-bg/50">
                  <td className="p-4">
                    <span className="font-medium">{feed.title}</span>
                    {feed.description && (
                      <p className="text-sm text-dark-muted truncate max-w-xs">{feed.description}</p>
                    )}
                  </td>
                  <td className="p-4">
                    <a
                      href={feed.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-blue-400 hover:text-blue-300 truncate max-w-xs block"
                    >
                      {feed.url}
                    </a>
                  </td>
                  <td className="p-4 text-sm text-dark-muted">
                    {feed.fetch_interval < 60
                      ? `${feed.fetch_interval} min`
                      : `${feed.fetch_interval / 60} hour${feed.fetch_interval > 60 ? 's' : ''}`}
                  </td>
                  <td className="p-4 text-sm">{feed.article_count}</td>
                  <td className="p-4">
                    <span className={`px-2 py-1 text-xs rounded ${
                      feed.enabled
                        ? 'bg-green-500/20 text-green-400'
                        : 'bg-red-500/20 text-red-400'
                    }`}>
                      {feed.enabled ? 'Enabled' : 'Disabled'}
                    </span>
                  </td>
                  <td className="p-4">
                    <div className="flex gap-2">
                      <button
                        onClick={() => handleFetch(feed.id)}
                        className="text-sm text-blue-400 hover:text-blue-300"
                      >
                        Fetch
                      </button>
                      <button
                        onClick={() => handleDelete(feed.id)}
                        className="text-sm text-red-400 hover:text-red-300"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
