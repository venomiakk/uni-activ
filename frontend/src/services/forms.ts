/** Conversions between API objects and admin form state. */
import type { EventDetail, EventInput, Organisation, OrganisationInput } from "./types";

/**
 * "2026-12-17T18:00:00+01:00" → "2026-12-17T18:00" for <input type="datetime-local">.
 * The API serialises in its display time zone and reads offset-less times in that zone,
 * so the wall-clock part round-trips whatever the admin's browser time zone is.
 */
export const toLocalInput = (iso: string | null) => (iso ? iso.slice(0, 16) : null);

export const emptyEvent = (): EventInput => ({
  title: "",
  summary: null,
  description: null,
  startAt: "",
  endAt: null,
  isAllDay: false,
  locationName: null,
  locationAddress: null,
  isOnline: false,
  onlineUrl: null,
  registrationUrl: null,
  isFree: true,
  priceInfo: null,
  language: "pl",
  organisationId: null,
  status: "PUBLISHED",
  categories: [],
});

export const eventToInput = (e: EventDetail): EventInput => ({
  title: e.title,
  summary: e.summary,
  description: e.description,
  startAt: toLocalInput(e.startAt) ?? "",
  endAt: toLocalInput(e.endAt),
  isAllDay: e.isAllDay,
  locationName: e.locationName,
  locationAddress: e.locationAddress,
  isOnline: e.isOnline,
  onlineUrl: e.onlineUrl,
  registrationUrl: e.registrationUrl,
  isFree: e.isFree,
  priceInfo: e.priceInfo,
  language: e.language,
  organisationId: e.organisation?.id ?? null,
  status: e.status,
  categories: [...e.categories],
});

/** Empty strings from inputs → null, so optional fields validate server-side. */
export function cleanEvent(f: EventInput): EventInput {
  const blank = (v: string | null) => (v && v.trim() ? v : null);
  return {
    ...f,
    endAt: blank(f.endAt),
    summary: blank(f.summary),
    description: blank(f.description),
    locationName: blank(f.locationName),
    locationAddress: blank(f.locationAddress),
    onlineUrl: f.isOnline ? blank(f.onlineUrl) : null,
    registrationUrl: blank(f.registrationUrl),
    priceInfo: f.isFree ? null : blank(f.priceInfo),
  };
}

export const emptyOrganisation = (): OrganisationInput => ({
  slug: "",
  name: "",
  shortName: null,
  type: "STUDENT_CLUB",
  description: null,
  websiteUrl: null,
  socialLinks: {},
  isActive: true,
});

export const organisationToInput = (o: Organisation): OrganisationInput => ({
  slug: o.slug,
  name: o.name,
  shortName: o.shortName,
  type: o.type,
  description: o.description,
  websiteUrl: o.websiteUrl,
  socialLinks: { ...o.socialLinks },
  isActive: o.isActive,
});

export const slugify = (s: string) =>
  s
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/ł/g, "l")
    .replace(/Ł/g, "L")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
