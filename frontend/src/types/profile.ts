export type PreferredView = 'feed' | 'calendar';
export type NotificationMode = 'quiet' | 'saved' | 'all';
export type ThemeMode = 'dark' | 'light';

export interface StudentProfile {
  version: 1;
  interests: string[];
  followedOrgIds: string[];
  savedEventIds: string[];
  preferredView: PreferredView;
  notificationMode: NotificationMode;
  theme: ThemeMode;
  onboardingCompleted: boolean;
}

export interface HealthStatus {
  status: 'ok' | 'degraded';
  database: 'connected' | 'unreachable';
}
