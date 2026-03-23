import { Link, useLocation, Outlet } from 'react-router-dom';

const navItems = [
  { path: '/', label: 'Dashboard', icon: '📊' },
  { path: '/feeds', label: 'Feeds', icon: '📰' },
  { path: '/articles', label: 'Articles', icon: '📝' },
  { path: '/settings', label: 'Settings', icon: '⚙️' },
];

export default function Layout() {
  const location = useLocation();
  
  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-56 bg-dark-card border-r border-dark-border flex flex-col">
        <div className="p-4 border-b border-dark-border">
          <h1 className="text-lg font-bold text-white flex items-center gap-2">
            <span>🤖</span> RSS AI Reader
          </h1>
        </div>
        
        <nav className="flex-1 p-2">
          {navItems.map(item => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-4 py-2 rounded-lg mb-1 transition-colors ${
                location.pathname === item.path
                  ? 'bg-dark-border text-white'
                  : 'text-dark-muted hover:bg-dark-border/50 hover:text-dark-text'
              }`}
            >
              <span>{item.icon}</span>
              {item.label}
            </Link>
          ))}
        </nav>
        
        <div className="p-4 border-t border-dark-border text-xs text-dark-muted">
          v1.0.0
        </div>
      </aside>
      
      {/* Main content */}
      <main className="flex-1 p-6 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
