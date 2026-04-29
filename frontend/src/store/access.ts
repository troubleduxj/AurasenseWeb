import { defineStore } from "pinia";

import { fetchCurrentUserAccess, type CurrentUserAccess, type SystemMenuNode } from "@/api/system/access";

interface AccessState {
  roles: CurrentUserAccess["roles"];
  permissions: string[];
  menus: SystemMenuNode[];
  loaded: boolean;
}

export const useAccessStore = defineStore("access", {
  state: (): AccessState => ({
    roles: [],
    permissions: [],
    menus: [],
    loaded: false,
  }),

  getters: {
    hasPermission: (state) => (permissionCode: string) => state.permissions.includes(permissionCode),
  },

  actions: {
    async refresh() {
      const snapshot = await fetchCurrentUserAccess();
      this.roles = snapshot.roles;
      this.permissions = snapshot.permissions;
      this.menus = snapshot.menus;
      this.loaded = true;
      return snapshot;
    },

    clear() {
      this.roles = [];
      this.permissions = [];
      this.menus = [];
      this.loaded = false;
    },
  },
});
