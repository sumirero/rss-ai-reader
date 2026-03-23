import { Link } from 'react-router-dom';
import type { Article } from '../types';

interface ArticleCardProps {
  article: Article;
}

export default function ArticleCard({ article }: ArticleCardProps) {
  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('zh-CN', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };
  
  return (
    <div className="bg-dark-card border border-dark-border rounded-lg p-4 hover:border-dark-muted transition-colors">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <Link
            to={`/articles/${article.id}`}
            className="text-lg font-medium text-white hover:text-blue-400 line-clamp-2"
          >
            {article.title}
          </Link>
          
          <div className="flex items-center gap-2 mt-2 text-sm text-dark-muted">
            <span>{article.feed_title || 'Unknown'}</span>
            <span>•</span>
            <span>{formatDate(article.created_at)}</span>
          </div>
        </div>
        
        <div className="flex items-center gap-2">
          {article.has_summary ? (
            <span className="px-2 py-1 bg-green-500/20 text-green-400 text-xs rounded">
              ✍️ Done
            </span>
          ) : (
            <span className="px-2 py-1 bg-orange-500/20 text-orange-400 text-xs rounded">
              📖 Pending
            </span>
          )}
        </div>
      </div>
      
      {article.author && (
        <p className="mt-2 text-sm text-dark-muted">By {article.author}</p>
      )}
    </div>
  );
}
