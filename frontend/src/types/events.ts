export type PosterVariant =
  | 'orb'
  | 'juwenalia'
  | 'career'
  | 'sunset'
  | 'climbing'
  | 'cafe'
  | 'film';

export type FeedTab = 'for-you' | 'this-week' | 'weekend' | 'following';

export interface InterestCategory {
  slug: string;
  label: string;
  count: number;
  dotColor: string;
}

export interface EventItem {
  id: string;
  title: string;
  titleLine1?: string;
  titleLine2?: string;
  dayNumber: string;
  dayShort: string;
  dateBadge: string;
  timeMeta: string;
  venueMeta: string;
  organiserId: string;
  organiserName: string;
  categorySlugs: string[];
  categoryLabels: string[];
  poster: PosterVariant;
  featuredRank?: number;
  isWeekend?: boolean;
  sourceCount: number;
  sources: Array<'instagram' | 'facebook' | 'web'>;
  savedTimeLabel: string;
}
