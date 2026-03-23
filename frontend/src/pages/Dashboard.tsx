import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import StatsCard from '../components/StatsCard';
import ArticleCard from '../components/ArticleCard';
import { settingsApi, articlesApi, fetchAll } from '../api/client';
import type { Stats, Article } from '../types';

export default function Dashboard() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [recentArticles, setRecentArticles] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [fetching, setFetching] = useState(false);
  
  useEffect(() => {
    loadData();
  }, []);
  
  const loadData = async () => {
    setLoading(true);
    try {
      const [statsData, articlesData] = await Promise.all([
        settingsApi.getStats(),
        articlesApi.recent(10),
      ]);
      setStats(statsData);
      setRecentArticles(articlesData);
    } catch (e) {
      console.error('Failed to load data:', e);
    } finally {
      setLoading(false);
    }
  };
  
  const handleFetchAll = async () => {
    setFetching(true);
    try {
      await fetchAll();
      await loadData();
    } catch (e) {
      console.error('Failed to fetch:', e);
    } finally {
      setFetching(false);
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
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <button
          onClick={handleFetchAll}
          disabled={fetching}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg disabled:opacity-50"
        >
          {fetching ? 'Fetching...' : 'Fetch All Feeds'}
        </button>
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard
          title="RSS Feeds"
          value={stats?.feed_count || 0}
          icon="📰"
          color="blue"
        />
        <StatsCard
          title="Total Articles"
          value={stats?.article_count || 0}
          icon="📝"
          color="purple"
        />
        <StatsCard
          title="AI Summaries"
          value={stats?.summary_count || 0}
          icon="🤖"
          color="green"
        />
        <StatsCard
          title="This Week"
          value={stats?.articles_this_week || 0}
          icon="📅"
          color="orange"
        />
      </div>
      
      {/* Quick Actions */}
      <div className="flex gap-4">
        <Link
          to="/feeds"
          className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-dark-muted"
        >
          + Add Feed
        </Link>
        <Link
          to="/articles"
          className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-dark-muted"
        >
          View All Articles
        </Link>
      </div>
      
      {/* Recent Articles */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-medium">Recent Articles</h2>
          <Link to="/articles" className="text-blue-400 text-sm hover:text-blue-300">
            View all
          </Link>
        </div>
        
        {recentArticles.length === 0 ? (
          <div className="bg-dark-card rounded-lg p-8 text-center text-dark-muted">
            <p className="text-lg mb-2">No articles yet</p>
            <p className="text-sm">Add a feed to get started</p>
          </div>
        ) : (
          <div className="space-y-3">
            {recentArticles.map(article => (
              <ArticleCard key={article.id} article={article} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
