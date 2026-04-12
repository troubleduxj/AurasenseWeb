import { vueModules } from "./routes";

const Layout = () => import("@/layout/index.vue");

export function findRouteComponent(path) {
  if (!path || typeof path !== "string") {
    return null;
  }

  let cleanPath = path.startsWith("/") ? path.substring(1) : path;
  cleanPath = cleanPath
    .split("/")
    .filter((segment) => segment.trim() !== "")
    .join("/");

  if (!cleanPath) {
    return null;
  }

  const possiblePaths = [
    `/src/views/${cleanPath}/index.vue`,
    `/src/views/${cleanPath}.vue`,
    `@/views/${cleanPath}/index.vue`,
    `@/views/${cleanPath}.vue`,
    `../views/${cleanPath}/index.vue`,
    `../views/${cleanPath}.vue`,
  ];

  for (const tryPath of possiblePaths) {
    if (vueModules[tryPath]) {
      return vueModules[tryPath];
    }
  }

  const moduleKeys = Object.keys(vueModules);
  for (const moduleKey of moduleKeys) {
    const normalizedKey = moduleKey.replace("/index.vue", "").replace(".vue", "");
    if (normalizedKey.endsWith(cleanPath) || normalizedKey.endsWith(`/${cleanPath}`)) {
      return vueModules[moduleKey];
    }
  }

  return null;
}

export function buildDynamicRoutes(routes = []) {
  const routeItems = Array.isArray(routes)
    ? routes.filter((item) => item && typeof item === "object")
    : [];

  return routeItems.map((e, index) => {
    const rawPath = typeof e.path === "string" ? e.path.trim() : `dynamic-${index + 1}`;
    const normalizedPath = rawPath.startsWith("/") ? rawPath : `/${rawPath}`;
    const routeName = e.name || `DynamicRoute${index + 1}`;

    const route = {
      name: routeName,
      path: normalizedPath,
      component: Layout,
      redirect: e.redirect,
      meta: {
        title: routeName,
        icon: e.icon,
        order: e.order,
        keepAlive: e.keepalive,
        permissions: e.perms ? [e.perms] : [],
        isHidden: e.is_hidden,
      },
      children: [],
    };

    if (e.children && e.children.length > 0) {
      const menuChildren = e.children.filter((child) => {
        const menuType = child.menuType || child.type;
        if (menuType === "button") return false;
        if (!child.path) return false;
        return true;
      });

      route.children = menuChildren.map((e_child, childIndex) => {
        const component = findRouteComponent(e_child.component);
        let childPath = typeof e_child.path === "string" ? e_child.path.trim() : "";
        if (childPath && childPath.startsWith("/")) {
          childPath = childPath.substring(1);
        }
        if (!childPath) {
          childPath = `${routeName.toString().toLowerCase()}-child-${childIndex + 1}`;
        }
        const childName = e_child.name || `${routeName.toString()}Child${childIndex + 1}`;

        const routeInfo = {
          name: childName,
          path: childPath,
          component: component || (() => import("@/views/error-page/404.vue")),
          meta: {
            title: childName,
            icon: e_child.icon,
            order: e_child.order,
            keepAlive: e_child.keepalive,
            permissions: e_child.perms ? [e_child.perms] : [],
            isHidden: e_child.is_hidden,
          },
        };

        if (e_child.name === "菜单管理") {
          routeInfo.name = "SystemMenu";
          if (routeInfo.meta) {
            routeInfo.meta.keepAlive = true;
          }
        }

        return routeInfo;
      });
    } else {
      const component = e.component === "Layout" ? null : findRouteComponent(e.component);
      route.children = [
        {
          name: `${routeName}Default`,
          path: "",
          component: component || (() => import("@/views/error-page/404.vue")),
          meta: {
            title: routeName,
            icon: e.icon,
            order: e.order,
            keepAlive: e.keepalive,
            permissions: e.perms ? [e.perms] : [],
            isHidden: true,
          },
        },
      ];
    }

    return route;
  });
}
