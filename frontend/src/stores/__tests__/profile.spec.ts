import { createPinia, setActivePinia } from 'pinia';
import { beforeEach, describe, expect, it } from 'vitest';

import type { StorageAdapter } from '@/services/storage';
import {
  PROFILE_STORAGE_KEY,
  setProfileStorageAdapter,
  useProfileStore,
} from '@/stores/profile';

function createMemoryStorage(): StorageAdapter {
  const data = new Map<string, string>();
  return {
    getItem: (key) => data.get(key) ?? null,
    setItem: (key, value) => {
      data.set(key, value);
    },
    removeItem: (key) => {
      data.delete(key);
    },
  };
}

describe('useProfileStore', () => {
  let memoryStorage: StorageAdapter;

  beforeEach(() => {
    memoryStorage = createMemoryStorage();
    setProfileStorageAdapter(memoryStorage);
    setActivePinia(createPinia());
  });

  it('starts with an empty account-free v1 profile', () => {
    const store = useProfileStore();
    expect(store.profile).toEqual({
      version: 1,
      interests: [],
      followedOrgIds: [],
      savedEventIds: [],
      preferredView: 'feed',
      notificationMode: 'quiet',
      theme: 'dark',
      onboardingCompleted: false,
    });
  });

  it('toggles interests, saved events, notification mode, and theme', () => {
    const store = useProfileStore();
    store.toggleInterest('tech-ai');
    store.toggleInterest('hackathons');
    store.toggleInterest('tech-ai');
    store.toggleSavedEvent('evt-1');
    store.setNotificationMode('saved');
    store.toggleTheme();
    store.completeOnboarding();

    expect(store.profile.interests).toEqual(['hackathons']);
    expect(store.isSavedEvent('evt-1')).toBe(true);
    expect(store.profile.notificationMode).toBe('saved');
    expect(store.profile.theme).toBe('light');
    expect(store.profile.onboardingCompleted).toBe(true);
  });

  it('exports and merges minimal v1 profile JSON cleanly', () => {
    const store = useProfileStore();
    store.toggleInterest('careers');

    const incoming = JSON.stringify({
      version: 1,
      interests: ['tech-ai', 'careers'],
      followedOrgIds: ['org-1'],
      savedEventIds: ['evt-9'],
      preferredView: 'calendar',
    });

    store.importProfileJson(incoming, 'merge');
    expect(store.profile.interests).toEqual(['careers', 'tech-ai']);
    expect(store.profile.followedOrgIds).toEqual(['org-1']);
    expect(store.profile.savedEventIds).toEqual(['evt-9']);
    expect(store.profile.preferredView).toBe('calendar');
    expect(store.profile.notificationMode).toBe('quiet');
  });

  it('rejects invalid profile versions on import', () => {
    const store = useProfileStore();
    expect(() => store.importProfileJson(JSON.stringify({ version: 2 }))).toThrow(
      /Unsupported profile version/,
    );
  });

  it('restores persisted profile from storage adapter', () => {
    memoryStorage.setItem(
      PROFILE_STORAGE_KEY,
      JSON.stringify({
        version: 1,
        interests: ['sport'],
        followedOrgIds: [],
        savedEventIds: [],
        preferredView: 'feed',
        notificationMode: 'all',
        theme: 'light',
        onboardingCompleted: true,
      }),
    );

    setActivePinia(createPinia());
    const store = useProfileStore();
    expect(store.profile.interests).toEqual(['sport']);
    expect(store.profile.notificationMode).toBe('all');
    expect(store.profile.theme).toBe('light');
    expect(store.profile.onboardingCompleted).toBe(true);
  });
});
