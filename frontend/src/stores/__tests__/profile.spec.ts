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
    });
  });

  it('toggles interests and saved events', () => {
    const store = useProfileStore();
    store.toggleInterest('it-ai');
    store.toggleInterest('workshops');
    store.toggleInterest('it-ai');
    store.toggleSavedEvent('evt-1');

    expect(store.profile.interests).toEqual(['workshops']);
    expect(store.profile.savedEventIds).toEqual(['evt-1']);
  });

  it('exports and merges profile JSON cleanly', () => {
    const store = useProfileStore();
    store.toggleInterest('career');

    const incoming = JSON.stringify({
      version: 1,
      interests: ['it-ai', 'career'],
      followedOrgIds: ['org-1'],
      savedEventIds: ['evt-9'],
      preferredView: 'calendar',
    });

    store.importProfileJson(incoming, 'merge');
    expect(store.profile.interests).toEqual(['career', 'it-ai']);
    expect(store.profile.followedOrgIds).toEqual(['org-1']);
    expect(store.profile.savedEventIds).toEqual(['evt-9']);
    expect(store.profile.preferredView).toBe('calendar');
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
        interests: ['sports'],
        followedOrgIds: [],
        savedEventIds: [],
        preferredView: 'feed',
      }),
    );

    setActivePinia(createPinia());
    const store = useProfileStore();
    expect(store.profile.interests).toEqual(['sports']);
  });
});
