import { Link } from 'react-router-dom';
import type { Article } from '../types';

interface ArticleTableProps {
  articles: Article[];
}

export default function ArticleTable({ articles }: ArticleTableProps) {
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
    <div className="overflow-x-auto">
      <table className="w-full">
        <thead>
          <tr className="text-left text-dark-muted text-sm border-b border-dark-border">
            <th className="pb-3 font-medium">Title</th>
            <th className="pb-3 font-medium">Source</th>
            <th className="pb-3 font-medium">Date</th>
            <th className="pb-3 font-medium">Status</th>
            <th className="pb-3 font-medium">Actions</th>
          </tr>
        </thead>
        <tbody>
          {articles.map(article => (
            <tr key={article.id} className="border-b border-dark-border/50 hover:bg-dark-card/50">
              <td className="py-3 pr-4">
                <a
                  href={article.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-white hover:text-blue-400 line-clamp-1"
                >
                  {article.title}
                </a>
              </td>
              <td className="py-3 pr-4 text-dark-muted text-sm">
                {article.feed_title || 'Unknown'}
              </td>
              <td className="py-3 pr-4 text-dark-muted text-sm">
                {formatDate(article.created_at)}
              </td>
              <td className="py-3 pr-4">
                {article.has_summary ? (
                  <span className="px-2 py-1 bg-green-500/20 text-green-400 text-xs rounded">
                    Done
                  </span>
                ) : (
                  <span className="px-2 py-1 bg-orange-500/20 text-orange-400 text-xs rounded">
                    Pending
                  </span>
                )}
              </td>
              <td className="py-3">
                <div className="flex items-center gap-2">
                  <Link
                    to={`/articles/${article.id}`}
                    className="text-sm text-blue-400 hover:text-blue-300"
                  >
                    View
                  </Link>
                  <a
                    href={article.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-sm text-dark-muted hover:text-dark-text"
                  >
                    Link
                  </a>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
