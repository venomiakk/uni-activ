import type { EventItem, FeedTab, InterestCategory } from '@/types/events';
import type { StudentProfile } from '@/types/profile';

export const INTEREST_CATEGORIES: InterestCategory[] = [
  { slug: 'tech-ai', label: 'Tech & AI', count: 42, dotColor: '#b3141b' },
  { slug: 'sport', label: 'Sport', count: 31, dotColor: '#5c6bc0' },
  { slug: 'parties-music', label: 'Parties & music', count: 18, dotColor: '#ff7b73' },
  { slug: 'science-clubs', label: 'Science clubs', count: 27, dotColor: '#737b84' },
  { slug: 'careers', label: 'Careers', count: 15, dotColor: '#3a4680' },
  { slug: 'film-culture', label: 'Film & culture', count: 12, dotColor: '#8d6e63' },
  { slug: 'volunteering', label: 'Volunteering', count: 9, dotColor: '#26a69a' },
  { slug: 'hackathons', label: 'Hackathons', count: 6, dotColor: '#ff7b73' },
  { slug: 'exchange-esn', label: 'Exchange & ESN', count: 14, dotColor: '#5c6bc0' },
  { slug: 'photography', label: 'Photography', count: 5, dotColor: '#78909c' },
  { slug: 'debate', label: 'Debate', count: 4, dotColor: '#8a929c' },
  { slug: 'gaming', label: 'Gaming', count: 11, dotColor: '#ab47bc' },
];

export const MOCK_EVENTS: EventItem[] = [
  {
    id: 'evt-ai-agent',
    title: 'Build an AI agent in 90 minutes',
    titleLine1: 'Build an AI agent',
    titleLine2: 'in 90 minutes',
    dayNumber: '13',
    dayShort: 'WED',
    dateBadge: 'TONIGHT · 18:00',
    timeMeta: '18:00 · CTI, ROOM 3.09 · FREE',
    venueMeta: 'KN GRADIENT · CTI 3.09',
    organiserId: 'org-kn-gradient',
    organiserName: 'KN Gradient',
    categorySlugs: ['tech-ai', 'science-clubs'],
    categoryLabels: ['Tech & AI'],
    poster: 'orb',
    featuredRank: 1,
    isWeekend: false,
    sourceCount: 2,
    sources: ['instagram', 'facebook'],
    savedTimeLabel: 'WED 13 · 18:00',
  },
  {
    id: 'evt-juwenalia',
    title: 'Juwenalia — Opening Night',
    titleLine1: 'Juwenalia',
    dayNumber: '15',
    dayShort: 'FRI',
    dateBadge: 'FRI 15 · 19:00',
    timeMeta: '19:00 · CAMPUS A · MAIN SQUARE',
    venueMeta: 'SAMORZĄD STUDENCKI PŁ',
    organiserId: 'org-samorzad',
    organiserName: 'Samorząd Studencki PŁ',
    categorySlugs: ['parties-music'],
    categoryLabels: ['Parties & music'],
    poster: 'juwenalia',
    featuredRank: 2,
    isWeekend: true,
    sourceCount: 3,
    sources: ['instagram', 'facebook', 'web'],
    savedTimeLabel: 'FRI 15 · 19:00',
  },
  {
    id: 'evt-career-fair',
    title: 'Engineering Career Fair',
    titleLine1: 'Career Fair',
    dayNumber: '14',
    dayShort: 'THU',
    dateBadge: 'THU 14 · 10:00',
    timeMeta: '10:00 · SPORTS HALL · CAMPUS B',
    venueMeta: 'TUL CAREERS OFFICE',
    organiserId: 'org-careers',
    organiserName: 'TUL Careers Office',
    categorySlugs: ['careers'],
    categoryLabels: ['Careers'],
    poster: 'career',
    featuredRank: 3,
    isWeekend: false,
    sourceCount: 2,
    sources: ['web', 'facebook'],
    savedTimeLabel: 'THU 14 · 10:00',
  },
  {
    id: 'evt-hackathon',
    title: '24h Hackathon: Smart City Łódź',
    dayNumber: '16',
    dayShort: 'SAT',
    dateBadge: 'SAT 16 · 10:00',
    timeMeta: '10:00 · CTI · GROUND FLOOR',
    venueMeta: 'CTI · GROUND FLOOR · BEST ŁÓDŹ',
    organiserId: 'org-best-lodz',
    organiserName: 'BEST Łódź',
    categorySlugs: ['hackathons', 'tech-ai'],
    categoryLabels: ['Hackathons', 'Tech & AI'],
    poster: 'sunset',
    isWeekend: true,
    sourceCount: 2,
    sources: ['instagram', 'facebook'],
    savedTimeLabel: 'SAT 16 · 10:00',
  },
  {
    id: 'evt-climbing',
    title: 'Climbing taster session',
    dayNumber: '19',
    dayShort: 'TUE',
    dateBadge: 'TUE 19 · 17:00',
    timeMeta: '17:00 · SPORTS CENTRE WALL · AZS PŁ',
    venueMeta: 'SPORTS CENTRE WALL · AZS PŁ',
    organiserId: 'org-azs',
    organiserName: 'AZS PŁ',
    categorySlugs: ['sport'],
    categoryLabels: ['Sport'],
    poster: 'climbing',
    isWeekend: false,
    sourceCount: 1,
    sources: ['instagram'],
    savedTimeLabel: 'TUE 19 · 17:00',
  },
  {
    id: 'evt-esn-cafe',
    title: 'ESN Language Café',
    dayNumber: '14',
    dayShort: 'THU',
    dateBadge: 'THU 14 · 19:30',
    timeMeta: '19:30 · CAFÉ OGRÓD, PIOTRKOWSKA · ESN TUL',
    venueMeta: 'CAFÉ OGRÓD, PIOTRKOWSKA',
    organiserId: 'org-esn',
    organiserName: 'ESN TUL',
    categorySlugs: ['exchange-esn'],
    categoryLabels: ['Exchange'],
    poster: 'cafe',
    isWeekend: false,
    sourceCount: 2,
    sources: ['instagram', 'facebook'],
    savedTimeLabel: 'THU 14 · 19:30',
  },
  {
    id: 'evt-film-club',
    title: 'Film club: Kieślowski',
    dayNumber: '13',
    dayShort: 'WED',
    dateBadge: 'WED 13 · 20:00',
    timeMeta: '20:00 · AUDITORIUM B9 · FILM CLUB',
    venueMeta: 'AUDITORIUM B9',
    organiserId: 'org-film',
    organiserName: 'TUL Film Club',
    categorySlugs: ['film-culture'],
    categoryLabels: ['Film & culture'],
    poster: 'film',
    isWeekend: false,
    sourceCount: 1,
    sources: ['facebook'],
    savedTimeLabel: 'WED 13 · 20:00',
  },
];

export function filterAndRankEvents(
  events: EventItem[],
  profile: StudentProfile,
  tab: FeedTab,
  query = '',
): EventItem[] {
  const normalizedQuery = query.trim().toLowerCase();

  let list = events.filter((event) => {
    if (tab === 'weekend' && !event.isWeekend) {
      return false;
    }
    if (tab === 'following' && profile.followedOrgIds.length > 0) {
      return profile.followedOrgIds.includes(event.organiserId);
    }
    if (!normalizedQuery) {
      return true;
    }
    const haystack = [
      event.title,
      event.organiserName,
      event.venueMeta,
      ...event.categoryLabels,
    ]
      .join(' ')
      .toLowerCase();
    return haystack.includes(normalizedQuery);
  });

  if (tab === 'for-you' && profile.interests.length > 0) {
    const interestSet = new Set(profile.interests);
    list = [...list].sort((a, b) => {
      const scoreA =
        a.categorySlugs.filter((slug) => interestSet.has(slug)).length * 10 +
        (a.featuredRank ? 4 - a.featuredRank : 0);
      const scoreB =
        b.categorySlugs.filter((slug) => interestSet.has(slug)).length * 10 +
        (b.featuredRank ? 4 - b.featuredRank : 0);
      return scoreB - scoreA;
    });
  }

  return list;
}

export function getInterestReason(event: EventItem, interests: string[]): string {
  const matched = INTEREST_CATEGORIES.find(
    (cat) => interests.includes(cat.slug) && event.categorySlugs.includes(cat.slug),
  );
  if (matched) {
    return `Because you picked ${matched.label}`;
  }
  return `Popular in ${event.categoryLabels[0] ?? 'campus events'}`;
}
