import React, { useState } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import { AppNotification } from '../types';
import { formatDateTime } from '../utils/formatters';

interface NotificationBellProps {
  items: AppNotification[];
  unreadCount: number;
  onMarkRead: (id: string) => Promise<void>;
  onMarkAllRead: () => Promise<void>;
}

export const NotificationBell: React.FC<NotificationBellProps> = ({
  items,
  unreadCount,
  onMarkRead,
  onMarkAllRead,
}) => {
  const [open, setOpen] = useState(false);

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        aria-label="Open notifications"
        className="relative flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-white text-navy-800 transition-colors hover:bg-ice-50"
      >
        <Bell className="h-5 w-5" />
        {unreadCount > 0 && (
          <span className="absolute -right-1 -top-1 flex h-5 min-w-[20px] items-center justify-center rounded-full bg-warm-600 px-1 text-[11px] font-bold text-white">
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <>
          <div className="fixed inset-0 z-30" onClick={() => setOpen(false)} />
          <div className="absolute right-0 z-40 mt-2 w-80 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-elevated sm:w-96">
            <div className="flex items-center justify-between border-b border-slate-100 bg-ice-50 px-4 py-3">
              <div>
                <h3 className="text-sm font-bold text-navy-900">Notifications</h3>
                <p className="text-xs text-slate-500">{unreadCount} unread updates</p>
              </div>
              {unreadCount > 0 && (
                <button
                  type="button"
                  onClick={onMarkAllRead}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-warm-600 hover:text-warm-700"
                >
                  <CheckCheck className="h-3.5 w-3.5" />
                  Mark all read
                </button>
              )}
            </div>

            <div className="max-h-80 divide-y divide-slate-100 overflow-y-auto">
              {items.length === 0 ? (
                <p className="px-4 py-8 text-center text-sm text-slate-500">
                  No notifications yet.
                </p>
              ) : (
                items.map((n) => (
                  <button
                    key={n.notification_id}
                    type="button"
                    onClick={() => !n.read_status && onMarkRead(n.notification_id)}
                    className={`block w-full px-4 py-3 text-left transition-colors hover:bg-slate-50 ${
                      !n.read_status ? 'bg-ice-50/70' : 'bg-white'
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-xs font-bold text-navy-900">{n.title}</p>
                      {!n.read_status && (
                        <span className="mt-1 h-2 w-2 shrink-0 rounded-full bg-warm-600" />
                      )}
                    </div>
                    <p className="mt-1 text-xs text-slate-600">{n.message}</p>
                    <p className="mt-1.5 text-[11px] text-slate-400">{formatDateTime(n.created_at)}</p>
                  </button>
                ))
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
