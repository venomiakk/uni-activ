/** Admin sign-in: the shared ADMIN_API_TOKEN, kept in sessionStorage (gone when the tab closes). */
import { defineStore } from "pinia";
import { computed, ref } from "vue";
import { adminSession } from "@/services/api";
import { configureAdminAuth } from "@/services/http";

const KEY = "uniactiv.adminToken";

export const useAdminStore = defineStore("admin", () => {
  const token = ref<string | null>(sessionStorage.getItem(KEY));
  const signedIn = computed(() => !!token.value);
  const onSignedOut: (() => void)[] = [];

  function set(t: string | null) {
    token.value = t;
    if (t) sessionStorage.setItem(KEY, t);
    else sessionStorage.removeItem(KEY);
  }

  configureAdminAuth(
    () => token.value,
    () => {
      set(null);
      onSignedOut.forEach((fn) => fn());
    },
  );

  /** Throws ApiError(401) when the token is wrong. */
  async function signIn(t: string) {
    set(t.trim());
    try {
      await adminSession();
    } catch (e) {
      set(null);
      throw e;
    }
  }

  const signOut = () => set(null);
  const whenSignedOut = (fn: () => void) => onSignedOut.push(fn);

  return { token, signedIn, signIn, signOut, whenSignedOut };
});
