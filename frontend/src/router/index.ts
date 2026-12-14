import { createRouter, createWebHistory } from '@ionic/vue-router';
import type { RouteRecordRaw } from 'vue-router';

import TabsPage from '@/views/TabsPage.vue';

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/tabs/feed',
  },
  {
    path: '/onboarding',
    component: () => import('@/views/OnboardingPage.vue'),
  },
  {
    path: '/tabs/',
    component: TabsPage,
    children: [
      {
        path: '',
        redirect: '/tabs/feed',
      },
      {
        path: 'feed',
        component: () => import('@/views/FeedPage.vue'),
      },
      {
        path: 'search',
        component: () => import('@/views/SearchPage.vue'),
      },
      {
        path: 'calendar',
        component: () => import('@/views/CalendarPage.vue'),
      },
      {
        path: 'clubs',
        component: () => import('@/views/OrganisationsPage.vue'),
      },
      {
        path: 'me',
        component: () => import('@/views/ProfilePage.vue'),
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

export default router;
