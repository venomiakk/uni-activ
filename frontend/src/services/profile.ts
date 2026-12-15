/**
 * The student's on-device profile (features/01-local-profile-and-transfer.md).
 * Framework-agnostic: no Vue/Pinia here, so a future Ionic/Capacitor shell can reuse it.
 */

export const PROFILE_VERSION = 1;
export const STORAGE_KEY = "uniactiv.profile";
export const MIN_INTERESTS = 3;
const LIMITS = { interests: 20, ids: 500 };

export type Theme = "light" | "dark";
export interface Profile {
  version: typeof PROFILE_VERSION;
  interests: string[];
  followedOrgIds: string[];
  savedEventIds: string[];
  preferredView: "feed" | "calendar";
  theme: Theme;
}

export class ProfileError extends Error {}

export const emptyProfile = (): Profile => ({
  version: PROFILE_VERSION,
  interests: [],
  followedOrgIds: [],
  savedEventIds: [],
  preferredView: "feed",
  theme: "light",
});

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SLUG = /^[a-z0-9]+(-[a-z0-9]+)*$/;

function list(value: unknown, name: string, re: RegExp, max: number): string[] {
  if (value === undefined) return [];
  if (!Array.isArray(value)) throw new ProfileError(`"${name}" must be a list.`);
  if (value.length > max) throw new ProfileError(`"${name}" has too many entries.`);
  return [...new Set(value.filter((v): v is string => typeof v === "string" && re.test(v)))];
}

/** Checks untrusted input (storage, QR, file) and returns a clean profile, or throws ProfileError. */
export function validateProfile(input: unknown): Profile {
  if (!input || typeof input !== "object") throw new ProfileError("Not a profile.");
  const o = input as Record<string, unknown>;
  if (o.version !== PROFILE_VERSION) throw new ProfileError("Unsupported profile version.");
  return {
    version: PROFILE_VERSION,
    interests: list(o.interests, "interests", SLUG, LIMITS.interests),
    followedOrgIds: list(o.followedOrgIds, "followedOrgIds", UUID, LIMITS.ids),
    savedEventIds: list(o.savedEventIds, "savedEventIds", UUID, LIMITS.ids),
    preferredView: o.preferredView === "calendar" ? "calendar" : "feed",
    theme: o.theme === "dark" ? "dark" : "light",
  };
}

// --- persistence -------------------------------------------------------------------------------

export function loadProfile(storage: Storage = localStorage): Profile | null {
  try {
    const raw = storage.getItem(STORAGE_KEY);
    return raw ? validateProfile(JSON.parse(raw)) : null;
  } catch {
    return null; // corrupt storage → onboarding again, never a crash
  }
}

export function saveProfile(p: Profile | null, storage: Storage = localStorage) {
  if (p) storage.setItem(STORAGE_KEY, JSON.stringify(p));
  else storage.removeItem(STORAGE_KEY);
}

// --- transfer (QR deep link / JSON file) -------------------------------------------------------

function toBase64Url(text: string) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  bytes.forEach((b) => (bin += String.fromCharCode(b)));
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromBase64Url(data: string) {
  const b64 = data.replace(/-/g, "+").replace(/_/g, "/");
  const bin = atob(b64 + "=".repeat((4 - (b64.length % 4)) % 4));
  return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
}

export function encodeProfile(p: Profile): string {
  return toBase64Url(JSON.stringify(p));
}

export function decodeProfile(data: string): Profile {
  try {
    return validateProfile(JSON.parse(fromBase64Url(data)));
  } catch (e) {
    if (e instanceof ProfileError) throw e;
    throw new ProfileError("This link or code is damaged.");
  }
}

export const importLink = (p: Profile, origin = location.origin) => `${origin}/import?data=${encodeProfile(p)}`;

export const profileFile = (p: Profile) =>
  new Blob([JSON.stringify(p, null, 2)], { type: "application/json" });

export async function readProfileFile(file: File): Promise<Profile> {
  if (file.size > 200_000) throw new ProfileError("That file is too large to be a profile.");
  try {
    return validateProfile(JSON.parse(await file.text()));
  } catch (e) {
    if (e instanceof ProfileError) throw e;
    throw new ProfileError("That file is not a Uni Activ profile.");
  }
}

/** Merge keeps everything from both; the theme stays this device's. */
export function mergeProfiles(here: Profile, incoming: Profile): Profile {
  const union = (a: string[], b: string[]) => [...new Set([...a, ...b])];
  return {
    ...here,
    interests: union(here.interests, incoming.interests).slice(0, LIMITS.interests),
    followedOrgIds: union(here.followedOrgIds, incoming.followedOrgIds).slice(0, LIMITS.ids),
    savedEventIds: union(here.savedEventIds, incoming.savedEventIds).slice(0, LIMITS.ids),
  };
}
