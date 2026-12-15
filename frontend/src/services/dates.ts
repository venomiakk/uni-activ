// Small date helpers (browser local time). Weeks start on Monday, as in Poland.
export const startOfDay = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate());
export const addDays = (d: Date, n: number) => {
  const x = new Date(d);
  x.setDate(x.getDate() + n);
  return x;
};
export const startOfWeek = (d: Date) => addDays(startOfDay(d), -((d.getDay() + 6) % 7));
export const sameDay = (a: Date, b: Date) =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
export const ymd = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

const L = "en-GB";
export const fmtTime = (iso: string) => new Date(iso).toLocaleTimeString(L, { hour: "2-digit", minute: "2-digit" });
export const fmtDay = (iso: string) => new Date(iso).toLocaleDateString(L, { weekday: "short", day: "numeric", month: "short" });
export const fmtLong = (iso: string) =>
  new Date(iso).toLocaleDateString(L, { weekday: "long", day: "numeric", month: "long", year: "numeric" });
export const dayNum = (iso: string) => new Date(iso).getDate();
export const weekdayShort = (iso: string) => new Date(iso).toLocaleDateString(L, { weekday: "short" }).toUpperCase();
export const monthShort = (iso: string) => new Date(iso).toLocaleDateString(L, { month: "short" }).toUpperCase();

export function relative(iso: string, now = new Date()) {
  const start = new Date(iso);
  const d = Math.round((startOfDay(start).getTime() - startOfDay(now).getTime()) / 86400_000);
  if (d === 0) return start < now ? "Now" : "Today";
  if (d === 1) return "Tomorrow";
  if (d > 1 && d < 7) return start.toLocaleDateString(L, { weekday: "long" });
  return fmtDay(iso);
}

export function weekNumber(d: Date) {
  const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = t.getUTCDay() || 7;
  t.setUTCDate(t.getUTCDate() + 4 - day);
  const y = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
  return Math.ceil(((t.getTime() - y.getTime()) / 86400_000 + 1) / 7);
}

/** Split an ISO timestamp into the date + time inputs of a form (local time). */
export function toInputs(iso: string) {
  const d = new Date(iso);
  return { date: ymd(d), time: d.toTimeString().slice(0, 5) };
}
