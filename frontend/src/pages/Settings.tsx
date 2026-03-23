import { useEffect, useState } from 'react';
import { settingsApi } from '../api/client';
import type { Settings } from '../types';

export default function SettingsPage() {
  const [settings, setSettings] = useState<Settings>({
    discord_webhook_url: '',
    discord_trigger_emoji: '📖',
    minimax_api_key: '',
    minimax_model: 'abab6.5s-chat',
    fetch_concurrency: 3,
    fetch_timeout: 30,
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [testingWebhook, setTestingWebhook] = useState(false);
  const [webhookStatus, setWebhookStatus] = useState<{ type: 'success' | 'error'; message: string } | null>(null);
  
  useEffect(() => {
    loadSettings();
  }, []);
  
  const loadSettings = async () => {
    setLoading(true);
    try {
      const data = await settingsApi.get();
      setSettings(data);
    } catch (e) {
      console.error('Failed to load settings:', e);
    } finally {
      setLoading(false);
    }
  };
  
  const handleSave = async () => {
    setSaving(true);
    try {
      await settingsApi.update(settings);
    } catch (e) {
      console.error('Failed to save settings:', e);
    } finally {
      setSaving(false);
    }
  };
  
  const handleTestWebhook = async () => {
    if (!settings.discord_webhook_url) return;
    setTestingWebhook(true);
    setWebhookStatus(null);
    try {
      await settingsApi.testWebhook(settings.discord_webhook_url);
      setWebhookStatus({ type: 'success', message: 'Test message sent successfully!' });
    } catch (e) {
      setWebhookStatus({ type: 'error', message: e instanceof Error ? e.message : 'Failed to send test' });
    } finally {
      setTestingWebhook(false);
    }
  };
  
  const handleExport = async () => {
    try {
      const data = await settingsApi.export();
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `rss-reader-export-${new Date().toISOString().split('T')[0]}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e) {
      console.error('Failed to export:', e);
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
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">Settings</h1>
      
      {/* Discord Settings */}
      <div className="bg-dark-card rounded-lg p-6 space-y-4">
        <h2 className="text-lg font-medium flex items-center gap-2">
          <span>💬</span> Discord Integration
        </h2>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">Webhook URL</label>
          <input
            type="url"
            value={settings.discord_webhook_url}
            onChange={e => setSettings(s => ({ ...s, discord_webhook_url: e.target.value }))}
            placeholder="https://discord.com/api/webhooks/..."
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
        </div>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">Trigger Emoji</label>
          <input
            type="text"
            value={settings.discord_trigger_emoji}
            onChange={e => setSettings(s => ({ ...s, discord_trigger_emoji: e.target.value }))}
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
        </div>
        
        <button
          onClick={handleTestWebhook}
          disabled={!settings.discord_webhook_url || testingWebhook}
          className="px-4 py-2 bg-dark-border hover:bg-dark-border/70 rounded-lg disabled:opacity-50"
        >
          {testingWebhook ? 'Sending...' : 'Send Test Message'}
        </button>
        
        {webhookStatus && (
          <p className={`text-sm ${webhookStatus.type === 'success' ? 'text-green-400' : 'text-red-400'}`}>
            {webhookStatus.message}
          </p>
        )}
      </div>
      
      {/* AI Settings */}
      <div className="bg-dark-card rounded-lg p-6 space-y-4">
        <h2 className="text-lg font-medium flex items-center gap-2">
          <span>🤖</span> AI Settings
        </h2>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">MiniMax API Key</label>
          <input
            type="password"
            value={settings.minimax_api_key}
            onChange={e => setSettings(s => ({ ...s, minimax_api_key: e.target.value }))}
            placeholder="Enter your API key"
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
        </div>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">Model</label>
          <select
            value={settings.minimax_model}
            onChange={e => setSettings(s => ({ ...s, minimax_model: e.target.value }))}
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          >
            <option value="abab6.5s-chat">abab6.5s-chat</option>
            <option value="abab5.5-chat">abab5.5-chat</option>
          </select>
        </div>
      </div>
      
      {/* Fetch Settings */}
      <div className="bg-dark-card rounded-lg p-6 space-y-4">
        <h2 className="text-lg font-medium flex items-center gap-2">
          <span>⚙️</span> Fetch Settings
        </h2>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">Concurrency</label>
          <input
            type="number"
            min={1}
            max={10}
            value={settings.fetch_concurrency}
            onChange={e => setSettings(s => ({ ...s, fetch_concurrency: Number(e.target.value) }))}
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
          <p className="text-xs text-dark-muted mt-1">Max simultaneous feed fetches</p>
        </div>
        
        <div>
          <label className="block text-sm text-dark-muted mb-1">Timeout (seconds)</label>
          <input
            type="number"
            min={5}
            max={120}
            value={settings.fetch_timeout}
            onChange={e => setSettings(s => ({ ...s, fetch_timeout: Number(e.target.value) }))}
            className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-dark-text focus:outline-none focus:border-blue-500"
          />
        </div>
      </div>
      
      {/* Data */}
      <div className="bg-dark-card rounded-lg p-6 space-y-4">
        <h2 className="text-lg font-medium flex items-center gap-2">
          <span>💾</span> Data
        </h2>
        
        <button
          onClick={handleExport}
          className="px-4 py-2 bg-dark-border hover:bg-dark-border/70 rounded-lg"
        >
          Export Data (JSON)
        </button>
      </div>
      
      {/* Save Button */}
      <div className="flex justify-end">
        <button
          onClick={handleSave}
          disabled={saving}
          className="px-6 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg disabled:opacity-50"
        >
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>
    </div>
  );
}
