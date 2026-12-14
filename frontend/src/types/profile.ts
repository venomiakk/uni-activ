export type PreferredView = 'feed' | 'calendar';

export interface StudentProfile {
  version: 1;
  interests: string[];
  followedOrgIds: string[];
  savedEventIds: string[];
  preferredView: PreferredView;
}

export interface HealthStatus {
  status: 'ok' | 'degraded';
  database: 'connected' | 'unreachable';
}
