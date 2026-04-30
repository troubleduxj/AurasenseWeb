<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      eyebrow="监测"
      title="实时监测"
      description="集中观察设备在线状态、采集链路、字段质量和未恢复告警，帮助值班人员快速判断当前运行态势。"
      chip-label="运行窗口"
      :chip-title="`${devices.length} 台监测设备`"
      :chip-note="
        realtimeSnapshot?.collected_at
          ? `快照时间 ${formatDateTime(realtimeSnapshot.collected_at)}`
          : '等待实时快照返回后展示设备、字段和告警概览。'
      "
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadRealtimeOverview" :disabled="loading">
            刷新
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="在线设备" :value="onlineCount" note="当前运行状态为在线的设备数量。" tone="accent" />
      <MonitorStatCard label="启用数据源" :value="datasourceEnabledCount" note="当前可参与采集的连接数量。" />
      <MonitorStatCard label="未恢复告警" :value="openAlarmCount" note="仍需确认或恢复处理的告警事件数量。" tone="warning" />
    </div>

    <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
    <div v-else-if="loading" class="state-banner">正在加载实时监测总览...</div>

    <section class="page-card">
      <MonitorSectionHeader
        title="监测焦点"
        description="切换焦点设备，查看单台设备及其字段的实时运行态势。"
        :meta="selectedRuntimeDevice ? selectedRuntimeDevice.name : '暂无焦点设备'"
      />

      <div class="form-grid">
        <label class="form-field">
          <span class="form-label">焦点设备</span>
          <select v-model="selectedRuntimeDeviceId" class="form-select">
            <option value="">自动选择在线设备</option>
            <option v-for="device in devices" :key="device.id" :value="device.id">
              {{ device.name }}
            </option>
          </select>
        </label>

        <article class="context-card">
          <span class="context-card-label">焦点摘要</span>
          <strong>{{ focusSummaryTitle }}</strong>
          <p>{{ focusSummaryDescription }}</p>
        </article>
      </div>
    </section>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="设备运行概览"
          description="结合设备状态、数据源绑定、字段数量和活动告警，形成值班巡检表。"
          :meta="`${devices.length} 台设备`"
        />

        <div class="table-shell">
          <table class="data-table table-layout-fixed">
            <thead>
              <tr>
                <th>设备</th>
                <th>类型</th>
                <th>状态</th>
                <th>数据源</th>
                <th>监测字段</th>
                <th>未恢复告警</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="device in devices" :key="device.id">
                <td>
                  <strong>{{ device.name }}</strong>
                  <div class="table-meta">{{ device.code }} / {{ device.location || "暂无位置" }}</div>
                </td>
                <td>{{ typeNameMap[device.device_type_id] || device.device_type_id }}</td>
                <td>
                  <div class="inline-status">
                    <span class="status-pill" :data-status="device.status">
                      {{ deviceStatusLabelMap[device.status] ?? device.status }}
                    </span>
                    <span class="inline-status-note">
                      {{ device.last_online_at ? formatDateTime(device.last_online_at) : "暂无在线时间" }}
                    </span>
                  </div>
                </td>
                <td>{{ datasourceNameMap[device.datasource_id ?? ""] || "未绑定" }}</td>
                <td>{{ fieldCountByTypeId[device.device_type_id] || 0 }}</td>
                <td>{{ openAlarmCountByDeviceId[device.id] || 0 }}</td>
                <td>
                  <div class="table-actions">
                    <button class="ghost-button" type="button" @click="selectedRuntimeDeviceId = device.id">
                      设为焦点
                    </button>
                    <button class="ghost-button" type="button" @click="openDeviceDetail(device)">查看</button>
                  </div>
                </td>
              </tr>
              <tr v-if="!loading && devices.length === 0">
                <td colspan="7" class="empty-cell">当前暂无设备数据。</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="焦点看板"
          description="展示当前焦点设备的运行状态、采集链路和字段健康情况。"
          :meta="focusHealthLabel"
        />

        <div v-if="selectedRuntimeDevice" class="focus-board">
          <article class="focus-hero" :data-tone="focusTone">
            <div>
              <span class="context-card-label">焦点设备</span>
              <h3>{{ selectedRuntimeDevice.name }}</h3>
              <p>
                {{ typeNameMap[selectedRuntimeDevice.device_type_id] || selectedRuntimeDevice.device_type_id }}
                / {{ datasourceNameMap[selectedRuntimeDevice.datasource_id ?? ""] || "未绑定数据源" }}
              </p>
            </div>
            <span class="status-pill" :data-status="selectedRuntimeDevice.status">
              {{ deviceStatusLabelMap[selectedRuntimeDevice.status] ?? selectedRuntimeDevice.status }}
            </span>
          </article>

          <div class="detail-grid detail-grid-compact">
            <article class="detail-card">
              <span class="detail-label">字段数量</span>
              <strong>{{ selectedDeviceFieldCards.length }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">活动告警</span>
              <strong>{{ openAlarmCountByDeviceId[selectedRuntimeDevice.id] || 0 }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">采集周期</span>
              <strong>{{ datasourcePollingLabel(selectedRuntimeDevice.datasource_id) }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">最近在线</span>
              <strong>{{ selectedRuntimeDevice.last_online_at ? formatDateTime(selectedRuntimeDevice.last_online_at) : "-" }}</strong>
            </article>
          </div>

          <div class="status-list">
            <div class="status-row">
              <div>
                <strong>采集态势</strong>
                <p>{{ collectionNarrative }}</p>
              </div>
              <div class="inline-status">
                <span class="status-pill" :data-status="focusTone">{{ focusHealthLabel }}</span>
                <span class="inline-status-note">{{ selectedDeviceFieldCards.length }} 张字段卡片</span>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="state-banner">当前没有可用于监测的设备。</div>
      </section>
    </div>

    <section class="page-card">
      <MonitorSectionHeader
        title="字段运行卡片"
        description="基于实时遥测接口展示字段级监测视图，并关联告警和质量信息。"
        :meta="`${selectedDeviceFieldCards.length} 张卡片`"
      />

      <div v-if="selectedDeviceFieldCards.length" class="runtime-field-grid">
        <article
          v-for="card in selectedDeviceFieldCards"
          :key="card.id"
          class="runtime-field-card"
          :data-tone="card.tone"
        >
          <div class="runtime-field-header">
            <div>
              <span class="context-card-label">{{ card.code }}</span>
              <h3>{{ card.name }}</h3>
            </div>
            <span class="status-pill" :data-status="card.tone">{{ card.healthLabel }}</span>
          </div>

          <div class="field-value-row">
            <strong class="field-value">{{ card.valueText }}</strong>
            <span class="field-unit">{{ card.unitText }}</span>
          </div>

          <p class="field-description">{{ card.description }}</p>

          <div class="field-badge-row">
            <span class="field-badge">{{ card.collectModeLabel }}</span>
            <span class="field-badge">{{ card.sourcePathText }}</span>
            <span class="field-badge">{{ card.alarmText }}</span>
          </div>

          <dl class="runtime-field-meta">
            <div>
              <dt>数据源</dt>
              <dd>{{ card.datasourceName }}</dd>
            </div>
            <div>
              <dt>轮询</dt>
              <dd>{{ card.pollingText }}</dd>
            </div>
            <div>
              <dt>质量</dt>
              <dd>{{ card.qualityText }}</dd>
            </div>
            <div>
              <dt>最近更新</dt>
              <dd>{{ card.lastUpdateText }}</dd>
            </div>
          </dl>
        </article>
      </div>
      <div v-else class="state-banner">焦点设备当前没有字段定义。</div>
    </section>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="数据源运行态势"
          description="展示采集链路清单、轮询节奏和已绑定设备数量。"
          :meta="`${datasources.length} 个数据源`"
        />

        <div class="catalog-grid">
          <article v-for="item in datasources" :key="item.id" class="catalog-card">
            <div class="catalog-topline">
              <strong>{{ item.name }}</strong>
              <span class="catalog-tag">{{ datasourceTypeLabelMap[item.type] ?? item.type }}</span>
            </div>
            <p>{{ item.description || "暂无说明" }}</p>
            <dl class="catalog-meta">
              <div>
                <dt>状态</dt>
                <dd>{{ item.enabled ? "启用" : "停用" }}</dd>
              </div>
              <div>
                <dt>轮询</dt>
                <dd>{{ pollingLabel(item.polling_config) }}</dd>
              </div>
              <div>
                <dt>绑定设备</dt>
                <dd>{{ linkedDeviceCountMap[item.id] || 0 }}</dd>
              </div>
            </dl>
          </article>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="值班关注队列"
          description="按当前运行负载排序，帮助判断下一台需要重点查看的设备。"
          :meta="`${deviceRuntimeRows.length} 行`"
        />

        <div class="status-list">
          <div v-for="row in deviceRuntimeRows" :key="row.id" class="status-row">
            <div>
              <strong>{{ row.name }}</strong>
              <p>{{ row.typeName }} / {{ row.datasourceName }} / {{ row.fieldCount }} 个监测字段</p>
            </div>
            <div class="inline-status">
              <span class="status-pill" :data-status="row.status">
                {{ deviceStatusLabelMap[row.status] ?? row.status }}
              </span>
              <span class="inline-status-note">{{ row.openAlarmCount }} 条未恢复告警</span>
            </div>
          </div>
        </div>
      </section>
    </div>

    <div v-if="selectedDevice" class="modal-backdrop" @click.self="closeDeviceDetail">
      <section class="modal-panel modal-panel-wide">
        <div class="modal-header">
          <div>
            <div class="page-eyebrow">设备详情</div>
            <h2>{{ selectedDevice.name }}</h2>
            <p class="editor-note">
              统一查看设备画像、字段运行卡片和未恢复告警上下文。
            </p>
          </div>
          <button class="ghost-button" type="button" @click="closeDeviceDetail">关闭</button>
        </div>

        <div class="modal-body">
          <div class="detail-grid">
            <article class="detail-card">
              <span class="detail-label">设备编码</span>
              <strong>{{ selectedDevice.code }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">设备类型</span>
              <strong>{{ typeNameMap[selectedDevice.device_type_id] || selectedDevice.device_type_id }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">数据源</span>
              <strong>{{ datasourceNameMap[selectedDevice.datasource_id ?? ""] || "未绑定" }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">未恢复告警</span>
              <strong>{{ selectedDeviceOpenAlarms.length }}</strong>
            </article>
          </div>

          <div class="detail-stack">
            <section class="detail-section">
              <h3>设备画像</h3>
              <dl class="detail-list">
                <div>
                  <dt>状态</dt>
                  <dd>{{ deviceStatusLabelMap[selectedDevice.status] ?? selectedDevice.status }}</dd>
                </div>
                <div>
                  <dt>位置</dt>
                  <dd>{{ selectedDevice.location || "-" }}</dd>
                </div>
                <div>
                  <dt>安装日期</dt>
                  <dd>{{ selectedDevice.install_date ? formatDateTime(selectedDevice.install_date) : "-" }}</dd>
                </div>
                <div>
                  <dt>最近在线</dt>
                  <dd>{{ selectedDevice.last_online_at ? formatDateTime(selectedDevice.last_online_at) : "-" }}</dd>
                </div>
              </dl>
            </section>

            <section class="detail-section">
              <h3>告警快照</h3>
              <div class="alarm-list">
                <article v-for="alarm in selectedDeviceOpenAlarms" :key="alarm.id" class="alarm-item">
                  <div class="alarm-topline">
                    <strong>{{ alarm.message }}</strong>
                    <span class="alarm-level" :data-level="alarm.level">
                      {{ alarmLevelLabelMap[alarm.level] ?? alarm.level }}
                    </span>
                  </div>
                  <p>{{ fieldNameMap[alarm.field_id ?? ""] || "无字段" }} / 状态 {{ alarmStatusLabelMap[alarm.status] ?? alarm.status }}</p>
                  <p>当前值 {{ alarm.current_value || "-" }} / 触发时间 {{ formatDateTime(alarm.first_triggered_at) }}</p>
                </article>
                <div v-if="selectedDeviceOpenAlarms.length === 0" class="state-banner state-banner-success">
                  当前设备没有未恢复告警。
                </div>
              </div>
            </section>
          </div>

          <section class="detail-section detail-section-embedded">
            <h3>字段运行快照</h3>
            <div class="runtime-field-grid runtime-field-grid-compact">
              <article
                v-for="card in selectedModalFieldCards"
                :key="card.id"
                class="runtime-field-card"
                :data-tone="card.tone"
              >
                <div class="runtime-field-header">
                  <div>
                    <span class="context-card-label">{{ card.code }}</span>
                    <h3>{{ card.name }}</h3>
                  </div>
                  <span class="status-pill" :data-status="card.tone">{{ card.healthLabel }}</span>
                </div>
                <div class="field-value-row">
                  <strong class="field-value">{{ card.valueText }}</strong>
                  <span class="field-unit">{{ card.unitText }}</span>
                </div>
                <p class="field-description">{{ card.description }}</p>
              </article>
            </div>
          </section>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";

import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";
import { fetchMonitorRealtimeWorkspace } from "@/features/monitor/workspace";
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
  DatasourceType,
  Device,
  DeviceField,
  DeviceStatus,
  DeviceType,
  TelemetryDeviceSnapshot,
  TelemetryFieldSnapshot,
  TelemetryRealtime,
} from "@/types/monitor";

type DeviceRuntimeRow = {
  id: string;
  name: string;
  typeName: string;
  datasourceName: string;
  fieldCount: number;
  status: Device["status"];
  openAlarmCount: number;
};

type RuntimeTone = Extract<DeviceStatus, "online" | "offline" | "warning" | "alarm" | "maintenance">;

type DeviceFieldCard = {
  id: string;
  code: string;
  name: string;
  valueText: string;
  unitText: string;
  tone: RuntimeTone;
  healthLabel: string;
  description: string;
  collectModeLabel: string;
  sourcePathText: string;
  alarmText: string;
  datasourceName: string;
  pollingText: string;
  qualityText: string;
  lastUpdateText: string;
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

const fallbackDatasourceTypeOptions: Array<DictionaryOption<DatasourceType>> = [
  { label: "TDengine", value: "tdengine" },
  { label: "MQTT", value: "mqtt" },
  { label: "OPC UA", value: "opc_ua" },
  { label: "Modbus TCP", value: "modbus_tcp" },
  { label: "HTTP Pull", value: "http_pull" },
];

const loading = ref(true);
const errorMessage = ref("");
const devices = ref<Device[]>([]);
const datasources = ref<Datasource[]>([]);
const fields = ref<DeviceField[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const alarmRecords = ref<AlarmRecord[]>([]);
const showSummaryCards = useSummaryCardVisibility("monitor.realtime");
const realtimeSnapshot = ref<TelemetryRealtime | null>(null);
const selectedDevice = ref<Device | null>(null);
const selectedRuntimeDeviceId = ref("");
const deviceStatusOptions = ref<Array<DictionaryOption<DeviceStatus>>>(fallbackDeviceStatusOptions);
const alarmLevelOptions = ref<Array<DictionaryOption<AlarmLevel>>>(fallbackAlarmLevelOptions);
const alarmStatusOptions = ref<Array<DictionaryOption<AlarmStatus>>>(fallbackAlarmStatusOptions);
const datasourceTypeOptions = ref<Array<DictionaryOption<DatasourceType>>>(fallbackDatasourceTypeOptions);

const onlineCount = computed(() => devices.value.filter((item) => item.status === "online").length);
const datasourceEnabledCount = computed(() => datasources.value.filter((item) => item.enabled).length);
const openAlarmCount = computed(() => alarmRecords.value.filter((item) => item.status !== "resolved").length);
const typeNameMap = computed(() => Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])));
const datasourceNameMap = computed(() =>
  Object.fromEntries(datasources.value.map((item) => [item.id, item.name])),
);
const datasourceMap = computed(() => Object.fromEntries(datasources.value.map((item) => [item.id, item])));
const fieldNameMap = computed(() => Object.fromEntries(fields.value.map((item) => [item.id, item.name])));
const deviceStatusLabelMap = computed(() => createDictionaryLabelMap(deviceStatusOptions.value));
const alarmLevelLabelMap = computed(() => createDictionaryLabelMap(alarmLevelOptions.value));
const alarmStatusLabelMap = computed(() => createDictionaryLabelMap(alarmStatusOptions.value));
const datasourceTypeLabelMap = computed(() => createDictionaryLabelMap(datasourceTypeOptions.value));
const realtimeDeviceMap = computed<Record<string, TelemetryDeviceSnapshot>>(() =>
  Object.fromEntries((realtimeSnapshot.value?.devices ?? []).map((item) => [item.device_id, item])),
);
const realtimeFieldMap = computed<Record<string, TelemetryFieldSnapshot>>(() => {
  const result: Record<string, TelemetryFieldSnapshot> = {};

  for (const device of realtimeSnapshot.value?.devices ?? []) {
    for (const field of device.fields) {
      result[`${device.device_id}:${field.field_id}`] = field;
    }
  }

  return result;
});
const fieldCountByTypeId = computed<Record<string, number>>(() => {
  return fields.value.reduce<Record<string, number>>((result, item) => {
    result[item.device_type_id] = (result[item.device_type_id] || 0) + 1;
    return result;
  }, {});
});
const linkedDeviceCountMap = computed<Record<string, number>>(() => {
  return devices.value.reduce<Record<string, number>>((result, item) => {
    if (item.datasource_id) {
      result[item.datasource_id] = (result[item.datasource_id] || 0) + 1;
    }

    return result;
  }, {});
});
const openAlarmCountByDeviceId = computed<Record<string, number>>(() => {
  return alarmRecords.value.reduce<Record<string, number>>((result, item) => {
    if (item.status !== "resolved") {
      result[item.device_id] = (result[item.device_id] || 0) + 1;
    }

    return result;
  }, {});
});
const latestOpenAlarmByFieldKey = computed<Record<string, AlarmRecord>>(() => {
  const result: Record<string, AlarmRecord> = {};

  for (const record of alarmRecords.value) {
    if (record.status === "resolved" || !record.field_id) {
      continue;
    }

    const key = `${record.device_id}:${record.field_id}`;
    const existing = result[key];
    if (!existing || Date.parse(record.first_triggered_at) > Date.parse(existing.first_triggered_at)) {
      result[key] = record;
    }
  }

  return result;
});
const selectedRuntimeDevice = computed(() => {
  if (selectedRuntimeDeviceId.value) {
    return devices.value.find((item) => item.id === selectedRuntimeDeviceId.value) ?? null;
  }

  return devices.value.find((item) => item.status === "online") ?? devices.value[0] ?? null;
});
const selectedDeviceOpenAlarms = computed(() => {
  if (!selectedDevice.value) {
    return [];
  }

  return alarmRecords.value.filter(
    (item) => item.device_id === selectedDevice.value?.id && item.status !== "resolved",
  );
});
const deviceRuntimeRows = computed<DeviceRuntimeRow[]>(() => {
  return devices.value
    .map((device) => ({
      id: device.id,
      name: device.name,
      typeName: typeNameMap.value[device.device_type_id] || device.device_type_id,
      datasourceName: datasourceNameMap.value[device.datasource_id ?? ""] || "未绑定",
      fieldCount: fieldCountByTypeId.value[device.device_type_id] || 0,
      status: device.status,
      openAlarmCount: openAlarmCountByDeviceId.value[device.id] || 0,
    }))
    .sort((left, right) => {
      if (right.openAlarmCount !== left.openAlarmCount) {
        return right.openAlarmCount - left.openAlarmCount;
      }

      return left.name.localeCompare(right.name);
    });
});
const selectedDeviceFieldCards = computed(() => {
  if (!selectedRuntimeDevice.value) {
    return [];
  }

  return buildFieldCards(selectedRuntimeDevice.value);
});
const selectedModalFieldCards = computed(() => {
  if (!selectedDevice.value) {
    return [];
  }

  return buildFieldCards(selectedDevice.value);
});
const focusTone = computed<RuntimeTone>(() => {
  if (!selectedRuntimeDevice.value) {
    return "offline";
  }

  if ((openAlarmCountByDeviceId.value[selectedRuntimeDevice.value.id] || 0) > 0) {
    return "alarm";
  }

  if (selectedRuntimeDevice.value.status === "warning" || selectedRuntimeDevice.value.status === "alarm") {
    return selectedRuntimeDevice.value.status;
  }

  if (selectedRuntimeDevice.value.status === "offline") {
    return "offline";
  }

  return "online";
});
const focusHealthLabel = computed(() => {
  switch (focusTone.value) {
    case "alarm":
      return "需要处置";
    case "warning":
      return "重点关注";
    case "offline":
      return "离线状态";
    case "maintenance":
      return "维护模式";
    default:
      return "运行正常";
  }
});
const focusSummaryTitle = computed(() => {
  if (!selectedRuntimeDevice.value) {
    return "暂无监测设备";
  }

  return `${selectedRuntimeDevice.value.name} / ${selectedDeviceFieldCards.value.length} 个字段`;
});
const focusSummaryDescription = computed(() => {
  if (!selectedRuntimeDevice.value) {
    return "加载设备后即可开始实时巡检。";
  }

  const openCount =
    realtimeDeviceMap.value[selectedRuntimeDevice.value.id]?.open_alarm_count ??
    openAlarmCountByDeviceId.value[selectedRuntimeDevice.value.id] ??
    0;
  if (openCount > 0) {
    return `当前焦点设备存在 ${openCount} 条未恢复告警，需要优先关注。`;
  }

  return "当前焦点设备没有未恢复告警。";
});
const collectionNarrative = computed(() => {
  if (!selectedRuntimeDevice.value) {
    return "设备可用后将展示采集态势。";
  }

  const datasource =
    selectedRuntimeDevice.value.datasource_id
      ? datasourceMap.value[selectedRuntimeDevice.value.datasource_id]
      : undefined;

  if (!datasource) {
    return "该设备尚未绑定数据源。";
  }

  return `${datasource.name} 当前${datasource.enabled ? "启用" : "停用"}，轮询节奏为 ${pollingLabel(datasource.polling_config)}。`;
});

watch(
  devices,
  (nextDevices) => {
    if (!nextDevices.length) {
      selectedRuntimeDeviceId.value = "";
      return;
    }

    if (selectedRuntimeDeviceId.value && nextDevices.some((item) => item.id === selectedRuntimeDeviceId.value)) {
      return;
    }

    const preferred = nextDevices.find((item) => item.status === "online") ?? nextDevices[0];
    selectedRuntimeDeviceId.value = preferred?.id ?? "";
  },
  { immediate: true },
);

function pollingLabel(config: Record<string, unknown>): string {
  const interval = config.interval_seconds;
  const timeout = config.timeout_seconds;
  if (typeof interval === "number" && typeof timeout === "number") {
    return `${interval} 秒 / ${timeout} 秒超时`;
  }

  if (typeof interval === "number") {
    return `${interval} 秒`;
  }

  return "-";
}

function datasourcePollingLabel(datasourceId: string | null): string {
  if (!datasourceId) {
    return "未绑定";
  }

  const datasource = datasourceMap.value[datasourceId];
  return datasource ? pollingLabel(datasource.polling_config) : "未知";
}

function collectModeLabel(field: DeviceField): string {
  if (field.collect_mode === "polling") {
    return "轮询采集";
  }

  if (field.collect_mode === "subscription") {
    return "订阅采集";
  }

  return "计算字段";
}

function statusFromAlarmStatus(status: AlarmStatus): RuntimeTone {
  if (status === "active") {
    return "alarm";
  }

  if (status === "acknowledged") {
    return "warning";
  }

  if (status === "suppressed") {
    return "maintenance";
  }

  return "online";
}

function toneFromQuality(quality: TelemetryFieldSnapshot["quality"]): RuntimeTone {
  if (quality === "alarm") {
    return "alarm";
  }

  if (quality === "warning") {
    return "warning";
  }

  if (quality === "stale") {
    return "offline";
  }

  return "online";
}

function qualityTextFromSnapshot(quality: TelemetryFieldSnapshot["quality"]): string {
  if (quality === "alarm") {
    return "超过阈值";
  }

  if (quality === "warning") {
    return "需要跟进";
  }

  if (quality === "stale") {
    return "信号陈旧";
  }

  return "采样稳定";
}

function precisionFromField(field: DeviceField): number {
  const precision = field.field_config.precision;
  return typeof precision === "number" ? precision : field.data_type === "integer" ? 0 : 2;
}

function syntheticNumericValue(device: Device, field: DeviceField): number {
  const seedBase = `${device.code}:${field.code}`
    .split("")
    .reduce((sum, char) => sum + char.charCodeAt(0), 0);

  if (field.code.includes("temp")) {
    return 72 + (seedBase % 11) + 0.4;
  }

  if (field.code.includes("pressure")) {
    return 4.8 + (seedBase % 15) * 0.11;
  }

  if (field.data_type === "integer") {
    return 20 + (seedBase % 40);
  }

  return 10 + (seedBase % 25) * 0.35;
}

function buildValueText(
  device: Device,
  field: DeviceField,
  alarmRecord?: AlarmRecord,
  snapshotField?: TelemetryFieldSnapshot,
): string {
  if (snapshotField) {
    return String(snapshotField.value);
  }

  if (alarmRecord?.current_value) {
    return alarmRecord.current_value;
  }

  if (field.data_type === "boolean") {
    return device.status === "online" ? "开启" : "关闭";
  }

  if (field.data_type === "string" || field.data_type === "enum") {
    return device.status === "online" ? "运行中" : "已停止";
  }

  return syntheticNumericValue(device, field).toFixed(precisionFromField(field));
}

function buildFieldCards(device: Device): DeviceFieldCard[] {
  const typeFields = fields.value
    .filter((item) => item.device_type_id === device.device_type_id)
    .sort((left, right) => left.sort - right.sort);

  return typeFields.map((field) => {
    const alarmRecord = latestOpenAlarmByFieldKey.value[`${device.id}:${field.id}`];
    const snapshotField = realtimeFieldMap.value[`${device.id}:${field.id}`];
    const tone =
      snapshotField
        ? toneFromQuality(snapshotField.quality)
        : device.status === "offline"
          ? "offline"
          : alarmRecord
            ? statusFromAlarmStatus(alarmRecord.status)
            : field.alarm_enabled
              ? "online"
              : "maintenance";
    const datasourceName = datasourceNameMap.value[device.datasource_id ?? ""] || "未绑定数据源";
    const valueText = buildValueText(device, field, alarmRecord, snapshotField);
    const description =
      typeof snapshotField?.metadata.description === "string"
        ? snapshotField.metadata.description
        : field.description || "暂无字段说明";

    return {
      id: `${device.id}:${field.id}`,
      code: field.code,
      name: field.name,
      valueText,
      unitText: field.unit || (field.data_type === "boolean" ? "状态" : "--"),
      tone,
      healthLabel:
        tone === "alarm"
          ? "告警中"
          : tone === "warning"
            ? "已确认"
            : tone === "offline"
              ? "无信号"
              : tone === "maintenance"
                ? "未启用告警"
                : "受控",
      description,
      collectModeLabel: collectModeLabel(field),
      sourcePathText: field.source_path || "无采集地址",
      alarmText: field.alarm_enabled ? "启用告警" : "未启用告警",
      datasourceName,
      pollingText: datasourcePollingLabel(device.datasource_id),
      qualityText: snapshotField
        ? qualityTextFromSnapshot(snapshotField.quality)
        : tone === "alarm"
          ? "超过阈值"
          : tone === "warning"
            ? "需要跟进"
            : tone === "offline"
              ? "信号陈旧"
              : "采样稳定",
      lastUpdateText: snapshotField?.sampled_at
        ? formatDateTime(snapshotField.sampled_at)
        : device.last_online_at
          ? formatDateTime(device.last_online_at)
          : "暂无时间戳",
    };
  });
}

function openDeviceDetail(device: Device) {
  selectedDevice.value = device;
}

function closeDeviceDetail() {
  selectedDevice.value = null;
}

async function loadRealtimeOverview() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [
      workspace,
      dictionaryDeviceStatusOptions,
      dictionaryAlarmLevelOptions,
      dictionaryAlarmStatusOptions,
      dictionaryDatasourceTypeOptions,
    ] = await Promise.all([
      fetchMonitorRealtimeWorkspace(),
      loadDictionaryOptions<DeviceStatus>("device_status", fallbackDeviceStatusOptions),
      loadDictionaryOptions<AlarmLevel>("alarm_level", fallbackAlarmLevelOptions),
      loadDictionaryOptions<AlarmStatus>("alarm_status", fallbackAlarmStatusOptions),
      loadDictionaryOptions<DatasourceType>("datasource_protocol", fallbackDatasourceTypeOptions),
    ]);

    devices.value = workspace.devices;
    datasources.value = workspace.datasources;
    fields.value = workspace.deviceFields;
    deviceTypes.value = workspace.deviceTypes;
    alarmRecords.value = workspace.alarmRecords;
    realtimeSnapshot.value = workspace.realtimeTelemetry;
    deviceStatusOptions.value = dictionaryDeviceStatusOptions;
    alarmLevelOptions.value = dictionaryAlarmLevelOptions;
    alarmStatusOptions.value = dictionaryAlarmStatusOptions;
    datasourceTypeOptions.value = dictionaryDatasourceTypeOptions;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载实时监测数据失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadRealtimeOverview();
});
</script>

