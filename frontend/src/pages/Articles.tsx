import { useEffect, useState } from 'react';
import ArticleTable from '../components/ArticleTable';
import { articlesApi, feedsApi } from '../api/client';
import type { Article, Feed } from '../types';

export default function Articles() {
  const [articles, setArticles] = useState<Article[]>([]);
  const [feeds, setFeeds] = useState<Feed[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [filterFeed, setFilterFeed] = useState<number | undefined>();
  const [filterStatus, setFilterStatus] = useState<string | undefined>();
  const [search, setSearch] = useState('');
  
  useEffect(() => {
    loadFeeds();
  }, []);
  
  useEffect(() => {
    loadArticles();
  }, [page, filterFeed, filterStatus, search]);
  
  const loadFeeds = async () => {
    try {
      const data = await feedsApi.list();
      setFeeds(data);
    } catch (e) {
      console.error('Failed to load feeds:', e);
    }
  };
  
  const loadArticles = async () => {
    setLoading(true);
    try {
      const data = await articlesApi.list({
        feed_id: filterFeed,
        status: filterStatus,
        search: search || undefined,
        page,
        limit: 20,
      });
      setArticles(data);
    } catch (e) {
      console.error('Failed to load articles:', e);
    } finally {
      setLoading(false);
    }
  };
  
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    loadArticles();
  };
  
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Articles</h1>
      
      {/* Filters */}
      <div className="flex flex-wrap gap-4">
        <form onSubmit={handleSearch} className="flex-1 min-w-[200px]">
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search articles..."
            className="w-full bg-dark-card border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
        </form>
        
        <select
          value={filterFeed || ''}
          onChange={e => {
            setFilterFeed(e.target.value ? Number(e.target.value) : undefined);
            setPage(1);
          }}
          className="bg-dark-card border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
        >
          <option value="">All Feeds</option>
          {feeds.map(feed => (
            <option key={feed.id} value={feed.id}>{feed.title}</option>
          ))}
        </select>
        
        <select
          value={filterStatus || ''}
          onChange={e => {
            setFilterStatus(e.target.value || undefined);
            setPage(1);
          }}
          className="bg-dark-card border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
        >
          <option value="">All Status</option>
          <option value="unsummarized">Pending Summary</option>
          <option value="summarized">Summarized</option>
        </select>
      </div>
      
      {/* Articles */}
      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full"></div>
        </div>
      ) : articles.length === 0 ? (
        <div className="bg-dark-card rounded-lg p-8 text-center text-dark-muted">
          <p className="text-lg mb-2">No articles found</p>
          <p className="text-sm">Try adjusting your filters or add more feeds</p>
        </div>
      ) : (
        <>
          <ArticleTable articles={articles} />
          
          {/* Pagination */}
          <div className="flex items-center justify-between">
            <button
              onClick={() => setPage(p => Math.max(1, p - 1))}
              disabled={page === 1}
              className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg disabled:opacity-50"
            >
              Previous
            </button>
            <span className="text-dark-muted">Page {page}</span>
            <button
              onClick={() => setPage(p => p + 1)}
              disabled={articles.length < 20}
              className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg disabled:opacity-50"
            >
              Next
            </button>
          </div>
        </>
      )}
    </div>
  );
}
