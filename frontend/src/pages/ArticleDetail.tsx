import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { articlesApi } from '../api/client';
import type { ArticleDetail } from '../types';

export default function ArticleDetailPage() {
  const { id } = useParams<{ id: string }>();
  const [article, setArticle] = useState<ArticleDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [summarizing, setSummarizing] = useState(false);
  
  useEffect(() => {
    if (id) {
      loadArticle(Number(id));
    }
  }, [id]);
  
  const loadArticle = async (articleId: number) => {
    setLoading(true);
    try {
      const data = await articlesApi.get(articleId);
      setArticle(data);
    } catch (e) {
      console.error('Failed to load article:', e);
    } finally {
      setLoading(false);
    }
  };
  
  const handleSummarize = async () => {
    if (!article) return;
    setSummarizing(true);
    try {
      await articlesApi.summarize(article.id);
      await loadArticle(article.id);
    } catch (e) {
      console.error('Failed to summarize:', e);
    } finally {
      setSummarizing(false);
    }
  };
  
  const formatDate = (dateStr?: string) => {
    if (!dateStr) return 'Unknown';
    const date = new Date(dateStr);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };
  
  const getKeyPoints = () => {
    if (!article?.summary?.key_points) return [];
    if (Array.isArray(article.summary.key_points)) return article.summary.key_points;
    try {
      return JSON.parse(article.summary.key_points);
    } catch {
      return [];
    }
  };
  
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full"></div>
      </div>
    );
  }
  
  if (!article) {
    return (
      <div className="text-center text-dark-muted">
        <p>Article not found</p>
        <Link to="/articles" className="text-blue-400 hover:text-blue-300 mt-2 inline-block">
          Back to articles
        </Link>
      </div>
    );
  }
  
  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <Link to="/articles" className="text-dark-muted hover:text-dark-text text-sm mb-2 inline-block">
            ← Back to articles
          </Link>
          <h1 className="text-2xl font-bold">{article.title}</h1>
          <div className="flex items-center gap-2 mt-2 text-sm text-dark-muted">
            <span>{article.feed_title}</span>
            {article.author && <span>• By {article.author}</span>}
            <span>• {formatDate(article.published_at || article.created_at)}</span>
          </div>
        </div>
        <div className="flex gap-2">
          {article.has_summary ? (
            <span className="px-3 py-2 bg-green-500/20 text-green-400 rounded-lg">
              ✍️ Summarized
            </span>
          ) : (
            <button
              onClick={handleSummarize}
              disabled={summarizing}
              className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg disabled:opacity-50"
            >
              {summarizing ? 'Summarizing...' : '📖 Summarize'}
            </button>
          )}
          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="px-4 py-2 bg-dark-card border border-dark-border rounded-lg hover:border-dark-muted"
          >
            Open Original
          </a>
        </div>
      </div>
      
      {/* AI Summary */}
      {article.summary && (
        <div className="bg-dark-card rounded-lg p-6 space-y-4">
          <h2 className="text-lg font-medium flex items-center gap-2">
            <span>🤖</span> AI Summary
          </h2>
          
          <div className="border-l-4 border-blue-500 pl-4">
            <h3 className="text-sm text-dark-muted mb-1">摘要</h3>
            <p className="text-dark-text leading-relaxed">
              {article.summary.summary_text}
            </p>
          </div>
          
          <div>
            <h3 className="text-sm text-dark-muted mb-2">关键要点</h3>
            <ul className="space-y-2">
              {getKeyPoints().map((point: string, i: number) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="text-blue-400 mt-1">•</span>
                  <span>{point}</span>
                </li>
              ))}
            </ul>
          </div>
          
          <div className="text-xs text-dark-muted pt-2 border-t border-dark-border">
            Model: {article.summary.model} • Tokens: {article.summary.tokens_used} • 
            Generated: {formatDate(article.summary.created_at)}
          </div>
        </div>
      )}
      
      {/* Content Preview */}
      {article.content && (
        <div className="bg-dark-card rounded-lg p-6">
          <h2 className="text-lg font-medium mb-4">Content Preview</h2>
          <div className="prose prose-invert max-w-none">
            <p className="text-dark-text leading-relaxed whitespace-pre-wrap">
              {article.content}
            </p>
          </div>
          {article.content.length >= 2000 && (
            <p className="text-sm text-dark-muted mt-4">
              Content truncated. Click "Open Original" to read the full article.
            </p>
          )}
        </div>
      )}
      
      {!article.content && !article.summary && (
        <div className="bg-dark-card rounded-lg p-8 text-center text-dark-muted">
          <p>No content available for this article.</p>
          <a
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-blue-400 hover:text-blue-300 mt-2 inline-block"
          >
            Open original article
          </a>
        </div>
      )}
    </div>
  );
}
