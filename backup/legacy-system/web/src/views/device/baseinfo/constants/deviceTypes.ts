export const DEFAULT_DEVICE_TYPE_NAME_MAP: Record<string, string> = {
  welding: "焊机",
  cutting: "切割设备",
  assembly: "装配设备",
  cnc_cut: "数控切割机",
  argon_weld: "氩弧焊机",
  submerged_arc: "埋弧焊机",
  server: "服务器",
  network: "网络设备",
  storage: "存储设备",
  security: "安全设备",
  other: "其他",
};

export const DEFAULT_DEVICE_TYPE_ICON_MAP: Record<string, string> = {
  welding: "material-symbols:precision-manufacturing",
  cutting: "material-symbols:content-cut",
  assembly: "material-symbols:build",
  cnc_cut: "material-symbols:content-cut",
  argon_weld: "material-symbols:precision-manufacturing",
  submerged_arc: "material-symbols:electric-bolt",
  server: "material-symbols:dns",
  network: "material-symbols:router",
  storage: "material-symbols:storage",
  security: "material-symbols:security",
  other: "material-symbols:devices",
};

export const DEFAULT_DEVICE_TYPE_COLOR_THEME_MAP: Record<string, string> = {
  welding: "blue",
  cutting: "orange",
  assembly: "purple",
  cnc_cut: "emerald",
  argon_weld: "violet",
  submerged_arc: "amber",
  server: "gray",
  network: "teal",
  storage: "indigo",
  security: "red",
  other: "slate",
};

export const DEFAULT_DEVICE_TYPE_OPTIONS = [
  { label: "焊机", value: "welding" },
  { label: "切割设备", value: "cutting" },
  { label: "装配设备", value: "assembly" },
  { label: "数控切割机", value: "cnc_cut" },
  { label: "氩弧焊机", value: "argon_weld" },
  { label: "埋弧焊机", value: "submerged_arc" },
  { label: "服务器", value: "server" },
  { label: "网络设备", value: "network" },
  { label: "存储设备", value: "storage" },
  { label: "安全设备", value: "security" },
  { label: "其他", value: "other" },
];
