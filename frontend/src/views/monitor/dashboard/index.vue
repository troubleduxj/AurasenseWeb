<template>
  <section class="page-container page-stack dashboard-shell">
    <MonitorPageHeader
      title="监测看板"
      description="面向设备监测重构版的运行总览首页，用于快速判断设备在线状态、采集链路可用性与当前告警压力。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadDashboard" :disabled="loading">
            刷新
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="dashboard-hero page-card">
      <div class="dashboard-hero-copy">
        <p class="page-description">
          重点展示运行概览、最新事件、链路准备度和快捷入口，帮助值班人员快速进入监测与处置流程。
        </p>
      </div>
    </div>

    <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
    <div v-else-if="loading" class="state-banner">正在加载监测看板数据...</div>

    <div class="page-metrics">
      <article class="metric-card summary-card-accent">
        <span class="metric-label">在线设备</span>
        <strong class="metric-value">{{ onlineCount }}</strong>
        <p class="metric-note">当前状态为在线的设备数量</p>
      </article>
      <article class="metric-card">
        <span class="metric-label">启用数据源</span>
        <strong class="metric-value">{{ enabledDatasourceCount }}</strong>
        <p class="metric-note">当前可参与采集的连接数量</p>
      </article>
      <article class="metric-card">
        <span class="metric-label">监测字段</span>
        <strong class="metric-value">{{ deviceFields.length }}</strong>
        <p class="metric-note">已进入模型管理的监测字段总数</p>
      </article>
      <article class="metric-card metric-card-alert">
        <span class="metric-label">待处理告警</span>
        <strong class="metric-value">{{ openAlarmCount }}</strong>
        <p class="metric-note">当前尚未恢复的事件数量</p>
      </article>
    </div>

    <div class="page-grid">
      <section class="page-card">
        <div class="page-section-header">
          <div>
            <h2>运行概览</h2>
            <p>按设备维度汇总当前运行态、关联数据源与未解决告警数量。</p>
          </div>
          <span>{{ deviceRuntimeRows.length }} 台设备</span>
        </div>

        <div class="status-list">
          <div v-for="row in deviceRuntimeRows" :key="row.id" class="status-row">
            <div>
              <strong>{{ row.name }}</strong>
              <p>{{ row.typeName }} · {{ row.datasourceName }} · {{ row.location }}</p>
            </div>
            <div class="inline-status">
              <span class="status-pill" :data-status="row.status">{{ deviceStatusLabelMap[row.status] ?? row.status }}</span>
              <span class="inline-status-note">{{ row.openAlarmCount }} 条未恢复告警</span>
            </div>
          </div>
          <div v-if="!loading && deviceRuntimeRows.length === 0" class="state-banner">
            当前没有可展示的设备运行数据。
          </div>
        </div>
      </section>

      <section class="page-card">
        <div class="page-section-header">
          <div>
            <h2>最新事件</h2>
            <p>聚合最近告警记录，帮助值班人员快速进入处置路径。</p>
          </div>
          <span>{{ recentAlarms.length }} 条记录</span>
        </div>

        <div class="alarm-list">
          <article v-for="alarm in recentAlarms" :key="alarm.id" class="alarm-item">
            <div class="alarm-topline">
              <strong>{{ alarm.message }}</strong>
              <span class="alarm-level" :data-level="alarm.level">{{ alarmLevelLabelMap[alarm.level] ?? alarm.level }}</span>
            </div>
            <p>{{ deviceNameMap[alarm.device_id] || alarm.device_id }} · {{ alarm.status }}</p>
            <p>当前值 {{ alarm.current_value || "-" }} · 触发于 {{ formatDateTime(alarm.first_triggered_at) }}</p>
          </article>
          <div v-if="!loading && recentAlarms.length === 0" class="state-banner state-banner-success">
            当前没有事件记录。
          </div>
        </div>
      </section>
    </div>

    <div class="page-grid">
      <section class="page-card">
        <div class="page-section-header">
          <div>
            <h2>链路准备度</h2>
            <p>从数据源与模型结构判断当前平台基础配置是否完整。</p>
          </div>
          <span>4 项指标</span>
        </div>

        <div class="catalog-grid">
          <article class="catalog-card">
            <div class="catalog-topline">
              <strong>设备类型</strong>
              <span class="catalog-tag">{{ deviceTypes.length }}</span>
            </div>
            <p>当前已经建立的设备类型模板数量。</p>
          </article>
          <article class="catalog-card">
            <div class="catalog-topline">
              <strong>数据源</strong>
              <span class="catalog-tag">{{ datasources.length }}</span>
            </div>
            <p>当前监测平台中已经登记的数据源数量。</p>
          </article>
          <article class="catalog-card">
            <div class="catalog-topline">
              <strong>严重告警</strong>
              <span class="catalog-tag">{{ criticalAlarmCount }}</span>
            </div>
            <p>当前事件台账中严重级别记录数量，可反映高优先级风险。</p>
          </article>
          <article class="catalog-card">
            <div class="catalog-topline">
              <strong>覆盖度</strong>
              <span class="catalog-tag">{{ coverageLabel }}</span>
            </div>
            <p>用设备、字段和数据源三类主数据衡量当前重构覆盖度。</p>
          </article>
        </div>
      </section>

      <section class="page-card">
        <div class="page-section-header">
          <div>
            <h2>快速入口</h2>
            <p>围绕值班巡检、告警处置和主数据维护设计的常用跳转。</p>
          </div>
          <span>4 个入口</span>
        </div>

        <div class="catalog-grid">
          <RouterLink class="catalog-card" to="/monitor/realtime">
            <div class="catalog-topline">
              <strong>实时监测</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>查看设备实时运行态和单设备详情。</p>
          </RouterLink>
          <RouterLink class="catalog-card" to="/monitor/alarm/monitoring">
            <div class="catalog-topline">
              <strong>告警中心</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>查看未解决事件并直接确认或处理。</p>
          </RouterLink>
          <RouterLink class="catalog-card" to="/monitor/device/list">
            <div class="catalog-topline">
              <strong>设备台账</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>维护设备台账、位置和运行状态。</p>
          </RouterLink>
          <RouterLink class="catalog-card" to="/monitor/datasource">
            <div class="catalog-topline">
              <strong>数据源管理</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>维护采集连接、轮询周期和接入说明。</p>
          </RouterLink>
        </div>
      </section>
    </div>

    <div v-if="showGovernancePanel" class="page-grid">
      <section class="page-card">
        <div class="page-section-header">
          <div>
            <h2>系统治理</h2>
            <p>在同一张看板内同步查看会话健康度与近期认证风险。</p>
          </div>
          <span>{{ governanceSummaryLabel }}</span>
        </div>

        <div class="catalog-grid">
          <article v-if="canViewSessions" class="catalog-card">
            <div class="catalog-topline">
              <strong>活动会话</strong>
              <span class="catalog-tag">{{ activeSessionCount }}</span>
            </div>
            <p>当前治理体系中记录的有效登录会话数量。</p>
          </article>
          <article v-if="canViewAuditLog" class="catalog-card">
            <div class="catalog-topline">
              <strong>登录失败</strong>
              <span class="catalog-tag">{{ loginFailedCount }}</span>
            </div>
            <p>审计台账样本中近期失败认证事件的数量。</p>
          </article>
          <article v-if="canViewAuditLog" class="catalog-card">
            <div class="catalog-topline">
              <strong>强制下线</strong>
              <span class="catalog-tag">{{ revokedAuditCount }}</span>
            </div>
            <p>会话治理审计中记录的管理员强制下线次数。</p>
          </article>
          <button
            v-if="canViewSessions"
            class="catalog-card catalog-card-button"
            type="button"
            @click="goToSessions"
          >
            <div class="catalog-topline">
              <strong>打开会话管理</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>跳转到会话管理页，继续追踪活跃或存在风险的会话。</p>
          </button>
          <button
            v-if="canViewAuditLog"
            class="catalog-card catalog-card-button"
            type="button"
            @click="goToAuditLog"
          >
            <div class="catalog-topline">
              <strong>打开审计日志</strong>
              <span class="catalog-tag">前往</span>
            </div>
            <p>直接带筛选条件跳转到会话相关审计事件。</p>
          </button>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";

import { fetchSystemAuditLogs } from "@/api/system/operations";
import { fetchSystemSessions } from "@/api/system/sessions";
import { formatDateTime } from "@/features/monitor/formatters";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import { fetchMonitorCatalogWorkspace } from "@/features/monitor/workspace";
import { hasPermission } from "@/features/system/access";
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type {
  AlarmLevel,
  AlarmRecord,
  AlarmStatus,
  Datasource,
  Device,
  DeviceField,
  DeviceStatus,
  DeviceType,
} from "@/types/monitor";

type DeviceRuntimeRow = {
  id: string;
  name: string;
  typeName: string;
  datasourceName: string;
  location: string;
  status: Device["status"];
  openAlarmCount: number;
};

const fallbackDeviceStatusOptions: Array<DictionaryOption<DeviceStatus>> = [
  { label: "离线", value: "offline" },
  { label: "在线", value: "online" },
  { label: "预警", value: "warning" },
  { label: "告警", value: "alarm" },
  { label: "维护", value: "maintenance" },
];

const fallbackAlarmLevelOptions: Array<DictionaryOption<AlarmLevel>> = [
  { label: "提示", value: "info" },
  { label: "预警", value: "warning" },
  { label: "严重", value: "critical" },
];

const fallbackAlarmStatusOptions: Array<DictionaryOption<AlarmStatus>> = [
  { label: "活动中", value: "active" },
  { label: "已确认", value: "acknowledged" },
  { label: "已恢复", value: "resolved" },
  { label: "已抑制", value: "suppressed" },
];

const router = useRouter();
const loading = ref(true);
const errorMessage = ref("");
const devices = ref<Device[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const deviceFields = ref<DeviceField[]>([]);
const datasources = ref<Datasource[]>([]);
const alarmRecords = ref<AlarmRecord[]>([]);
const activeSessionCount = ref(0);
const loginFailedCount = ref(0);
const revokedAuditCount = ref(0);
const deviceStatusOptions = ref<Array<DictionaryOption<DeviceStatus>>>(fallbackDeviceStatusOptions);
const alarmLevelOptions = ref<Array<DictionaryOption<AlarmLevel>>>(fallbackAlarmLevelOptions);
const alarmStatusOptions = ref<Array<DictionaryOption<AlarmStatus>>>(fallbackAlarmStatusOptions);
const canViewSessions = hasPermission("system:session:view");
const canViewAuditLog = hasPermission("system:audit-log:view");

const onlineCount = computed(() => devices.value.filter((item) => item.status === "online").length);
const enabledDatasourceCount = computed(() => datasources.value.filter((item) => item.enabled).length);
const openAlarmCount = computed(() => alarmRecords.value.filter((item) => item.status !== "resolved").length);
const criticalAlarmCount = computed(
  () => alarmRecords.value.filter((item) => item.level === "critical").length,
);
const typeNameMap = computed(() => Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])));
const datasourceNameMap = computed(() =>
  Object.fromEntries(datasources.value.map((item) => [item.id, item.name])),
);
const deviceNameMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item.name])));
const deviceStatusLabelMap = computed(() => createDictionaryLabelMap(deviceStatusOptions.value));
const alarmLevelLabelMap = computed(() => createDictionaryLabelMap(alarmLevelOptions.value));
const alarmStatusLabelMap = computed(() => createDictionaryLabelMap(alarmStatusOptions.value));
const openAlarmCountByDeviceId = computed<Record<string, number>>(() => {
  return alarmRecords.value.reduce<Record<string, number>>((result, item) => {
    if (item.status !== "resolved") {
      result[item.device_id] = (result[item.device_id] || 0) + 1;
    }

    return result;
  }, {});
});
const recentAlarms = computed(() =>
  [...alarmRecords.value]
    .sort((left, right) => Date.parse(right.first_triggered_at) - Date.parse(left.first_triggered_at))
    .slice(0, 4),
);
const deviceRuntimeRows = computed<DeviceRuntimeRow[]>(() => {
  return devices.value
    .map((device) => ({
      id: device.id,
      name: device.name,
      typeName: typeNameMap.value[device.device_type_id] || device.device_type_id,
      datasourceName: datasourceNameMap.value[device.datasource_id ?? ""] || "未绑定数据源",
      location: device.location || "暂无位置",
      status: device.status,
      openAlarmCount: openAlarmCountByDeviceId.value[device.id] || 0,
    }))
    .sort((left, right) => right.openAlarmCount - left.openAlarmCount);
});
const coverageLabel = computed(() => {
  if (devices.value.length === 0 || deviceFields.value.length === 0 || datasources.value.length === 0) {
    return "建设中";
  }

  return "已覆盖";
});
const showGovernancePanel = computed(() => canViewSessions || canViewAuditLog);
const governanceSummaryLabel = computed(() => {
  if (canViewSessions && canViewAuditLog) {
    return "会话 + 审计";
  }
  if (canViewSessions) {
    return "会话";
  }
  if (canViewAuditLog) {
    return "审计";
  }
  return "-";
});

function goToSessions() {
  void router.push({
    path: "/system/session",
    query: {
      status: "active",
    },
  });
}

function goToAuditLog() {
  void router.push({
    path: "/system/audit-log",
    query: {
      target_type: "session",
    },
  });
}

async function loadDashboard() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const tasks: Array<Promise<unknown>> = [
      fetchMonitorCatalogWorkspace(),
      loadDictionaryOptions<DeviceStatus>("device_status", fallbackDeviceStatusOptions),
      loadDictionaryOptions<AlarmLevel>("alarm_level", fallbackAlarmLevelOptions),
      loadDictionaryOptions<AlarmStatus>("alarm_status", fallbackAlarmStatusOptions),
      canViewSessions ? fetchSystemSessions({ status: "active", limit: 50 }) : Promise.resolve(null),
      canViewAuditLog
        ? fetchSystemAuditLogs({ target_type: "session", limit: 200 })
        : Promise.resolve(null),
    ];

    const [
      workspace,
      dictionaryDeviceStatusOptions,
      dictionaryAlarmLevelOptions,
      dictionaryAlarmStatusOptions,
      sessionResponse,
      auditLogs,
    ] = await Promise.all(tasks);

    devices.value = workspace.devices;
    deviceTypes.value = workspace.deviceTypes;
    deviceFields.value = workspace.deviceFields;
    datasources.value = workspace.datasources;
    alarmRecords.value = workspace.alarmRecords;
    deviceStatusOptions.value = dictionaryDeviceStatusOptions;
    alarmLevelOptions.value = dictionaryAlarmLevelOptions;
    alarmStatusOptions.value = dictionaryAlarmStatusOptions;
    activeSessionCount.value = sessionResponse && typeof sessionResponse === "object" && "summary" in sessionResponse
      ? Number((sessionResponse as { summary: { active: number } }).summary.active ?? 0)
      : 0;
    loginFailedCount.value = Array.isArray(auditLogs)
      ? auditLogs.filter((item) => item.module === "auth" && item.action === "login" && item.status === "failed").length
      : 0;
    revokedAuditCount.value = Array.isArray(auditLogs)
      ? auditLogs.filter((item) => item.module === "system.session" && item.action === "revoke").length
      : 0;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载监测看板数据失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadDashboard();
});
</script>

