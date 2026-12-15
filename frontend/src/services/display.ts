/** Presentation helpers shared by components (poster art, monograms, labels). */
import type { EventItem, OrganisationRef, OrganisationType } from "./types";

export type PosterVariant = "orb" | "red" | "navy" | "sunset" | "grey" | "black";
const VARIANTS: PosterVariant[] = ["orb", "red", "navy", "sunset", "grey", "black"];

const BY_CATEGORY: Record<string, PosterVariant> = {
  "it-ai": "orb",
  workshops: "grey",
  career: "navy",
  science: "navy",
  sports: "red",
  culture: "black",
  volunteering: "grey",
  "student-life": "sunset",
  international: "sunset",
};

function hash(s: string) {
  let h = 0;
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return Math.abs(h);
}

export function eventPoster(e: Pick<EventItem, "categories" | "title">): PosterVariant {
  const base = BY_CATEGORY[e.categories[0] ?? ""];
  if (!base) return VARIANTS[hash(e.title) % VARIANTS.length];
  // black posters alternate with red so culture-heavy pages are not all dark
  return base === "black" && hash(e.title) % 2 ? "red" : base;
}

export const eventGlyph = (title: string) => (title.replace(/[^\p{L}\p{N}]/gu, "")[0] ?? "U").toUpperCase();

export function orgPoster(o: Pick<OrganisationRef, "slug" | "type">): PosterVariant {
  if (o.type === "FACULTY") return "orb";
  if (o.type === "STUDENT_COUNCIL") return "black";
  if (o.type === "UNIVERSITY_UNIT") return "navy";
  return VARIANTS[hash(o.slug) % VARIANTS.length];
}

export function monogram(o: Pick<OrganisationRef, "name" | "shortName">) {
  const short = (o.shortName ?? "").replace(/\s+/g, "");
  if (short && short.length <= 3) return short;
  const words = o.name.split(/\s+/).filter((w) => /^\p{L}/u.test(w));
  return (words.length > 1 ? words[0][0] + words[1][0].toLowerCase() : o.name.slice(0, 2)).replace(/^./, (c) => c.toUpperCase());
}

export const ORG_TYPES: { key: OrganisationType; label: string }[] = [
  { key: "STUDENT_CLUB", label: "Student clubs" },
  { key: "FACULTY", label: "Faculties" },
  { key: "STUDENT_COUNCIL", label: "Student Council" },
  { key: "UNIVERSITY_UNIT", label: "University units" },
  { key: "EXTERNAL", label: "External" },
];
export const orgTypeLabel = (t: string) => ORG_TYPES.find((x) => x.key === t)?.label ?? t;

export function placeOf(e: Pick<EventItem, "isOnline" | "locationName">) {
  if (e.isOnline) return e.locationName ? `Online · ${e.locationName}` : "Online";
  return e.locationName ?? "Place to be announced";
}

export const SOURCE_LABEL: Record<string, string> = {
  WEB: "Website",
  RSS: "RSS",
  EMAIL: "Email",
  SOCIAL: "Social media",
  MANUAL: "Manual",
};
