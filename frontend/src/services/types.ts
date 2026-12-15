/** Wire types: mirror `.agents/specs/02-api-contract.md` (camelCase JSON). */

export type EventStatus = "PUBLISHED" | "PENDING_REVIEW" | "REJECTED" | "ARCHIVED";
export type OrganisationType = "STUDENT_CLUB" | "FACULTY" | "STUDENT_COUNCIL" | "UNIVERSITY_UNIT" | "EXTERNAL";
export type SourceType = "WEB" | "RSS" | "EMAIL" | "SOCIAL" | "MANUAL";
export type FeedTab = "for_you" | "week" | "following" | "chronological";

export interface Category {
  slug: string;
  name: string;
  description: string | null;
  icon: string | null;
  sortOrder: number;
}

export interface OrganisationRef {
  id: string;
  slug: string;
  name: string;
  shortName: string | null;
  type: OrganisationType;
}

export interface Organisation extends OrganisationRef {
  description: string | null;
  logoUrl: string | null;
  websiteUrl: string | null;
  socialLinks: Record<string, string>;
  isActive: boolean;
  upcomingCount: number;
}

export interface OrganisationDetail extends Organisation {
  events: EventItem[];
}

export interface EventItem {
  id: string;
  title: string;
  summary: string | null;
  startAt: string;
  endAt: string | null;
  isAllDay: boolean;
  locationName: string | null;
  locationAddress: string | null;
  isOnline: boolean;
  onlineUrl: string | null;
  registrationUrl: string | null;
  registrationDeadline: string | null;
  isFree: boolean;
  priceInfo: string | null;
  language: string;
  imageUrl: string | null;
  status: EventStatus;
  confidenceScore: number | null;
  categories: string[];
  organisation: OrganisationRef | null;
}

export interface EventSource {
  id: string;
  sourceType: SourceType;
  sourceName: string;
  sourceUrl: string | null;
  createdAt: string;
}

export interface EventDetail extends EventItem {
  description: string | null;
  sources: EventSource[];
  similar: EventItem[];
}

export interface Page<T> {
  items: T[];
  total: number;
}

export interface Scored {
  event: EventItem;
  score: number;
  reason: string;
  signals: { label: string; weight: number }[];
}

export interface FeedResponse {
  tab: FeedTab;
  items: Scored[];
  weights: Record<string, number>;
}

export interface CalendarItem {
  event: EventItem;
  kind: "saved" | "followed" | "suggested";
  day: string;
}

export interface CalendarResponse {
  month: string;
  gridStart: string;
  items: CalendarItem[];
}

export interface SubmissionInput {
  title: string;
  startAt: string;
  endAt?: string | null;
  locationName?: string | null;
  organisationId?: string | null;
  categories: string[];
  description?: string | null;
  sourceUrl?: string | null;
  contactEmail?: string | null;
}

// --- admin -------------------------------------------------------------------------------------

export interface Duplicate {
  event: EventItem;
  match: number;
}

export interface RawItem {
  id: string;
  sourceType: SourceType;
  sourceUrl: string | null;
  rawPayload: Record<string, unknown>;
  extractedPayload: Record<string, unknown> | null;
  fetchedAt: string;
}

export interface AdminEvent extends EventDetail {
  rawItems: RawItem[];
  duplicates: Duplicate[];
}

export interface ReviewItem {
  event: EventItem;
  sourceName: string | null;
  sourceType: SourceType | null;
  receivedAt: string;
  duplicates: Duplicate[];
}

export interface Stats {
  pending: number;
  published: number;
  upcoming: number;
  organisations: number;
  rejected: number;
}

/** Body of admin create / update / publish (`EventIn`). Times without offset = Europe/Warsaw. */
export interface EventInput {
  title: string;
  summary: string | null;
  description: string | null;
  startAt: string;
  endAt: string | null;
  isAllDay: boolean;
  locationName: string | null;
  locationAddress: string | null;
  isOnline: boolean;
  onlineUrl: string | null;
  registrationUrl: string | null;
  isFree: boolean;
  priceInfo: string | null;
  language: string;
  organisationId: string | null;
  status: EventStatus;
  categories: string[];
}

export interface OrganisationInput {
  slug: string;
  name: string;
  shortName: string | null;
  type: OrganisationType;
  description: string | null;
  websiteUrl: string | null;
  socialLinks: Record<string, string>;
  isActive: boolean;
}
