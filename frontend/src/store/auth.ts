import { defineStore } from "pinia";

import {
  fetchCurrentUser,
  login as loginApi,
  logout as logoutApi,
  type CurrentUser,
  type LoginPayload,
} from "@/api/system/auth";
import { useAccessStore } from "@/store/access";
import { clearAccessToken, getAccessToken, setAccessToken } from "@/utils/authStorage";

interface AuthState {
  token: string;
  currentUser: CurrentUser | null;
  initialized: boolean;
}

const LOGIN_SESSION_FLASH_KEY = "aurasenseweb-login-session-flash";

export const useAuthStore = defineStore("auth", {
  state: (): AuthState => ({
    token: getAccessToken(),
    currentUser: null,
    initialized: false,
  }),

  getters: {
    isAuthenticated: (state) => Boolean(state.token && state.currentUser),
    displayName: (state) => state.currentUser?.display_name || state.currentUser?.username || "Admin",
  },

  actions: {
    async initialize() {
      const accessStore = useAccessStore();

      if (this.initialized) {
        return;
      }

      if (!this.token) {
        accessStore.clear();
        this.initialized = true;
        return;
      }

      try {
        this.currentUser = await fetchCurrentUser();
        await accessStore.refresh();
      } catch {
        this.clearSession();
      } finally {
        this.initialized = true;
      }
    },

    async login(payload: LoginPayload) {
      const result = await loginApi(payload);
      await this.completeLogin(result.access_token, result.user);
      return result.user;
    },

    async completeLogin(token: string, user?: CurrentUser | null) {
      const accessStore = useAccessStore();
      this.token = token;
      setAccessToken(token);
      this.currentUser = user ?? (await fetchCurrentUser());
      if (this.currentUser?.current_session_id) {
        window.sessionStorage.setItem(LOGIN_SESSION_FLASH_KEY, this.currentUser.current_session_id);
      }
      await accessStore.refresh();
      this.initialized = true;
      return this.currentUser;
    },

    async fetchCurrentUser() {
      this.currentUser = await fetchCurrentUser();
      this.initialized = true;
      return this.currentUser;
    },

    async logout() {
      const accessStore = useAccessStore();
      try {
        if (this.token) {
          await logoutApi();
        }
      } finally {
        accessStore.clear();
        this.clearSession();
      }
    },

    clearSession() {
      const accessStore = useAccessStore();
      this.token = "";
      this.currentUser = null;
      this.initialized = true;
      clearAccessToken();
      accessStore.clear();
    },
  },
});
