import type { ThemeMode } from '@/types/profile';

export function applyTheme(mode: ThemeMode): void {
  if (typeof document === 'undefined') {
    return;
  }
  const root = document.documentElement;
  if (mode === 'dark') {
    root.classList.add('ua-dark');
  } else {
    root.classList.remove('ua-dark');
  }
}
