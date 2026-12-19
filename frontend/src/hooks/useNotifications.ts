import { useCallback, useEffect, useState } from 'react';
import { api } from '../services/api';
import { AppNotification } from '../types';

export function useNotifications(enabled: boolean) {
  const [items, setItems] = useState<AppNotification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(false);

  const refresh = useCallback(async () => {
    if (!enabled) return;
    setLoading(true);
    try {
      const res = await api.notifications();
      setItems(res.items);
      setUnreadCount(res.unread_count);
    } catch {
      // ignore transient polling errors
    } finally {
      setLoading(false);
    }
  }, [enabled]);

  useEffect(() => {
    refresh();
    if (!enabled) return;
    const timer = window.setInterval(refresh, 15000);
    return () => window.clearInterval(timer);
  }, [enabled, refresh]);

  const markRead = async (id: string) => {
    await api.markNotificationRead(id);
    setItems((prev) => prev.map((n) => (n.notification_id === id ? { ...n, read_status: true } : n)));
    setUnreadCount((prev) => Math.max(0, prev - 1));
  };

  const markAllRead = async () => {
    await api.markAllNotificationsRead();
    setItems((prev) => prev.map((n) => ({ ...n, read_status: true })));
    setUnreadCount(0);
  };

  return { items, unreadCount, loading, refresh, markRead, markAllRead };
}
