/**
 * Mock数据拦截器 - 性能优化版
 * 拦截API请求并返回Mock数据
 */
import { getApiV2Url } from "./api-url";

let mockRules = [];
let rulesCacheTime = 0;
const RULES_CACHE_TTL = 5 * 60 * 1000; // 5分钟缓存

// Mock功能默认禁用，需要手动开启
// 从localStorage读取状态
const savedMockState = localStorage.getItem("mock_enabled");
let mockEnabled = savedMockState === "true";

function isMockDebugEnabled() {
  return (
    import.meta.env.DEV && localStorage.getItem("MOCK_VERBOSE_LOG") === "true"
  );
}

function normalizeApiPath(input = "") {
  let path = String(input).split("?")[0] || "";
  if (!path.startsWith("/")) {
    path = `/${path}`;
  }
  return path.replace(/^\/api\/v2(?=\/|$)/, "");
}

function createBuiltinDashboardRule(method, url) {
  const normalizedMethod = (method || "").toUpperCase();
  if (normalizedMethod !== "GET") {
    return null;
  }

  const normalizedUrl = normalizeApiPath(url);
  const now = new Date();

  if (normalizedUrl === "/devices/statistics/realtime/device-status") {
    return {
      id: "builtin_dashboard_realtime_status",
      name: "内置Mock-焊机实时状态",
      method: "GET",
      url_pattern: "/devices/statistics/realtime/device-status",
      delay: 20,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取设备实时状态成功",
        data: {
          total_devices: 120,
          standby_devices: 36,
          welding_devices: 62,
          alarm_devices: 8,
          shutdown_devices: 14,
          standby_rate: 30,
          welding_rate: 51.67,
          alarm_rate: 6.67,
          shutdown_rate: 11.67,
        },
      },
    };
  }

  if (normalizedUrl === "/devices/statistics/dashboard/online-welding-rate") {
    const dailyData = [];
    for (let i = 6; i >= 0; i -= 1) {
      const d = new Date(now);
      d.setDate(d.getDate() - i);
      dailyData.push({
        date: d.toISOString().split("T")[0],
        online_rate: Math.round(Math.random() * 15 + 80),
        welding_rate: Math.round(Math.random() * 20 + 50),
      });
    }
    return {
      id: "builtin_dashboard_online_welding_rate",
      name: "内置Mock-在线率焊接率",
      method: "GET",
      url_pattern: "/devices/statistics/dashboard/online-welding-rate",
      delay: 25,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取在线率焊接率成功",
        data: {
          online_rate: 87.5,
          welding_rate: 58.2,
          daily_data: dailyData,
        },
      },
    };
  }

  if (
    normalizedUrl === "/devices/statistics/dashboard/alarm-category-summary"
  ) {
    return {
      id: "builtin_dashboard_alarm_category_summary",
      name: "内置Mock-报警类型分布",
      method: "GET",
      url_pattern: "/devices/statistics/dashboard/alarm-category-summary",
      delay: 25,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取报警类型分布成功",
        data: {
          alarm_categories: [
            { alarm_message: "过压报警", record_count: 14 },
            { alarm_message: "过流报警", record_count: 11 },
            { alarm_message: "温度异常", record_count: 7 },
            { alarm_message: "通信异常", record_count: 5 },
          ],
        },
      },
    };
  }

  if (normalizedUrl === "/devices/statistics/dashboard/alarm-record-top") {
    return {
      id: "builtin_dashboard_alarm_record_top",
      name: "内置Mock-报警记录Top",
      method: "GET",
      url_pattern: "/devices/statistics/dashboard/alarm-record-top",
      delay: 25,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取报警Top成功",
        data: {
          alarm_records: [
            {
              rank: 1,
              device_name: "焊机01",
              prod_code: "WLD-001",
              record_time: 8621,
            },
            {
              rank: 2,
              device_name: "焊机07",
              prod_code: "WLD-007",
              record_time: 6512,
            },
            {
              rank: 3,
              device_name: "焊机12",
              prod_code: "WLD-012",
              record_time: 5320,
            },
            {
              rank: 4,
              device_name: "焊机03",
              prod_code: "WLD-003",
              record_time: 4018,
            },
          ],
        },
      },
    };
  }

  if (normalizedUrl === "/devices/statistics/daily-report/summary") {
    return {
      id: "builtin_dashboard_daily_report_summary",
      name: "内置Mock-焊机日报汇总",
      method: "GET",
      url_pattern: "/devices/statistics/daily-report/summary",
      delay: 30,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const result = buildDailyReportDetail(params);
        const rows = result.rows;
        return {
          success: true,
          code: 200,
          message: "获取日报汇总成功",
          data: {
            total_duration: rows.reduce(
              (sum, item) => sum + Number(item.welding_duration_sec || 0),
              0
            ),
            total_wire: rows.reduce(
              (sum, item) => sum + Number(item.wire_consumed_kg || 0),
              0
            ),
            total_gas: rows.reduce(
              (sum, item) => sum + Number(item.gas_consumed_liter || 0),
              0
            ),
            total_energy: rows.reduce(
              (sum, item) => sum + Number(item.energy_consumed_kwh || 0),
              0
            ),
          },
        };
      },
    };
  }

  return null;
}

const BUILTIN_DEVICE_TYPES = [
  {
    id: 1,
    type_code: "welding",
    type_name: "焊机",
    icon: "material-symbols:precision-manufacturing",
    is_active: true,
    description: "焊接生产设备",
    device_model: "ZX7系列",
    extended_info: { card_color_theme: "blue" },
  },
  {
    id: 2,
    type_code: "cutting",
    type_name: "切割机",
    icon: "material-symbols:content-cut",
    is_active: true,
    description: "等离子切割设备",
    device_model: "CT系列",
    extended_info: { card_color_theme: "orange" },
  },
  {
    id: 3,
    type_code: "assembly",
    type_name: "装配设备",
    icon: "material-symbols:build",
    is_active: true,
    description: "装配线设备",
    device_model: "ASM系列",
    extended_info: { card_color_theme: "purple" },
  },
  {
    id: 4,
    type_code: "robot_weld",
    type_name: "机器人焊接单元",
    icon: "material-symbols:smart-toy",
    is_active: true,
    description: "焊接机器人工作站",
    device_model: "RBW系列",
    extended_info: { card_color_theme: "teal" },
  },
  {
    id: 5,
    type_code: "laser_cut",
    type_name: "激光切割机",
    icon: "material-symbols:flare",
    is_active: true,
    description: "高精度激光切割",
    device_model: "LC系列",
    extended_info: { card_color_theme: "red" },
  },
  {
    id: 6,
    type_code: "pipe_weld",
    type_name: "管道焊机",
    icon: "material-symbols:plumbing",
    is_active: true,
    description: "管道自动焊机",
    device_model: "PW系列",
    extended_info: { card_color_theme: "indigo" },
  },
  {
    id: 7,
    type_code: "spot_weld",
    type_name: "点焊机",
    icon: "material-symbols:electric-bolt",
    is_active: true,
    description: "电阻点焊设备",
    device_model: "SW系列",
    extended_info: { card_color_theme: "cyan" },
  },
  {
    id: 8,
    type_code: "cnc_cut",
    type_name: "数控切割机",
    icon: "material-symbols:content-cut",
    is_active: true,
    description: "数控切割平台",
    device_model: "CNC系列",
    extended_info: { card_color_theme: "emerald" },
  },
  {
    id: 9,
    type_code: "line_monitor",
    type_name: "产线监测终端",
    icon: "material-symbols:monitoring",
    is_active: true,
    description: "产线状态采集终端",
    device_model: "LM系列",
    extended_info: { card_color_theme: "slate" },
  },
  {
    id: 10,
    type_code: "argon_weld",
    type_name: "氩弧焊机",
    icon: "material-symbols:precision-manufacturing",
    is_active: true,
    description: "氩弧焊作业设备",
    device_model: "TIG系列",
    extended_info: { card_color_theme: "violet" },
  },
  {
    id: 11,
    type_code: "submerged_arc",
    type_name: "埋弧焊机",
    icon: "material-symbols:electric-bolt",
    is_active: true,
    description: "埋弧焊作业设备",
    device_model: "SAW系列",
    extended_info: { card_color_theme: "amber" },
  },
  {
    id: 12,
    type_code: "legacy_disabled",
    type_name: "历史停用类型",
    icon: "material-symbols:history",
    is_active: false,
    description: "历史数据兼容类型",
    device_model: "Legacy",
    extended_info: { card_color_theme: "gray" },
  },
];

const BUILTIN_MANUFACTURERS = [
  "华联焊机",
  "锐虎机械",
  "海川智能",
  "东成重工",
  "博远自动化",
  "焊科工业",
];
const BUILTIN_DEVICE_MODELS = [
  "ZX7-500",
  "ZX7-400",
  "CT-300",
  "RBW-200",
  "LC-6000",
  "TIG-315",
  "CNC-4500",
];

const BUILTIN_DEVICES = (() => {
  const devices = [];
  for (let i = 1; i <= 72; i += 1) {
    const type = BUILTIN_DEVICE_TYPES[i % (BUILTIN_DEVICE_TYPES.length - 1)];
    const isWelding =
      String(type.type_code).includes("weld") || type.type_code === "welding";
    const prefix = isWelding
      ? "WLD"
      : type.type_code.includes("cut")
      ? "CUT"
      : "DEV";
    const statusCycle = ["online", "running", "idle", "warning", "offline"];
    const deviceStatus = statusCycle[i % statusCycle.length];
    devices.push({
      id: 1000 + i,
      device_code: `${prefix}-${String(i).padStart(3, "0")}`,
      device_name: `${type.type_name}${String(i).padStart(2, "0")}`,
      device_type: type.type_code,
      device_model: BUILTIN_DEVICE_MODELS[i % BUILTIN_DEVICE_MODELS.length],
      manufacturer: BUILTIN_MANUFACTURERS[i % BUILTIN_MANUFACTURERS.length],
      online_address: `10.10.${(i % 12) + 1}.${(i % 240) + 10}`,
      is_locked: i % 4 !== 0,
      location: `焊接车间${(i % 6) + 1}`,
      team_name: `产线${(i % 8) + 1}组`,
      status: deviceStatus,
      device_status: deviceStatus,
      health_score: Math.max(18, 98 - ((i * 7) % 80)),
      attributes: {},
    });
  }
  return devices;
})();

function parseMockRequestParams(config = {}) {
  const params = { ...(config?.params || {}) };
  const url = config?.url || "";
  if (url.includes("?")) {
    const searchParams = new URLSearchParams(url.split("?")[1] || "");
    for (const [key, value] of searchParams.entries()) {
      if (params[key] === undefined) {
        params[key] = value;
      }
    }
  }
  return params;
}

function toPagedResult(items, params = {}) {
  const page = Math.max(Number(params.page) || 1, 1);
  const pageSize = Math.max(
    Number(params.page_size || params.pageSize) || 20,
    1
  );
  const total = items.length;
  const start = (page - 1) * pageSize;
  const data = items.slice(start, start + pageSize);
  return {
    data,
    total,
    meta: {
      page,
      page_size: pageSize,
      total,
    },
  };
}

function hashString(input = "") {
  let hash = 0;
  const source = String(input);
  for (let i = 0; i < source.length; i += 1) {
    hash = (hash << 5) - hash + source.charCodeAt(i);
    hash |= 0;
  }
  return Math.abs(hash);
}

function resolveTimeRange(params = {}) {
  const end =
    Number(params.end_time) ||
    Number(new Date(params.end_date || "").getTime()) ||
    Date.now();
  const start =
    Number(params.start_time) ||
    Number(new Date(params.begin_date || "").getTime()) ||
    end - 60 * 60 * 1000;
  return {
    start: Math.min(start, end),
    end: Math.max(start, end),
  };
}

function buildLinkedRealtimeData(device, params = {}) {
  const now = Date.now();
  const seed = hashString(`${device.device_code}_${Math.floor(now / 60000)}`);
  const mode = seed % 5;
  const statusMap = ["active", "standby", "maintenance", "warning", "active"];
  const deviceStatus = statusMap[mode];
  const baseCurrent = 180 + (seed % 120);
  const baseVoltage = 18 + (seed % 16);
  const weldCurrent =
    deviceStatus === "standby" ? 0 : baseCurrent + (seed % 12);
  const weldVoltage =
    deviceStatus === "standby" ? 0 : baseVoltage + (seed % 10) / 10;
  const typeInfo =
    BUILTIN_DEVICE_TYPES.find(
      (item) => item.type_code === device.device_type
    ) || {};
  const teamCode = (seed % 6) + 1;
  const locationCode = (seed % 18) + 1;

  return {
    device_id: device.id,
    device_code: device.device_code,
    device_name: device.device_name,
    name: device.device_name,
    device_type: device.device_type,
    device_type_code: device.device_type,
    type_code: device.device_type,
    device_type_name: typeInfo.type_name || device.device_type,
    install_location: `焊接车间${teamCode}-${locationCode}`,
    team_name: `产线${teamCode}组`,
    status: deviceStatus,
    device_status: deviceStatus,
    online: deviceStatus !== "maintenance",
    health_status: deviceStatus === "warning" ? "warning" : "healthy",
    health_score: Math.max(50, 98 - (seed % 30)),
    last_maintenance: new Date(
      now - (seed % 15) * 24 * 3600 * 1000
    ).toISOString(),
    next_maintenance: new Date(
      now + ((seed % 25) + 3) * 24 * 3600 * 1000
    ).toISOString(),
    alarms:
      deviceStatus === "warning"
        ? [
            {
              code: "ALM-OVERCURRENT",
              level: "warning",
              message: "焊接电流偏高",
            },
          ]
        : [],
    operator: `操作员${(seed % 9) + 1}`,
    material: ["Q235", "304", "316L", "Q345"][seed % 4],
    preset_current: Number(baseCurrent.toFixed(1)),
    preset_voltage: Number(baseVoltage.toFixed(1)),
    welding_current: Number(weldCurrent.toFixed(1)),
    welding_voltage: Number(weldVoltage.toFixed(1)),
    weld_current: Number(weldCurrent.toFixed(1)),
    weld_voltage: Number(weldVoltage.toFixed(1)),
    wire_feed_speed: Number((4.5 + (seed % 25) / 10).toFixed(2)),
    gas_flow: Number((12 + (seed % 18) / 2).toFixed(2)),
    ts: now,
    timestamp: new Date(now).toISOString(),
    realtime_data: {
      preset_current: Number(baseCurrent.toFixed(1)),
      preset_voltage: Number(baseVoltage.toFixed(1)),
      welding_current: Number(weldCurrent.toFixed(1)),
      welding_voltage: Number(weldVoltage.toFixed(1)),
      weld_current: Number(weldCurrent.toFixed(1)),
      weld_voltage: Number(weldVoltage.toFixed(1)),
      wire_feed_speed: Number((4.5 + (seed % 25) / 10).toFixed(2)),
      gas_flow: Number((12 + (seed % 18) / 2).toFixed(2)),
      status: deviceStatus,
    },
    _linked: {
      source: "builtin-mock",
      relation_key: `${device.device_code}_${params.type_code || "all"}`,
    },
  };
}

function buildLinkedHistoryData(device, params = {}) {
  const { start, end } = resolveTimeRange(params);
  const intervalSec = Math.max(Number(params.interval) || 60, 5);
  const totalPoints = Math.min(
    Math.max(Math.floor((end - start) / (intervalSec * 1000)) + 1, 10),
    5000
  );
  const rows = [];
  const deviceSeed = hashString(device.device_code);

  for (let i = 0; i < totalPoints; i += 1) {
    const ts = start + i * intervalSec * 1000;
    const phase = (deviceSeed % 37) / 3;
    const wavePrimary = Math.sin((i + phase) / 4.5);
    const waveSecondary = Math.sin((i + phase * 2.1) / 11.2) * 0.65;
    const microNoise =
      Math.sin((i + phase) * 0.73) * 0.18 + Math.cos((i + phase) * 0.41) * 0.12;
    const wave = wavePrimary + waveSecondary + microNoise;
    const bias = (deviceSeed % 20) / 10;
    const trend = (i / Math.max(totalPoints, 1) - 0.5) * 4.2;
    const presetCurrent = 220 + bias * 4 + trend;
    const weldCurrent = Math.max(0, presetCurrent + wave * 21);
    const presetVoltage = 24 + bias * 0.8 + trend * 0.03;
    const weldVoltage = Math.max(0, presetVoltage + wave * 1.55);
    const wireFeedSpeed = Math.max(1.2, 5 + bias * 0.4 + wave * 0.45);
    const gasFlow = Math.max(6, 13 + bias * 0.7 + wave * 0.6);

    rows.push({
      ts,
      preset_current: Number(presetCurrent.toFixed(3)),
      preset_voltage: Number(presetVoltage.toFixed(3)),
      weld_current: Number(weldCurrent.toFixed(3)),
      weld_voltage: Number(weldVoltage.toFixed(3)),
      welding_current: Number(weldCurrent.toFixed(3)),
      welding_voltage: Number(weldVoltage.toFixed(3)),
      wire_feed_speed: Number(wireFeedSpeed.toFixed(3)),
      gas_flow: Number(gasFlow.toFixed(3)),
      device_code: device.device_code,
      device_name: device.device_name,
      _linked: {
        source: "builtin-mock",
        relation_key: device.device_code,
      },
    });
  }

  const paged = toPagedResult(rows, params);
  return {
    rows,
    paged,
  };
}

function buildLinkedRepairRecords() {
  const records = [];
  const now = Date.now();
  const statuses = ["planned", "in_progress", "completed", "cancelled"];
  const priorities = ["low", "medium", "high", "urgent"];
  const faultReasons = [
    "过热",
    "电流异常",
    "送丝异常",
    "保护气不足",
    "通信异常",
  ];
  const repairers = ["张工", "李工", "王工", "赵工", "周工", "维护班组A"];
  const brands = ["华联焊机", "锐虎机械", "海川智能", "东成重工", "博远自动化"];
  const companies = ["一车间", "二车间", "三车间"];
  let idCounter = 10001;

  for (const device of BUILTIN_DEVICES) {
    const seed = hashString(device.device_code);
    const recordCount = (seed % 3) + 1;
    for (let i = 0; i < recordCount; i += 1) {
      const status = statuses[(seed + i) % statuses.length];
      const priority = priorities[(seed + i * 2) % priorities.length];
      const createdAt = new Date(
        now - ((seed % 40) + i * 2) * 24 * 3600 * 1000
      );
      const plannedStart = new Date(createdAt.getTime() + 2 * 3600 * 1000);
      const plannedEnd = new Date(plannedStart.getTime() + 6 * 3600 * 1000);
      const completedAt =
        status === "completed"
          ? new Date(plannedEnd.getTime() + ((seed + i) % 3) * 3600 * 1000)
          : null;

      records.push({
        id: idCounter++,
        repair_code: `RR${createdAt.getFullYear()}${String(idCounter).slice(
          -5
        )}`,
        repair_date: createdAt.toISOString().split("T")[0],
        created_at: createdAt.toISOString(),
        updated_at: new Date(createdAt.getTime() + 3600 * 1000).toISOString(),
        device_id: device.id,
        device_code: device.device_code,
        device_name: device.device_name,
        device_type: device.device_type,
        applicant: `报修人${(seed % 9) + 1}`,
        applicant_phone: `1380000${String(seed % 10000).padStart(4, "0")}`,
        maintenance_status: status,
        repair_status: status,
        priority,
        maintenance_type: status === "planned" ? "preventive" : "corrective",
        fault_reason: faultReasons[(seed + i) % faultReasons.length],
        fault_content: `设备${device.device_code}出现${
          faultReasons[(seed + i) % faultReasons.length]
        }，需检修`,
        fault_location: `产线${(seed % 6) + 1}工位${(seed % 12) + 1}`,
        repair_content: "更换易损件并完成参数校准",
        repair_result: status === "completed" ? "resolved" : "pending",
        parts_name: "焊枪组件",
        repairer: repairers[(seed + i) % repairers.length],
        assigned_to: repairers[(seed + i + 1) % repairers.length],
        planned_start_time: plannedStart.toISOString(),
        planned_end_time: plannedEnd.toISOString(),
        repair_completion_date: completedAt
          ? completedAt.toISOString().split("T")[0]
          : null,
        remarks: status === "cancelled" ? "设备停机取消维修" : "",
        is_fault: (seed + i) % 2 === 0,
        frontend_specific_data: {
          brand: brands[(seed + i) % brands.length],
          model: device.device_model,
          pin_type: "标准型",
          company: companies[(seed + i) % companies.length],
          application_department: `机修部${(seed % 3) + 1}`,
          workshop: `焊接车间${(seed % 5) + 1}`,
          construction_unit: "设备运维中心",
          damage_category: "电气故障",
        },
        _linked: {
          source: "builtin-mock",
          relation_key: device.device_code,
        },
      });
    }
  }

  return records.sort(
    (a, b) =>
      new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  );
}

function filterLinkedRepairRecords(records, params = {}) {
  let filtered = [...records];
  const keyword = String(params.keyword || "")
    .trim()
    .toLowerCase();
  const deviceNumber = String(params.device_number || params.device_code || "")
    .trim()
    .toLowerCase();
  const applicant = String(params.applicant || "")
    .trim()
    .toLowerCase();
  const category = String(params.category || params.device_type || "")
    .trim()
    .toLowerCase();
  const status = String(params.maintenance_status || params.repair_status || "")
    .trim()
    .toLowerCase();

  if (deviceNumber) {
    filtered = filtered.filter((item) =>
      String(item.device_code).toLowerCase().includes(deviceNumber)
    );
  }
  if (applicant) {
    filtered = filtered.filter((item) =>
      String(item.applicant).toLowerCase().includes(applicant)
    );
  }
  if (category) {
    filtered = filtered.filter(
      (item) => String(item.device_type).toLowerCase() === category
    );
  }
  if (status) {
    filtered = filtered.filter((item) =>
      String(item.maintenance_status).toLowerCase().includes(status)
    );
  }
  if (keyword) {
    filtered = filtered.filter((item) =>
      [
        item.device_code,
        item.device_name,
        item.applicant,
        item.fault_reason,
        item.repair_content,
      ]
        .join(" ")
        .toLowerCase()
        .includes(keyword)
    );
  }

  if (params.start_date) {
    const startDate = new Date(params.start_date).getTime();
    filtered = filtered.filter(
      (item) => new Date(item.repair_date).getTime() >= startDate
    );
  }
  if (params.end_date) {
    const endDate = new Date(params.end_date).getTime();
    filtered = filtered.filter(
      (item) => new Date(item.repair_date).getTime() <= endDate
    );
  }

  return filtered;
}

const BUILTIN_REPAIR_RECORDS = buildLinkedRepairRecords();

function buildStatisticsPoints(params = {}) {
  const { start, end } = resolveTimeRange({
    start_time: params.start_time,
    end_time: params.end_time,
    begin_date: params.start_date || params.begin_date,
    end_date: params.end_date,
  });
  const daysDiff = Math.floor((end - start) / (24 * 3600 * 1000)) + 1;
  const isHourly = daysDiff <= 3;
  const points = [];
  if (isHourly) {
    const totalHours = Math.max(daysDiff * 24, 24);
    for (let i = 0; i < totalHours; i += 1) {
      points.push(start + i * 3600 * 1000);
    }
  } else {
    for (let i = 0; i < daysDiff; i += 1) {
      points.push(start + i * 24 * 3600 * 1000);
    }
  }
  return { points, isHourly };
}

function buildOnlineRateStatistics(params = {}) {
  const { points, isHourly } = buildStatisticsPoints(params);
  const typeCode = String(params.device_type || "")
    .trim()
    .toLowerCase();
  const relatedDevices = typeCode
    ? BUILTIN_DEVICES.filter((item) => item.device_type === typeCode)
    : BUILTIN_DEVICES;
  const totalDevices = Math.max(relatedDevices.length, 1);
  return points.map((ts, index) => {
    const seed = hashString(`${typeCode || "all"}_${ts}_${index}`);
    const phase = (index + (seed % 9)) / (isHourly ? 4.2 : 2.8);
    const onlineRate = Math.max(
      58,
      Math.min(99, 81 + Math.sin(phase) * 14 + Math.cos(phase * 0.35) * 6)
    );
    const utilizationRate = Math.max(
      32,
      Math.min(95, 63 + Math.sin(phase * 1.3) * 18 + Math.cos(phase * 0.55) * 5)
    );
    const onlineDuration = Number(
      ((isHourly ? 1 : 24) * (onlineRate / 100)).toFixed(2)
    );
    const weldingDuration = Number(
      (onlineDuration * (utilizationRate / 100)).toFixed(2)
    );
    const standbyDuration = Number(
      Math.max(0, onlineDuration - weldingDuration).toFixed(2)
    );
    const alarmDuration = Number(
      ((isHourly ? 1 : 24) * (1 - onlineRate / 100) * 0.35).toFixed(2)
    );
    const offlineDuration = Number(
      Math.max(0, (isHourly ? 1 : 24) - onlineDuration - alarmDuration).toFixed(
        2
      )
    );
    return {
      date: ts,
      weldingDuration,
      standbyDuration,
      alarmDuration,
      offlineDuration,
      onlineDuration,
      onlineRate: Number(onlineRate.toFixed(1)),
      weldingRate: Number(utilizationRate.toFixed(1)),
      utilizationRate: Number(utilizationRate.toFixed(1)),
      totalDevices,
      onlineDevices: Math.round(totalDevices * (onlineRate / 100)),
    };
  });
}

function buildWeldingTimeStatistics(params = {}) {
  const { points, isHourly } = buildStatisticsPoints(params);
  const typeCode = String(params.device_type || "")
    .trim()
    .toLowerCase();
  const relatedDevices = typeCode
    ? BUILTIN_DEVICES.filter((item) => item.device_type === typeCode)
    : BUILTIN_DEVICES;
  const activeDevices = Math.max(Math.floor(relatedDevices.length * 0.72), 8);
  return points.map((ts, index) => {
    const phase = index / (isHourly ? 5.2 : 3.4);
    const weldTime = isHourly
      ? 1.8 + Math.sin(phase) * 0.9 + Math.cos(phase * 0.6) * 0.25
      : 7.5 + Math.sin(phase) * 2.2 + Math.cos(phase * 0.55) * 0.7;
    const avgWeldTime = weldTime / Math.max(activeDevices / 10, 1);
    const efficiency = Math.max(
      45,
      Math.min(96, 76 + Math.sin(phase * 1.1) * 11)
    );
    const maxWeldTime = weldTime + (isHourly ? 0.5 : 1.8);
    const minWeldTime = Math.max(0.1, weldTime - (isHourly ? 0.7 : 2.2));
    return {
      date: ts,
      totalWeldTime: Number(weldTime.toFixed(1)),
      avgWeldTime: Number(avgWeldTime.toFixed(1)),
      weldingEfficiency: Number(efficiency.toFixed(1)),
      activeDevices,
      maxWeldTime: Number(maxWeldTime.toFixed(1)),
      minWeldTime: Number(minWeldTime.toFixed(1)),
      weldCount: Math.max(1, Math.round(weldTime * (isHourly ? 2.8 : 8.5))),
    };
  });
}

function buildUseRecordList(params = {}) {
  const { points } = buildStatisticsPoints(params);
  const deviceCode = String(params.deviceCode || params.device_code || "")
    .trim()
    .toLowerCase();
  const sourceDevices = deviceCode
    ? BUILTIN_DEVICES.filter((item) =>
        String(item.device_code).toLowerCase().includes(deviceCode)
      )
    : BUILTIN_DEVICES.filter((item) =>
        String(item.device_type).includes("weld")
      );
  const devices =
    sourceDevices.length > 0 ? sourceDevices : BUILTIN_DEVICES.slice(0, 16);
  const rows = [];
  points.slice(0, 160).forEach((ts, idx) => {
    const device = devices[idx % devices.length];
    const seed = hashString(`${device.device_code}_${ts}`);
    const durationSec = 240 + (seed % 1400);
    const avgCurrent = 180 + (seed % 120);
    const avgVoltage = 18 + (seed % 14) / 1.3;
    const wireConsumption = Number(
      (durationSec / 600 + (seed % 30) / 100).toFixed(3)
    );
    rows.push({
      id: `${device.device_code}_${ts}`,
      device_code: device.device_code,
      ts,
      weld_end_time: ts + durationSec * 1000,
      spec_match_rate: Number((82 + (seed % 18)).toFixed(1)),
      avg_current: Number(avgCurrent.toFixed(2)),
      avg_voltage: Number(avgVoltage.toFixed(2)),
      wire_consumption: wireConsumption,
      duration_sec: durationSec,
      _linked: {
        source: "builtin-mock",
        relation_key: device.device_code,
      },
    });
  });
  const paged = toPagedResult(rows, params);
  return { rows, paged };
}

function buildDailyReportDetail(params = {}) {
  const reportDate =
    params.report_date || new Date().toISOString().slice(0, 10);
  const selectedGroup = String(
    params.device_group || params.operator || ""
  ).trim();
  const selectedShift = String(params.shift || "").trim();
  const selectedCode = String(params.prod_code || "")
    .trim()
    .toLowerCase();
  const source = BUILTIN_DEVICES.filter((item) => {
    if (
      selectedCode &&
      !String(item.device_code).toLowerCase().includes(selectedCode)
    ) {
      return false;
    }
    return true;
  });
  const devices = (
    source.length > 0 ? source.slice(0, 56) : BUILTIN_DEVICES.slice(0, 56)
  ).filter(
    (item) =>
      String(item.device_type).includes("weld") ||
      item.device_type === "welding"
  );
  const shifts = ["morning", "afternoon", "night"];
  const shiftNameMap = {
    morning: "早班",
    afternoon: "中班",
    night: "夜班",
  };
  const groups = ["workshop_a", "workshop_b", "workshop_c", "workshop_d"];
  const groupNameMap = {
    workshop_a: "生产车间A",
    workshop_b: "生产车间B",
    workshop_c: "生产车间C",
    workshop_d: "生产车间D",
  };
  const groupProfileMap = {
    workshop_a: {
      productivity: 1.12,
      wireFactor: 0.92,
      gasFactor: 0.95,
      energyFactor: 0.96,
    },
    workshop_b: {
      productivity: 1.0,
      wireFactor: 1.0,
      gasFactor: 1.0,
      energyFactor: 1.0,
    },
    workshop_c: {
      productivity: 0.94,
      wireFactor: 1.08,
      gasFactor: 1.05,
      energyFactor: 1.08,
    },
    workshop_d: {
      productivity: 0.88,
      wireFactor: 1.14,
      gasFactor: 1.12,
      energyFactor: 1.16,
    },
  };
  const shiftLoadMap = {
    morning: 1.08,
    afternoon: 1.0,
    night: 0.83,
  };

  const rows = devices.map((device, idx) => {
    const seed = hashString(`${device.device_code}_${reportDate}`);
    const shift = shifts[(seed + idx) % shifts.length];
    const operator = groups[(seed + idx) % groups.length];
    const groupProfile =
      groupProfileMap[operator] || groupProfileMap.workshop_b;
    const shiftLoad = shiftLoadMap[shift] || 1;
    const typeFactor = String(device.device_type).includes("robot")
      ? 1.08
      : String(device.device_type).includes("argon")
      ? 0.94
      : String(device.device_type).includes("submerged")
      ? 1.14
      : String(device.device_type).includes("pipe")
      ? 1.03
      : 1;
    const daySeed = hashString(`${reportDate}_${operator}_${shift}`);
    const planHours = 5.2 + ((daySeed + idx) % 22) / 10;
    const jitter = 0.88 + (seed % 19) / 100;
    const durationHours =
      planHours * shiftLoad * groupProfile.productivity * typeFactor * jitter;
    const duration = Math.max(Math.round(durationHours * 3600), 1500);
    const wirePerHour =
      0.72 * groupProfile.wireFactor * (0.92 + typeFactor * 0.12);
    const gasPerHour = 155 * groupProfile.gasFactor * (0.9 + typeFactor * 0.1);
    const energyPerHour =
      6.2 * groupProfile.energyFactor * (0.86 + typeFactor * 0.16);
    return {
      id: `${reportDate}_${device.device_code}`,
      prod_code: device.device_code,
      device_code: device.device_code,
      device_name: device.device_name,
      report_date: reportDate,
      operator,
      operator_name: groupNameMap[operator] || operator,
      shift,
      shift_name: shiftNameMap[shift] || shift,
      welding_duration_sec: duration,
      wire_consumed_kg: Number(
        ((duration / 3600) * wirePerHour + (seed % 9) / 20).toFixed(3)
      ),
      gas_consumed_liter: Number(
        ((duration / 3600) * gasPerHour + (seed % 13) * 1.1).toFixed(2)
      ),
      energy_consumed_kwh: Number(
        ((duration / 3600) * energyPerHour + (seed % 7) / 6).toFixed(3)
      ),
      _linked: {
        source: "builtin-mock",
        relation_key: device.device_code,
      },
    };
  });

  const filtered = rows.filter((item) => {
    if (selectedGroup && item.operator !== selectedGroup) return false;
    if (selectedShift && item.shift !== selectedShift) return false;
    return true;
  });
  const paged = toPagedResult(filtered, params);
  return { rows: filtered, paged };
}

function createBuiltinDeviceManagementRule(method, url) {
  const normalizedMethod = (method || "").toUpperCase();
  const normalizedUrl = normalizeApiPath(url);
  const linkedRepairRecords = BUILTIN_REPAIR_RECORDS;

  if (normalizedMethod === "GET" && normalizedUrl === "/devices/types") {
    return {
      id: "builtin_device_types_list",
      name: "内置Mock-设备类型列表",
      method: "GET",
      url_pattern: "/devices/types",
      delay: 15,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const typeName = String(params.type_name || "")
          .trim()
          .toLowerCase();
        const typeCode = String(params.type_code || "")
          .trim()
          .toLowerCase();
        const isActiveRaw = params.is_active;
        const isActiveFilter =
          isActiveRaw === undefined || isActiveRaw === ""
            ? undefined
            : String(isActiveRaw) === "true";

        let filtered = [...BUILTIN_DEVICE_TYPES];
        if (typeName) {
          filtered = filtered.filter((item) =>
            String(item.type_name).toLowerCase().includes(typeName)
          );
        }
        if (typeCode) {
          filtered = filtered.filter((item) =>
            String(item.type_code).toLowerCase().includes(typeCode)
          );
        }
        if (isActiveFilter !== undefined) {
          filtered = filtered.filter(
            (item) => item.is_active === isActiveFilter
          );
        }

        const paged = toPagedResult(filtered, params);
        return {
          success: true,
          code: 200,
          message: "获取设备类型列表成功",
          data: paged.data,
          total: paged.total,
          meta: paged.meta,
        };
      },
    };
  }

  if (normalizedMethod === "GET" && normalizedUrl === "/devices") {
    return {
      id: "builtin_devices_list",
      name: "内置Mock-设备列表",
      method: "GET",
      url_pattern: "/devices",
      delay: 20,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const deviceType = String(params.device_type || "")
          .trim()
          .toLowerCase();
        const deviceName = String(params.device_name || "")
          .trim()
          .toLowerCase();
        const deviceCode = String(params.device_code || "")
          .trim()
          .toLowerCase();

        let filtered = [...BUILTIN_DEVICES];
        if (deviceType) {
          filtered = filtered.filter(
            (item) => String(item.device_type).toLowerCase() === deviceType
          );
        }
        if (deviceName) {
          filtered = filtered.filter((item) =>
            String(item.device_name).toLowerCase().includes(deviceName)
          );
        }
        if (deviceCode) {
          filtered = filtered.filter((item) =>
            String(item.device_code).toLowerCase().includes(deviceCode)
          );
        }

        const paged = toPagedResult(filtered, params);
        const records = paged.data.map((item) => ({
          ...item,
          type_code: item.device_type,
          device_type_code: item.device_type,
          online: item.device_status !== "offline",
        }));
        return {
          success: true,
          code: 200,
          message: "获取设备列表成功",
          data: records,
          records,
          pagination: paged.meta,
          total: paged.total,
          meta: paged.meta,
        };
      },
    };
  }

  if (normalizedMethod === "GET" && normalizedUrl === "/devices/statistics") {
    const total = BUILTIN_DEVICES.length;
    const maintenanceCount = BUILTIN_REPAIR_RECORDS.filter(
      (item) => item.maintenance_status === "in_progress"
    ).length;
    const warningCount = Math.max(Math.floor(total * 0.08), 2);
    const offlineCount = Math.max(Math.floor(total * 0.12), 3);
    const onlineCount = Math.max(total - warningCount - offlineCount, 0);
    return {
      id: "builtin_devices_statistics",
      name: "内置Mock-设备统计",
      method: "GET",
      url_pattern: "/devices/statistics",
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取设备统计成功",
        data: {
          total_devices: total,
          online_devices: onlineCount,
          warning_devices: warningCount,
          offline_devices: offlineCount,
          maintenance_devices: maintenanceCount,
        },
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/devices/monitoring/realtime"
  ) {
    return {
      id: "builtin_devices_monitoring_realtime",
      name: "内置Mock-设备实时监测",
      method: "GET",
      url_pattern: "/devices/monitoring/realtime",
      delay: 25,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const typeCode = String(params.type_code || params.device_type || "")
          .trim()
          .toLowerCase();
        const requestedCodes = Array.isArray(params.device_codes)
          ? params.device_codes.map((item) => String(item))
          : String(params.device_codes || "")
              .split(",")
              .map((item) => item.trim())
              .filter(Boolean);

        let filtered = [...BUILTIN_DEVICES];
        if (typeCode) {
          filtered = filtered.filter(
            (item) => String(item.device_type).toLowerCase() === typeCode
          );
        }
        if (requestedCodes.length > 0) {
          const codeSet = new Set(requestedCodes);
          filtered = filtered.filter((item) =>
            codeSet.has(String(item.device_code))
          );
        }

        const page = Math.max(Number(params.page) || 1, 1);
        const pageSize = Math.max(
          Number(params.page_size || params.pageSize) || 20,
          1
        );
        const total = filtered.length;
        const start = (page - 1) * pageSize;
        const pageDevices = filtered.slice(start, start + pageSize);
        const items = pageDevices.map((device) =>
          buildLinkedRealtimeData(device, params)
        );

        return {
          success: true,
          code: 200,
          message: "获取设备实时监测数据成功",
          data: {
            items,
            total,
            page,
            page_size: pageSize,
          },
          items,
          total,
          meta: {
            page,
            page_size: pageSize,
            total,
          },
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    /^\/devices\/[^/]+\/history$/.test(normalizedUrl)
  ) {
    return {
      id: "builtin_devices_history_data",
      name: "内置Mock-设备历史数据",
      method: "GET",
      url_pattern: "/devices/{id}/history",
      delay: 20,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const pathMatch = normalizedUrl.match(/^\/devices\/([^/]+)\/history$/);
        const rawId = pathMatch?.[1];
        const device = BUILTIN_DEVICES.find(
          (item) =>
            String(item.id) === String(rawId) ||
            String(item.device_code) === String(rawId)
        );

        if (!device) {
          return {
            success: false,
            code: 404,
            message: "设备不存在",
            data: [],
            total: 0,
          };
        }

        const history = buildLinkedHistoryData(device, params);
        return {
          success: true,
          code: 200,
          message: "获取设备历史数据成功",
          data: history.paged.data,
          total: history.paged.total,
          meta: history.paged.meta,
          _linked: {
            source: "builtin-mock",
            device_code: device.device_code,
          },
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    /^\/chart-configs\/[^/]+$/.test(normalizedUrl)
  ) {
    const configCode =
      normalizedUrl.split("/").pop() || "device_history_default";
    return {
      id: `builtin_chart_config_${configCode}`,
      name: "内置Mock-图表配置",
      method: "GET",
      url_pattern: "/chart-configs/{chart_code}",
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取图表配置成功",
        data: {
          chart_code: configCode,
          chart_name: "设备历史参数",
          chart_type: "line",
          series_config: [
            { field: "preset_current", color: "#ff4d4f" },
            { field: "preset_voltage", color: "#1890ff" },
            { field: "weld_current", color: "#ff7a45" },
            { field: "weld_voltage", color: "#40a9ff" },
            { field: "wire_feed_speed", color: "#52c41a" },
            { field: "gas_flow", color: "#722ed1" },
          ],
          threshold_lines: [],
          tooltip_config: {},
          legend_config: {},
        },
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/statistics/online-rate"
  ) {
    return {
      id: "builtin_statistics_online_rate",
      name: "内置Mock-在线率统计",
      method: "GET",
      url_pattern: "/statistics/online-rate",
      delay: 15,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const data = buildOnlineRateStatistics(params);
        return {
          success: true,
          code: 200,
          message: "获取在线率统计成功",
          data,
          total: data.length,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    (normalizedUrl === "/statistics/welding-time" ||
      normalizedUrl === "/statistics/weld-time")
  ) {
    return {
      id: "builtin_statistics_welding_time",
      name: "内置Mock-焊接时长统计",
      method: "GET",
      url_pattern: "/statistics/welding-time",
      delay: 15,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const data = buildWeldingTimeStatistics(params);
        return {
          success: true,
          code: 200,
          message: "获取焊接时长统计成功",
          data,
          total: data.length,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/devices/statistics/use-record/list"
  ) {
    return {
      id: "builtin_statistics_use_record_list",
      name: "内置Mock-焊接记录统计列表",
      method: "GET",
      url_pattern: "/devices/statistics/use-record/list",
      delay: 18,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const result = buildUseRecordList(params);
        return {
          success: true,
          code: 200,
          message: "获取焊接记录成功",
          data: result.paged.data,
          total: result.paged.total,
          meta: result.paged.meta,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/statistics/welding-records"
  ) {
    return {
      id: "builtin_statistics_welding_records",
      name: "内置Mock-焊接记录统计",
      method: "GET",
      url_pattern: "/statistics/welding-records",
      delay: 18,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const result = buildUseRecordList(params);
        return {
          success: true,
          code: 200,
          message: "获取焊接记录统计成功",
          data: result.paged.data,
          total: result.paged.total,
          meta: result.paged.meta,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/devices/statistics/daily-report/detail"
  ) {
    return {
      id: "builtin_statistics_daily_report_detail",
      name: "内置Mock-焊机日报详情",
      method: "GET",
      url_pattern: "/devices/statistics/daily-report/detail",
      delay: 16,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const result = buildDailyReportDetail(params);
        return {
          success: true,
          code: 200,
          message: "获取焊机日报详情成功",
          data: result.paged.data,
          total: result.paged.total,
          meta: {
            total: result.paged.total,
            pagination: result.paged.meta,
          },
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/devices/statistics/daily-report/summary"
  ) {
    return {
      id: "builtin_statistics_daily_report_summary",
      name: "内置Mock-焊机日报汇总",
      method: "GET",
      url_pattern: "/devices/statistics/daily-report/summary",
      delay: 12,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const result = buildDailyReportDetail(params);
        const rows = result.rows;
        return {
          success: true,
          code: 200,
          message: "获取焊机日报汇总成功",
          data: {
            total_duration: rows.reduce(
              (sum, item) => sum + Number(item.welding_duration_sec || 0),
              0
            ),
            total_wire: rows.reduce(
              (sum, item) => sum + Number(item.wire_consumed_kg || 0),
              0
            ),
            total_gas: rows.reduce(
              (sum, item) => sum + Number(item.gas_consumed_liter || 0),
              0
            ),
            total_energy: rows.reduce(
              (sum, item) => sum + Number(item.energy_consumed_kwh || 0),
              0
            ),
          },
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/device/maintenance/repair-records"
  ) {
    return {
      id: "builtin_repair_records_list",
      name: "内置Mock-维修记录列表",
      method: "GET",
      url_pattern: "/device/maintenance/repair-records",
      delay: 15,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        const filtered = filterLinkedRepairRecords(linkedRepairRecords, params);
        const paged = toPagedResult(filtered, params);
        return {
          success: true,
          code: 200,
          message: "获取维修记录成功",
          data: {
            records: paged.data,
            pagination: paged.meta,
          },
          total: paged.total,
          meta: paged.meta,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    /^\/device\/maintenance\/repair-records\/[^/]+$/.test(normalizedUrl)
  ) {
    return {
      id: "builtin_repair_record_detail",
      name: "内置Mock-维修记录详情",
      method: "GET",
      url_pattern: "/device/maintenance/repair-records/{id}",
      delay: 10,
      response_code: 200,
      response_data: () => {
        const id = normalizedUrl.split("/").pop();
        const found = linkedRepairRecords.find(
          (item) => String(item.id) === String(id)
        );
        return {
          success: true,
          code: 200,
          message: "获取维修记录详情成功",
          data: found || linkedRepairRecords[0],
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/device/maintenance/repair-records/statistics"
  ) {
    return {
      id: "builtin_repair_records_statistics",
      name: "内置Mock-维修记录统计",
      method: "GET",
      url_pattern: "/device/maintenance/repair-records/statistics",
      delay: 12,
      response_code: 200,
      response_data: () => {
        const status_statistics = linkedRepairRecords.reduce((acc, item) => {
          const key = item.maintenance_status;
          acc[key] = (acc[key] || 0) + 1;
          return acc;
        }, {});
        const priority_statistics = linkedRepairRecords.reduce((acc, item) => {
          const key = item.priority;
          acc[key] = (acc[key] || 0) + 1;
          return acc;
        }, {});
        const device_type_statistics = linkedRepairRecords.reduce(
          (acc, item) => {
            const key = item.device_type;
            acc[key] = (acc[key] || 0) + 1;
            return acc;
          },
          {}
        );
        const monthly_statistics = {};
        linkedRepairRecords.forEach((item) => {
          const d = new Date(item.created_at);
          const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(
            2,
            "0"
          )}`;
          monthly_statistics[key] = (monthly_statistics[key] || 0) + 1;
        });
        return {
          success: true,
          code: 200,
          message: "获取维修统计成功",
          data: {
            total_records: linkedRepairRecords.length,
            status_statistics,
            priority_statistics,
            device_type_statistics,
            monthly_statistics,
          },
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/device/maintenance/records"
  ) {
    return {
      id: "builtin_maintenance_records_list",
      name: "内置Mock-维护记录列表",
      method: "GET",
      url_pattern: "/device/maintenance/records",
      delay: 12,
      response_code: 200,
      response_data: (config) => {
        const params = parseMockRequestParams(config);
        let records = [...linkedRepairRecords];
        if (params.maintenance_status) {
          records = records.filter(
            (item) => item.maintenance_status === params.maintenance_status
          );
        }
        const paged = toPagedResult(records, params);
        return {
          success: true,
          code: 200,
          message: "获取维护记录成功",
          data: {
            records: paged.data,
            pagination: paged.meta,
          },
          total: paged.total,
          meta: paged.meta,
        };
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    normalizedUrl === "/device/maintenance/statistics"
  ) {
    return {
      id: "builtin_maintenance_statistics",
      name: "内置Mock-维护看板统计",
      method: "GET",
      url_pattern: "/device/maintenance/statistics",
      delay: 10,
      response_code: 200,
      response_data: () => {
        const monthly_statistics = {};
        const now = new Date();
        for (let i = 5; i >= 0; i -= 1) {
          const d = new Date(now.getFullYear(), now.getMonth() - i, 1);
          const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(
            2,
            "0"
          )}`;
          monthly_statistics[key] = 0;
        }
        linkedRepairRecords.forEach((item) => {
          const d = new Date(item.created_at);
          const key = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(
            2,
            "0"
          )}`;
          if (monthly_statistics[key] !== undefined) {
            monthly_statistics[key] = (monthly_statistics[key] || 0) + 1;
          }
        });
        Object.keys(monthly_statistics).forEach((key, index) => {
          if (monthly_statistics[key] === 0) {
            monthly_statistics[key] =
              6 + ((index + linkedRepairRecords.length) % 9);
          }
        });
        const healthRanking = [...BUILTIN_DEVICES]
          .map((item) => ({
            id: item.id,
            device_code: item.device_code,
            device_name: item.device_name,
            location: item.location || item.team_name || "-",
            health: item.health_score || 85,
            device_status: item.device_status || item.status || "online",
          }))
          .sort((a, b) => b.health - a.health);

        return {
          success: true,
          code: 200,
          message: "获取维护统计成功",
          data: {
            monthly_statistics,
            planned_count: linkedRepairRecords.filter(
              (item) => item.maintenance_status === "planned"
            ).length,
            in_progress_count: linkedRepairRecords.filter(
              (item) => item.maintenance_status === "in_progress"
            ).length,
            completed_count: linkedRepairRecords.filter(
              (item) => item.maintenance_status === "completed"
            ).length,
            top_health_devices: healthRanking.slice(0, 10),
            attention_devices: healthRanking
              .filter((item) => item.health >= 60 && item.health < 90)
              .slice(0, 10),
            urgent_devices: healthRanking
              .filter((item) => item.health < 60)
              .slice(0, 10),
          },
        };
      },
    };
  }
  if (
    normalizedMethod === "POST" &&
    (normalizedUrl === "/device/maintenance/repair-records" ||
      normalizedUrl === "/device/maintenance/repair-records/batch-delete")
  ) {
    return {
      id: "builtin_repair_records_mutation",
      name: "内置Mock-维修记录写操作",
      method: "POST",
      url_pattern: normalizedUrl,
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "操作成功",
        data: true,
      },
    };
  }

  if (
    (normalizedMethod === "PUT" &&
      /^\/device\/maintenance\/repair-records\/[^/]+$/.test(normalizedUrl)) ||
    (normalizedMethod === "DELETE" &&
      /^\/device\/maintenance\/repair-records\/[^/]+$/.test(normalizedUrl))
  ) {
    return {
      id: "builtin_repair_records_update_delete",
      name: "内置Mock-维修记录更新删除",
      method: normalizedMethod,
      url_pattern: normalizedUrl,
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "操作成功",
        data: true,
      },
    };
  }

  if (
    normalizedMethod === "GET" &&
    /^\/devices\/\d+\/related-counts$/.test(normalizedUrl)
  ) {
    return {
      id: "builtin_device_related_counts",
      name: "内置Mock-设备关联统计",
      method: "GET",
      url_pattern: "/devices/{id}/related-counts",
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "获取关联统计成功",
        data: {
          process_monitoring: 0,
          process_executions: 0,
          processes: 0,
          maintenance_reminders: 0,
          maintenance_plans: 0,
          repair_records: 0,
          maintenance_records: 0,
          alarm_history: 0,
        },
      },
    };
  }

  if (
    normalizedMethod === "POST" &&
    (normalizedUrl === "/devices" ||
      normalizedUrl === "/devices/batch-delete" ||
      normalizedUrl === "/devices/types" ||
      normalizedUrl === "/devices/types/batch-delete")
  ) {
    return {
      id: `builtin_mutation_${normalizedUrl.replace(/[/-]/g, "_")}`,
      name: "内置Mock-写操作成功",
      method: "POST",
      url_pattern: normalizedUrl,
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "操作成功",
        data: true,
      },
    };
  }

  if (
    (normalizedMethod === "PUT" &&
      /^\/devices(\/types)?\/[^/]+$/.test(normalizedUrl)) ||
    (normalizedMethod === "DELETE" &&
      (/^\/devices\/[^/]+$/.test(normalizedUrl) ||
        /^\/devices\/types\/[^/]+$/.test(normalizedUrl)))
  ) {
    return {
      id: `builtin_mutation_${normalizedMethod.toLowerCase()}_${normalizedUrl.replace(
        /[/-]/g,
        "_"
      )}`,
      name: "内置Mock-更新删除成功",
      method: normalizedMethod,
      url_pattern: normalizedUrl,
      delay: 10,
      response_code: 200,
      response_data: {
        success: true,
        code: 200,
        message: "操作成功",
        data: true,
      },
    };
  }

  return null;
}

if (isMockDebugEnabled()) {
  console.log("[Mock拦截器] 初始化状态:", mockEnabled ? "已启用" : "已禁用");
}

/**
 * 从服务器加载Mock规则
 */
export async function loadMockRules(forceReload = false) {
  // 如果缓存未过期且非强制刷新，直接返回缓存的规则
  if (
    !forceReload &&
    mockRules.length > 0 &&
    Date.now() - rulesCacheTime < RULES_CACHE_TTL
  ) {
    if (isMockDebugEnabled()) {
      console.log(`[Mock拦截器] 使用缓存的 ${mockRules.length} 条规则`);
    }
    return mockRules;
  }

  try {
    const response = await fetch(getApiV2Url("/mock-data/active/list"));
    const result = await response.json();

    if (result.code === 200) {
      mockRules = result.data || [];
      rulesCacheTime = Date.now();
      if (isMockDebugEnabled()) {
        console.log(
          `[Mock拦截器] 从服务器加载了 ${mockRules.length} 条Mock规则`
        );
      }
      return mockRules;
    }
  } catch (error) {
    console.error("[Mock拦截器] 加载Mock规则失败:", error);
  }
  return [];
}

/**
 * 启用Mock
 */
export function enableMock() {
  mockEnabled = true;
  if (isMockDebugEnabled()) {
    console.log("[Mock拦截器] Mock已启用");
  }
  // 保存到localStorage
  localStorage.setItem("mock_enabled", "true");
}

/**
 * 禁用Mock
 */
export function disableMock() {
  mockEnabled = false;
  if (isMockDebugEnabled()) {
    console.log("[Mock拦截器] Mock已禁用");
  }
  // 保存到localStorage
  localStorage.setItem("mock_enabled", "false");
}

/**
 * 检查Mock是否启用
 */
export function isMockEnabled() {
  // 从localStorage读取状态
  const saved = localStorage.getItem("mock_enabled");
  if (saved !== null) {
    mockEnabled = saved === "true";
  }
  return mockEnabled;
}

/**
 * 切换Mock状态
 */
export function toggleMock() {
  if (mockEnabled) {
    disableMock();
  } else {
    enableMock();
  }
  return mockEnabled;
}

/**
 * 匹配URL模式
 * 支持通配符 * 和 ** 以及正则表达式
 */
function matchUrlPattern(url, pattern) {
  let urlPath = normalizeApiPath(url);
  let normalizedPattern = normalizeApiPath(pattern);

  if (!normalizedPattern.startsWith("/")) {
    normalizedPattern = `/${normalizedPattern}`;
  }

  try {
    let regexPattern = normalizedPattern;
    const regexIndicators = ["[", "]", "(", ")", "{", "}", "+", "?", "|"];
    const isRegexPattern =
      normalizedPattern.startsWith("^") ||
      normalizedPattern.endsWith("$") ||
      normalizedPattern.includes(".*") ||
      regexIndicators.some((token) => normalizedPattern.includes(token));

    if (isRegexPattern) {
      if (!normalizedPattern.startsWith("^")) {
        regexPattern = "^" + regexPattern;
      }
      if (
        !normalizedPattern.endsWith("$") &&
        !normalizedPattern.includes(".*")
      ) {
        regexPattern = regexPattern + "$";
      }
    } else {
      regexPattern = normalizedPattern
        .replace(/[.+?^${}()|[\]\\]/g, "\\$&")
        .replace(/\*\*/g, "___DOUBLE_STAR___") // 临时标记
        .replace(/\*/g, "[^/]*") // * 匹配除/外的任意字符
        .replace(/___DOUBLE_STAR___/g, ".*"); // ** 匹配任意字符

      regexPattern = "^" + regexPattern + "$";
    }

    const regex = new RegExp(regexPattern);
    const matched = regex.test(urlPath);

    if (matched) {
      if (isMockDebugEnabled()) {
        console.log("[Mock拦截器] URL匹配成功:", {
          url: urlPath,
          pattern: normalizedPattern,
          regex: regexPattern,
        });
      }
    }

    return matched;
  } catch (error) {
    console.error("[Mock拦截器] URL匹配错误:", {
      url: urlPath,
      pattern,
      error,
    });
    return false;
  }
}

/**
 * 查找匹配的Mock规则
 */
function findMatchingRule(method, url) {
  if (!mockEnabled) {
    return null;
  }

  if (mockRules && mockRules.length > 0) {
    const sortedRules = [...mockRules].sort(
      (a, b) => (b.priority || 0) - (a.priority || 0)
    );
    for (const rule of sortedRules) {
      if (
        (rule.method || "").toUpperCase() === method &&
        matchUrlPattern(url, rule.url_pattern)
      ) {
        return rule;
      }
    }
  }

  return (
    createBuiltinDashboardRule(method, url) ||
    createBuiltinDeviceManagementRule(method, url)
  );
}

/**
 * 记录Mock命中 - 优化：异步延迟记录，不阻塞响应
 */
function recordMockHit(mockId) {
  // 使用setTimeout延迟记录，不阻塞Mock响应
  setTimeout(async () => {
    try {
      await fetch(`/api/v2/mock-data/${mockId}/hit`, {
        method: "POST",
      });
    } catch (error) {
      // 静默失败，不影响Mock功能
    }
  }, 0);
}

/**
 * 创建Mock响应
 */
function createMockResponse(rule, config) {
  return new Promise((resolve) => {
    const delay = rule.delay || 0;

    setTimeout(() => {
      // 记录命中（异步，不阻塞）
      if (rule.id) {
        recordMockHit(rule.id);
      }

      if (isMockDebugEnabled()) {
        console.log("[Mock拦截器] 命中规则:", {
          id: rule.id,
          method: rule.method,
          url_pattern: rule.url_pattern,
          response_code: rule.response_code,
        });
      }

      // 解析response_data（如果是字符串则解析为对象）
      let responseData =
        typeof rule.response_data === "function"
          ? rule.response_data(config)
          : rule.response_data;
      if (typeof responseData === "string") {
        try {
          responseData = JSON.parse(responseData);
        } catch (e) {
          console.error("[Mock拦截器] 解析response_data失败:", e);
        }
      }

      resolve({
        status: rule.response_code || rule.response_status || 200,
        data: responseData,
        headers: {
          "content-type": "application/json",
          "x-mock-match": "true",
        },
      });
    }, delay);
  });
}

/**
 * Axios请求拦截器
 * 在发送请求前拦截并返回Mock数据
 */
export function mockRequestInterceptor(config) {
  if (!isMockEnabled()) {
    return config;
  }

  const method = (config.method || "GET").toUpperCase();
  const url = config.url || "";

  const matchedRule = findMatchingRule(method, url);

  if (matchedRule) {
    if (isMockDebugEnabled()) {
      console.log("[Mock拦截器] 拦截请求:", {
        method,
        url,
        ruleName: matchedRule.name,
        ruleId: matchedRule.id,
      });
    }

    // 标记为Mock请求
    config._isMockRequest = true;
    config._mockRule = matchedRule;
  } else {
    // 未匹配到规则，正常请求
    // console.log('[Mock拦截器] 未匹配规则，正常请求:', { method, url })
  }

  return config;
}

/**
 * Axios响应拦截器（适配器）
 * 如果是Mock请求，返回Mock响应
 */
export function mockResponseAdapter(config) {
  if (config._isMockRequest && config._mockRule) {
    return createMockResponse(config._mockRule, config);
  }

  // 不是Mock请求，返回null让axios继续正常请求
  return null;
}

/**
 * 获取当前Mock规则
 */
export function getMockRules() {
  return mockRules;
}

/**
 * 获取Mock统计信息
 */
export function getMockStats() {
  return {
    enabled: mockEnabled,
    rulesCount: mockRules.length,
    rules: mockRules.map((r) => ({
      id: r.id,
      name: r.name,
      method: r.method,
      url_pattern: r.url_pattern,
      priority: r.priority,
    })),
  };
}

/**
 * 初始化Mock拦截器
 */
export async function initMockInterceptor() {
  // 检查localStorage中的状态
  const saved = localStorage.getItem("mock_enabled");
  if (saved === "true") {
    mockEnabled = true;
  }

  if (mockEnabled) {
    await loadMockRules();
  }

  if (isMockDebugEnabled()) {
    console.log("[Mock拦截器] 初始化完成", {
      enabled: mockEnabled,
      rulesCount: mockRules.length,
    });
  }
}

// 提供全局访问（用于调试）
if (typeof window !== "undefined") {
  window.__mockInterceptor = {
    enable: enableMock,
    disable: disableMock,
    toggle: toggleMock,
    isEnabled: isMockEnabled,
    getRules: getMockRules,
    getStats: getMockStats,
    reload: () => loadMockRules(true), // 强制重新加载
  };

  if (isMockDebugEnabled()) {
    console.log("[Mock拦截器] 已挂载到 window.__mockInterceptor");
    console.log("使用方法:");
    console.log("  window.__mockInterceptor.enable()  - 启用Mock");
    console.log("  window.__mockInterceptor.disable() - 禁用Mock");
    console.log("  window.__mockInterceptor.toggle()  - 切换Mock状态");
    console.log("  window.__mockInterceptor.getStats() - 查看Mock统计");
    console.log("  window.__mockInterceptor.reload()  - 重新加载规则");
  }
}

export default {
  loadMockRules,
  enableMock,
  disableMock,
  isMockEnabled,
  toggleMock,
  getMockRules,
  getMockStats,
  mockRequestInterceptor,
  mockResponseAdapter,
  initMockInterceptor,
};
