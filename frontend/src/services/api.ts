/** Typed endpoint functions (one per route in `.agents/specs/02-api-contract.md`). */
import { API_BASE, queryString, request } from "./http";
import type {
  AdminEvent,
  CalendarResponse,
  Category,
  EventDetail,
  EventInput,
  EventItem,
  EventStatus,
  FeedResponse,
  FeedTab,
  Organisation,
  OrganisationDetail,
  OrganisationInput,
  OrganisationType,
  Page,
  ReviewItem,
  Stats,
  SubmissionInput,
} from "./types";

export interface PreferencesBody {
  interests: string[];
  followedOrgIds: string[];
}

export interface SearchParams {
  q?: string;
  categories?: string[];
  when?: "all" | "today" | "week" | "weekend" | "month";
  free?: boolean;
  online?: boolean;
  organisation?: string;
  sort?: "relevance" | "date";
  limit?: number;
  offset?: number;
}

// --- public ------------------------------------------------------------------------------------

export const getCategories = () => request<Category[]>("/categories");
export const getOrganisations = (type?: OrganisationType) =>
  request<Organisation[]>("/organisations", { query: { type } });
export const getOrganisation = (idOrSlug: string) =>
  request<OrganisationDetail>(`/organisations/${encodeURIComponent(idOrSlug)}`);

export const searchEvents = (p: SearchParams) => request<Page<EventItem>>("/events", { query: { ...p } });
export const getEvent = (id: string) => request<EventDetail>(`/events/${id}`);
export const getFeed = (tab: FeedTab, prefs: PreferencesBody, limit = 30) =>
  request<FeedResponse>("/events/feed", { body: { ...prefs, tab, limit } });
export const lookupEvents = (ids: string[]) =>
  ids.length ? request<EventItem[]>("/events/lookup", { body: { ids } }) : Promise.resolve([]);
export const getCalendar = (month: string, prefs: PreferencesBody & { savedEventIds: string[] }) =>
  request<CalendarResponse>("/calendar", { body: { month, ...prefs } });
export const submitEvent = (body: SubmissionInput) =>
  request<{ id: string; status: string }>("/submissions", { body });

/** Plain links (downloads), not fetch calls. */
export const eventIcsUrl = (id: string) => `${API_BASE}/events/${id}/ics`;
export const savedIcsUrl = (ids: string[]) => `${API_BASE}/calendar/export.ics${queryString({ ids })}`;

// --- admin -------------------------------------------------------------------------------------

const admin = { admin: true } as const;

export const adminSession = () => request<{ ok: boolean }>("/admin/session", admin);
export const adminStats = () => request<Stats>("/admin/stats", admin);
export const adminReviewQueue = () => request<{ items: ReviewItem[] }>("/admin/review-queue", admin);
export const adminEvents = (query: { status?: EventStatus; q?: string; limit?: number; offset?: number }) =>
  request<Page<EventItem>>("/admin/events", { ...admin, query });
export const adminEvent = (id: string) => request<AdminEvent>(`/admin/events/${id}`, admin);
export const adminCreateEvent = (body: EventInput) => request<AdminEvent>("/admin/events", { ...admin, body });
export const adminUpdateEvent = (id: string, body: EventInput) =>
  request<AdminEvent>(`/admin/events/${id}`, { ...admin, method: "PUT", body });
export const adminDeleteEvent = (id: string) =>
  request<void>(`/admin/events/${id}`, { ...admin, method: "DELETE" });
export const adminPublish = (id: string, body?: EventInput) =>
  request<AdminEvent>(`/admin/events/${id}/publish`, { ...admin, method: "POST", body });
export const adminReject = (id: string) =>
  request<AdminEvent>(`/admin/events/${id}/reject`, { ...admin, method: "POST" });
export const adminMerge = (id: string, targetEventId: string) =>
  request<AdminEvent>(`/admin/events/${id}/merge`, { ...admin, body: { targetEventId } });
export const adminOrganisations = () => request<Organisation[]>("/admin/organisations", admin);
export const adminCreateOrganisation = (body: OrganisationInput) =>
  request<Organisation>("/admin/organisations", { ...admin, body });
export const adminUpdateOrganisation = (id: string, body: OrganisationInput) =>
  request<Organisation>(`/admin/organisations/${id}`, { ...admin, method: "PUT", body });
