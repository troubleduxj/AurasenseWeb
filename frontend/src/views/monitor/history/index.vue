<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      eyebrow="监测"
      title="历史查询"
      description="围绕设备、时间窗口和告警锚点展开追溯，并联动后端遥测历史查询结果。"
      chip-label="追溯工作区"
      :chip-title="`${filteredRecords.length} 个可见锚点`"
      chip-note="设备、字段、数据源与时间窗口筛选可直接用于交接和复盘。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadHistoryWorkspace" :disabled="loading">
            刷新
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="设备范围" :value="devices.length" note="可作为追溯目标的设备数量。" tone="accent" />
      <MonitorStatCard label="字段范围" :value="fields.length" note="可用于事件追溯的字段数量。" />
      <MonitorStatCard label="告警锚点" :value="records.length" note="可作为追溯起点的告警记录数量。" tone="warning" />
    </div>

    <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
    <div v-else-if="loading" class="state-banner">正在加载历史查询工作区...</div>

    <section class="page-card">
      <MonitorSectionHeader
        title="追溯查询台"
        description="先锁定目标设备、字段、状态、数据源和时间窗口，再向下钻取查看事件锚点。"
        :meta="activeWindowLabel"
      />

      <div class="form-grid">
        <label class="form-field">
          <span class="form-label">设备</span>
          <select v-model="selectedDeviceId" class="form-select">
            <option value="">全部设备</option>
            <option v-for="device in devices" :key="device.id" :value="device.id">
              {{ device.name }}
            </option>
          </select>
        </label>

        <label class="form-field">
          <span class="form-label">字段</span>
          <select v-model="selectedFieldId" class="form-select">
            <option value="">全部字段</option>
            <option v-for="field in availableFields" :key="field.id" :value="field.id">
              {{ field.name }}
            </option>
          </select>
        </label>

        <label class="form-field">
          <span class="form-label">告警状态</span>
          <select v-model="selectedStatus" class="form-select">
            <option value="">全部状态</option>
            <option v-for="option in alarmStatusOptions" :key="option.value" :value="option.value">
              {{ option.label }}
            </option>
          </select>
        </label>

        <label class="form-field">
          <span class="form-label">数据源</span>
          <select v-model="selectedDatasourceId" class="form-select">
            <option value="">全部数据源</option>
            <option v-for="item in datasources" :key="item.id" :value="item.id">
              {{ item.name }}
            </option>
          </select>
        </label>
      </div>

      <div class="window-toolbar">
        <div class="preset-row">
          <button
            v-for="preset in timePresets"
            :key="preset.key"
            class="preset-chip"
            type="button"
            :data-active="selectedPresetKey === preset.key"
            @click="applyPreset(preset.key)"
          >
            {{ preset.label }}
          </button>
        </div>

        <div class="form-grid">
          <label class="form-field">
            <span class="form-label">开始时间</span>
            <input v-model="startAt" class="form-input" type="datetime-local" />
          </label>

          <label class="form-field">
            <span class="form-label">结束时间</span>
            <input v-model="endAt" class="form-input" type="datetime-local" />
          </label>
        </div>
      </div>
    </section>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="追溯维度"
          description="将当前筛选上下文转换为可读的追溯维度摘要。"
          :meta="`${dimensions.length} 张卡片`"
        />

        <div class="catalog-grid">
          <article v-for="dimension in dimensions" :key="dimension.title" class="catalog-card">
            <div class="catalog-topline">
              <strong>{{ dimension.title }}</strong>
              <span class="catalog-tag">{{ dimension.count }}</span>
            </div>
            <p>{{ dimension.description }}</p>
          </article>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="查询上下文"
          description="适合值班交接和追溯复盘的可读摘要。"
          :meta="`${filteredRecords.length} 个锚点`"
        />

        <div class="context-grid">
          <article class="context-card">
            <span class="context-card-label">范围</span>
            <strong>{{ selectedDeviceLabel }}</strong>
            <p>{{ selectedFieldLabel }} / {{ selectedDatasourceLabel }}</p>
          </article>
          <article class="context-card">
            <span class="context-card-label">窗口</span>
            <strong>{{ activeWindowLabel }}</strong>
            <p>{{ windowNarrative }}</p>
          </article>
          <article class="context-card">
            <span class="context-card-label">锚点模式</span>
            <strong>{{ anchorStrategyTitle }}</strong>
            <p>{{ anchorStrategyDescription }}</p>
          </article>
          <article class="context-card">
            <span class="context-card-label">状态范围</span>
            <strong>{{ selectedStatus ? alarmStatusLabelMap[selectedStatus] ?? selectedStatus : "全部状态" }}</strong>
            <p>当前有 {{ filteredRecords.length }} 条记录匹配查询条件。</p>
          </article>
          <article class="context-card">
            <span class="context-card-label">遥测目标</span>
            <strong>{{ telemetryTargetLabel }}</strong>
            <p>{{ telemetryTargetDescription }}</p>
          </article>
        </div>
      </section>
    </div>

    <section class="page-card">
      <MonitorSectionHeader
        title="遥测窗口结果"
        description="展示当前追溯窗口与目标设备对应的后端历史遥测结果。"
        :meta="`${telemetryHistory?.fields.length || 0} 个字段`"
      />

      <div v-if="telemetryError" class="state-banner state-banner-error">{{ telemetryError }}</div>
      <div v-else-if="telemetryLoading" class="state-banner">正在加载遥测窗口数据...</div>
      <div v-else-if="telemetryHistory" class="runtime-field-grid">
        <article
          v-for="field in telemetryHistory.fields"
          :key="field.field_id"
          class="runtime-field-card"
          :data-tone="telemetryQualityToTone(field.latest_quality)"
        >
          <div class="runtime-field-header">
            <div>
              <span class="context-card-label">{{ field.field_code }}</span>
              <h3>{{ field.field_name }}</h3>
            </div>
            <span class="status-pill" :data-status="telemetryQualityToTone(field.latest_quality)">
              {{ telemetryQualityLabel(field.latest_quality) }}
            </span>
          </div>

          <div class="field-value-row">
            <strong class="field-value">{{ formatTelemetryValue(field.current_value) }}</strong>
            <span class="field-unit">{{ field.unit || "--" }}</span>
          </div>

          <p class="field-description">
            {{ field.sample_count }} 个采样点 / {{ telemetryCollectModeLabel(field.collect_mode) }} / {{ field.source_path || "无采集地址" }}
          </p>

          <div class="field-badge-row">
            <span class="field-badge">{{ field.alarm_enabled ? "启用告警" : "未启用告警" }}</span>
            <span class="field-badge">{{ buildTelemetryAverageLabel(field.avg_value, field.unit) }}</span>
            <span class="field-badge">{{ buildTelemetryRangeLabel(field.min_value, field.max_value, field.unit) }}</span>
          </div>

          <dl class="runtime-field-meta">
            <div>
              <dt>窗口</dt>
                  <dd>{{ formatDateTime(telemetryHistory.start_at) }} 至 {{ formatDateTime(telemetryHistory.end_at) }}</dd>
            </div>
            <div>
              <dt>采样</dt>
                  <dd>{{ telemetryHistory.sample_interval_seconds }} 秒间隔</dd>
            </div>
            <div>
              <dt>最新质量</dt>
              <dd>{{ telemetryQualityLabel(field.latest_quality) }}</dd>
            </div>
            <div>
              <dt>最近样本</dt>
              <dd>{{ latestTelemetrySamplesLabel(field) }}</dd>
            </div>
          </dl>
        </article>
      </div>
      <div v-else class="state-banner">请先选择设备上下文，再查询当前窗口内的遥测数据。</div>
    </section>

    <section class="page-card">
      <MonitorSectionHeader
        title="历史事件锚点"
        description="从事件触发时间开始，展开为可读的追溯窗口。"
        :meta="`${filteredRecords.length} 条记录`"
      />

      <div class="table-shell">
        <table class="data-table table-layout-fixed">
          <thead>
            <tr>
              <th>事件内容</th>
              <th>设备</th>
              <th>字段</th>
              <th>状态</th>
              <th>触发时间</th>
              <th>追溯窗口</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="record in filteredRecords" :key="record.id">
              <td>
                <strong>{{ record.message }}</strong>
                <div class="table-meta">当前值 {{ record.current_value || "-" }}</div>
              </td>
              <td>{{ deviceNameMap[record.device_id] || record.device_id }}</td>
              <td>{{ fieldNameMap[record.field_id ?? ""] || "无字段" }}</td>
              <td>
                <span class="status-pill" :data-status="alarmStatusToTone(record.status)">
                  {{ alarmStatusLabelMap[record.status] ?? record.status }}
                </span>
              </td>
              <td>{{ formatDateTime(record.first_triggered_at) }}</td>
              <td>{{ buildRecordWindowLabel(record) }}</td>
              <td>
                <div class="table-actions">
                  <button class="ghost-button" type="button" @click="openRecord(record)">详情</button>
                </div>
              </td>
            </tr>
            <tr v-if="!loading && filteredRecords.length === 0">
              <td colspan="7" class="empty-cell">当前筛选条件下没有匹配的事件锚点。</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="追溯窗口卡片"
          description="按事件锚点生成窗口卡片，可作为趋势分析和导出查询的输入。"
          :meta="`${traceWindowCards.length} 张卡片`"
        />

        <div class="timeline-list">
          <article v-for="card in traceWindowCards" :key="card.id" class="timeline-card">
            <div class="alarm-topline">
              <strong>{{ card.title }}</strong>
              <span class="status-pill" :data-status="card.tone">
                {{ alarmStatusLabelMap[card.status] ?? card.status }}
              </span>
            </div>
            <p>{{ card.subtitle }}</p>
            <div class="timeline-range">{{ card.rangeLabel }}</div>
            <div class="field-badge-row">
              <span class="field-badge">{{ card.windowMode }}</span>
              <span class="field-badge">{{ card.durationLabel }}</span>
            </div>
          </article>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="设备追溯入口"
          description="将历史结果回收到设备维度，方便继续深入分析。"
          :meta="`${deviceHistoryRows.length} 行`"
        />

        <div class="status-list">
          <div v-for="row in deviceHistoryRows" :key="row.id" class="status-row">
            <div>
              <strong>{{ row.name }}</strong>
              <p>{{ row.typeName }} / {{ row.datasourceName }} / {{ row.fieldCount }} 个字段</p>
            </div>
            <div class="inline-status">
              <span class="status-pill" :data-status="row.status">
                {{ deviceStatusLabelMap[row.status] ?? row.status }}
              </span>
              <span class="inline-status-note">{{ row.anchorCount }} 个事件锚点</span>
            </div>
          </div>
        </div>
      </section>
    </div>

    <div v-if="selectedRecord" class="modal-backdrop" @click.self="closeRecord">
      <section class="modal-panel modal-panel-wide">
        <div class="modal-header">
          <div>
            <div class="page-eyebrow">历史锚点</div>
            <h2>{{ selectedRecord.message }}</h2>
            <p class="editor-note">
              展示所选记录的窗口摘要、事件上下文和时间线信息。
            </p>
          </div>
          <button class="ghost-button" type="button" @click="closeRecord">关闭</button>
        </div>

        <div class="modal-body">
          <div class="detail-grid">
            <article class="detail-card">
              <span class="detail-label">设备</span>
              <strong>{{ deviceNameMap[selectedRecord.device_id] || selectedRecord.device_id }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">字段</span>
              <strong>{{ fieldNameMap[selectedRecord.field_id ?? ""] || "无字段" }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">状态</span>
              <strong>{{ alarmStatusLabelMap[selectedRecord.status] ?? selectedRecord.status }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">当前值</span>
              <strong>{{ selectedRecord.current_value || "-" }}</strong>
            </article>
          </div>

          <div class="detail-stack">
            <section class="detail-section">
              <h3>时间线</h3>
              <dl class="detail-list">
                <div>
                  <dt>首次触发</dt>
                  <dd>{{ formatDateTime(selectedRecord.first_triggered_at) }}</dd>
                </div>
                <div>
                  <dt>最近触发</dt>
                  <dd>{{ selectedRecord.last_triggered_at ? formatDateTime(selectedRecord.last_triggered_at) : "-" }}</dd>
                </div>
                <div>
                  <dt>确认时间</dt>
                  <dd>{{ selectedRecord.acknowledged_at ? formatDateTime(selectedRecord.acknowledged_at) : "-" }}</dd>
                </div>
                <div>
                  <dt>恢复时间</dt>
                  <dd>{{ selectedRecord.resolved_at ? formatDateTime(selectedRecord.resolved_at) : "-" }}</dd>
                </div>
              </dl>
            </section>

            <section class="detail-section">
              <h3>追溯窗口</h3>
              <dl class="detail-list">
                <div>
                  <dt>查询窗口</dt>
                  <dd>{{ buildRecordWindowLabel(selectedRecord) }}</dd>
                </div>
                <div>
                  <dt>窗口策略</dt>
                  <dd>{{ anchorStrategyTitle }}</dd>
                </div>
                <div>
                  <dt>范围描述</dt>
                  <dd>{{ windowNarrative }}</dd>
                </div>
                <div>
                  <dt>数据源</dt>
                  <dd>{{ selectedDatasourceLabel }}</dd>
                </div>
              </dl>
            </section>
          </div>

          <section v-if="selectedRecordTelemetryField" class="detail-section detail-section-embedded">
            <h3>窗口统计</h3>
            <dl class="detail-list">
              <div>
                <dt>当前值</dt>
                <dd>{{ formatTelemetryValue(selectedRecordTelemetryField.current_value) }}</dd>
              </div>
              <div>
                <dt>范围</dt>
                <dd>
                  {{ buildTelemetryRangeLabel(selectedRecordTelemetryField.min_value, selectedRecordTelemetryField.max_value, selectedRecordTelemetryField.unit) }}
                </dd>
              </div>
              <div>
                <dt>均值</dt>
                <dd>{{ buildTelemetryAverageLabel(selectedRecordTelemetryField.avg_value, selectedRecordTelemetryField.unit) }}</dd>
              </div>
              <div>
                <dt>最近样本</dt>
                <dd>{{ latestTelemetrySamplesLabel(selectedRecordTelemetryField) }}</dd>
              </div>
            </dl>
          </section>

          <section class="detail-section detail-section-embedded">
            <h3>事件上下文</h3>
            <dl class="detail-list">
              <div>
                <dt>阈值快照</dt>
                <dd>
                  <pre class="detail-pre">{{ formatJson(selectedRecord.threshold_snapshot) }}</pre>
                </dd>
              </div>
              <div>
                <dt>详情</dt>
                <dd>
                  <pre class="detail-pre">{{ formatJson(selectedRecord.detail) }}</pre>
                </dd>
              </div>
            </dl>
          </section>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";

import { fetchTelemetryHistory } from "@/api/monitor/catalog";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import {
  alarmStatusToTone,
  formatDateTime,
  formatTelemetryValue,
  telemetryQualityLabel,
  telemetryQualityToTone,
} from "@/features/monitor/formatters";
import { formatDateTimeInputLabel, parseDateTimeInput, toApiDateTime, toDateTimeLocalValue } from "@/features/monitor/time";
import { fetchMonitorCatalogWorkspace } from "@/features/monitor/workspace";
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type {
  AlarmRecord,
  AlarmStatus,
  Datasource,
  Device,
  DeviceField,
  DeviceStatus,
  DeviceType,
  TelemetryFieldHistory,
  TelemetryHistory,
} from "@/types/monitor";

type DeviceHistoryRow = {
  id: string;
  name: string;
  typeName: string;
  datasourceName: string;
  status: Device["status"];
  fieldCount: number;
  anchorCount: number;
};

type TraceWindowCard = {
  id: string;
  title: string;
  subtitle: string;
  rangeLabel: string;
  durationLabel: string;
  windowMode: string;
  tone: "alarm" | "warning" | "online" | "offline";
  status: AlarmStatus;
};

type TimePresetKey = "recent-2h" | "recent-8h" | "recent-24h" | "alarm-30" | "alarm-120";

const timePresets: Array<{ key: TimePresetKey; label: string }> = [
  { key: "recent-2h", label: "近 2 小时" },
  { key: "recent-8h", label: "近 8 小时" },
  { key: "recent-24h", label: "近 24 小时" },
  { key: "alarm-30", label: "告警前后 30 分钟" },
  { key: "alarm-120", label: "告警前后 2 小时" },
];

const fallbackAlarmStatusOptions: Array<DictionaryOption<AlarmStatus>> = [
  { label: "活动中", value: "active" },
  { label: "已确认", value: "acknowledged" },
  { label: "已恢复", value: "resolved" },
  { label: "已抑制", value: "suppressed" },
];

const fallbackDeviceStatusOptions: Array<DictionaryOption<DeviceStatus>> = [
  { label: "离线", value: "offline" },
  { label: "在线", value: "online" },
  { label: "预警", value: "warning" },
  { label: "告警", value: "alarm" },
  { label: "维护", value: "maintenance" },
];

const loading = ref(true);
const errorMessage = ref("");
const devices = ref<Device[]>([]);
const fields = ref<DeviceField[]>([]);
const datasources = ref<Datasource[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const showSummaryCards = useSummaryCardVisibility("monitor.history");
const records = ref<AlarmRecord[]>([]);
const telemetryLoading = ref(false);
const telemetryError = ref("");
const telemetryHistory = ref<TelemetryHistory | null>(null);
const selectedRecord = ref<AlarmRecord | null>(null);
const alarmStatusOptions = ref<Array<DictionaryOption<AlarmStatus>>>(fallbackAlarmStatusOptions);
const deviceStatusOptions = ref<Array<DictionaryOption<DeviceStatus>>>(fallbackDeviceStatusOptions);

const selectedDeviceId = ref("");
const selectedFieldId = ref("");
const selectedStatus = ref<AlarmStatus | "">("");
const selectedDatasourceId = ref("");
const startAt = ref("");
const endAt = ref("");
const selectedPresetKey = ref<TimePresetKey>("recent-8h");

const deviceNameMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item.name])));
const fieldNameMap = computed(() => Object.fromEntries(fields.value.map((item) => [item.id, item.name])));
const typeNameMap = computed(() => Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])));
const datasourceNameMap = computed(() =>
  Object.fromEntries(datasources.value.map((item) => [item.id, item.name])),
);
const deviceMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item])));
const alarmStatusLabelMap = computed(() => createDictionaryLabelMap(alarmStatusOptions.value));
const deviceStatusLabelMap = computed(() => createDictionaryLabelMap(deviceStatusOptions.value));

const availableFields = computed(() => {
  if (!selectedDeviceId.value) {
    return fields.value;
  }

  const targetDevice = deviceMap.value[selectedDeviceId.value];
  if (!targetDevice) {
    return fields.value;
  }

  return fields.value.filter((item) => item.device_type_id === targetDevice.device_type_id);
});

watch(selectedDeviceId, () => {
  if (selectedFieldId.value && !availableFields.value.some((item) => item.id === selectedFieldId.value)) {
    selectedFieldId.value = "";
  }
});

const filteredDevices = computed(() => {
  return devices.value.filter((device) => {
    if (selectedDeviceId.value && device.id !== selectedDeviceId.value) {
      return false;
    }

    if (selectedDatasourceId.value && device.datasource_id !== selectedDatasourceId.value) {
      return false;
    }

    return true;
  });
});

const filteredFields = computed(() => {
  if (selectedFieldId.value) {
    return fields.value.filter((item) => item.id === selectedFieldId.value);
  }

  if (selectedDeviceId.value) {
    const targetDevice = deviceMap.value[selectedDeviceId.value];
    if (!targetDevice) {
      return [];
    }

    return fields.value.filter((item) => item.device_type_id === targetDevice.device_type_id);
  }

  return fields.value;
});

const filteredRecords = computed(() => {
  const startMs = parseDateTimeInput(startAt.value);
  const endMs = parseDateTimeInput(endAt.value);

  return [...records.value]
    .filter((record) => {
      const device = deviceMap.value[record.device_id];
      const triggerMs = Date.parse(record.first_triggered_at);

      if (selectedDeviceId.value && record.device_id !== selectedDeviceId.value) {
        return false;
      }

      if (selectedFieldId.value && record.field_id !== selectedFieldId.value) {
        return false;
      }

      if (selectedStatus.value && record.status !== selectedStatus.value) {
        return false;
      }

      if (selectedDatasourceId.value && device?.datasource_id !== selectedDatasourceId.value) {
        return false;
      }

      if (startMs !== null && triggerMs < startMs) {
        return false;
      }

      if (endMs !== null && triggerMs > endMs) {
        return false;
      }

      return true;
    })
    .sort((left, right) => Date.parse(right.first_triggered_at) - Date.parse(left.first_triggered_at));
});

const dimensions = computed(() => [
  {
    title: "设备范围",
    count: String(filteredDevices.value.length),
    description: "当前追溯上下文内包含的设备数量。",
  },
  {
    title: "字段范围",
    count: String(filteredFields.value.length),
    description: "当前查询下可用于趋势分析和事件复盘的字段数量。",
  },
  {
    title: "事件锚点",
    count: String(filteredRecords.value.length),
    description: "可作为历史追溯起点的告警记录数量。",
  },
]);

const fieldCountByTypeId = computed<Record<string, number>>(() => {
  return fields.value.reduce<Record<string, number>>((result, item) => {
    result[item.device_type_id] = (result[item.device_type_id] || 0) + 1;
    return result;
  }, {});
});

const anchorCountByDeviceId = computed<Record<string, number>>(() => {
  return filteredRecords.value.reduce<Record<string, number>>((result, item) => {
    result[item.device_id] = (result[item.device_id] || 0) + 1;
    return result;
  }, {});
});

const deviceHistoryRows = computed<DeviceHistoryRow[]>(() => {
  return filteredDevices.value
    .map((device) => ({
      id: device.id,
      name: device.name,
      typeName: typeNameMap.value[device.device_type_id] || device.device_type_id,
      datasourceName: datasourceNameMap.value[device.datasource_id ?? ""] || "未绑定",
      status: device.status,
      fieldCount: fieldCountByTypeId.value[device.device_type_id] || 0,
      anchorCount: anchorCountByDeviceId.value[device.id] || 0,
    }))
    .sort((left, right) => right.anchorCount - left.anchorCount);
});

const selectedDeviceLabel = computed(() => {
  if (!selectedDeviceId.value) {
    return "全部设备";
  }

  return deviceNameMap.value[selectedDeviceId.value] || selectedDeviceId.value;
});

const selectedFieldLabel = computed(() => {
  if (!selectedFieldId.value) {
    return "全部字段";
  }

  return fieldNameMap.value[selectedFieldId.value] || selectedFieldId.value;
});

const selectedDatasourceLabel = computed(() => {
  if (!selectedDatasourceId.value) {
    return "全部数据源";
  }

  return datasourceNameMap.value[selectedDatasourceId.value] || selectedDatasourceId.value;
});

const telemetryTargetDeviceId = computed(() => {
  if (selectedDeviceId.value) {
    return selectedDeviceId.value;
  }

  return filteredDevices.value[0]?.id || "";
});

const telemetryTargetLabel = computed(() => {
  if (!telemetryTargetDeviceId.value) {
    return "暂无遥测目标";
  }

  return deviceNameMap.value[telemetryTargetDeviceId.value] || telemetryTargetDeviceId.value;
});

const telemetryTargetDescription = computed(() => {
  if (!telemetryTargetDeviceId.value) {
    return "至少匹配到一台设备后，才会触发遥测历史查询。";
  }

  const fieldCount = telemetryHistory.value?.fields.length || 0;
  return `后端时序查询当前针对焦点设备执行，已返回 ${fieldCount} 个字段窗口。`;
});

const activeWindowLabel = computed(() => {
  if (!startAt.value && !endAt.value) {
    return "未设置时间窗口";
  }

  const startLabel = startAt.value ? formatDateTimeInputLabel(startAt.value) : "开放起点";
  const endLabel = endAt.value ? formatDateTimeInputLabel(endAt.value) : "开放终点";
    return `${startLabel} 至 ${endLabel}`;
});

const windowDurationMinutes = computed(() => {
  const startMs = parseDateTimeInput(startAt.value);
  const endMs = parseDateTimeInput(endAt.value);

  if (startMs === null || endMs === null || endMs <= startMs) {
    return null;
  }

  return Math.round((endMs - startMs) / 60000);
});

const windowNarrative = computed(() => {
  if (windowDurationMinutes.value === null) {
    return "当前为开放式时间筛选，同时设置开始与结束时间后可锁定有限追溯窗口。";
  }

  const hours = (windowDurationMinutes.value / 60).toFixed(windowDurationMinutes.value % 60 === 0 ? 0 : 1);
  return `当前追溯窗口覆盖 ${hours} 小时历史区间。`;
});

const anchorStrategyTitle = computed(() => {
  if (selectedPresetKey.value === "alarm-30" || selectedPresetKey.value === "alarm-120") {
    return "告警中心窗口";
  }

  return "近期历史窗口";
});

const anchorStrategyDescription = computed(() => {
  if (selectedPresetKey.value === "alarm-30") {
    return "每个锚点以前后 30 分钟作为追溯中心窗口。";
  }

  if (selectedPresetKey.value === "alarm-120") {
    return "每个锚点以前后 2 小时作为追溯中心窗口。";
  }

  return "当前工作区使用滚动近期历史切片查看记录。";
});

const traceWindowCards = computed<TraceWindowCard[]>(() => {
  return filteredRecords.value.slice(0, 6).map((record) => {
    const tone = alarmStatusToTone(record.status);
    const range = buildRecordWindow(record);

    return {
      id: record.id,
      title: record.message,
      subtitle: `${deviceNameMap.value[record.device_id] || record.device_id} / ${
        fieldNameMap.value[record.field_id ?? ""] || "无字段"
      }`,
      rangeLabel: `${formatDateTime(range.start)} 至 ${formatDateTime(range.end)}`,
      durationLabel: buildDurationLabel(range.start, range.end),
      windowMode:
        selectedPresetKey.value === "alarm-30" || selectedPresetKey.value === "alarm-120"
          ? "告警中心窗口"
          : "查询对齐窗口",
      tone,
      status: record.status,
    };
  });
});

const selectedRecordTelemetryField = computed(() => {
  if (!selectedRecord.value?.field_id || !telemetryHistory.value) {
    return null;
  }

  return telemetryHistory.value.fields.find((item) => item.field_id === selectedRecord.value?.field_id) || null;
});

watch(
  records,
  (items) => {
    if (!items.length || startAt.value || endAt.value) {
      return;
    }

    applyPreset("recent-8h");
  },
  { immediate: true },
);

watch(
  [telemetryTargetDeviceId, startAt, endAt, selectedFieldId],
  () => {
    void loadTelemetryWindow();
  },
  { immediate: true },
);

function formatJson(value: Record<string, unknown>): string {
  return JSON.stringify(value, null, 2);
}

function buildTelemetryAverageLabel(avgValue: number | null, unit: string | null): string {
  if (avgValue === null) {
    return "均值不可用";
  }

  return `均值 ${avgValue}${unit ? ` ${unit}` : ""}`;
}

function buildTelemetryRangeLabel(
  minValue: number | null,
  maxValue: number | null,
  unit: string | null,
): string {
  if (minValue === null || maxValue === null) {
    return "范围不可用";
  }

  return `${minValue} - ${maxValue}${unit ? ` ${unit}` : ""}`;
}

function latestTelemetrySamplesLabel(field: TelemetryFieldHistory): string {
  return field.samples
    .slice(-3)
    .map((item) => `${formatDateTime(item.timestamp)} ${formatTelemetryValue(item.value)}`)
    .join(" / ");
}

function telemetryCollectModeLabel(mode: string): string {
  if (mode === "polling") {
    return "轮询采集";
  }

  if (mode === "subscription") {
    return "订阅采集";
  }

  return "计算字段";
}

function telemetryIntervalSeconds(): number {
  if (windowDurationMinutes.value === null) {
    return 300;
  }

  if (windowDurationMinutes.value >= 12 * 60) {
    return 900;
  }

  if (windowDurationMinutes.value >= 4 * 60) {
    return 600;
  }

  return 300;
}

function recentReferenceTime(): Date {
  if (records.value.length) {
    const latest = Math.max(...records.value.map((item) => Date.parse(item.first_triggered_at)));
    return new Date(latest);
  }

  return new Date();
}

function applyPreset(presetKey: TimePresetKey) {
  selectedPresetKey.value = presetKey;

  const end = recentReferenceTime();
  const start = new Date(end.getTime());

  if (presetKey === "recent-2h") {
    start.setHours(start.getHours() - 2);
  } else if (presetKey === "recent-8h") {
    start.setHours(start.getHours() - 8);
  } else if (presetKey === "recent-24h") {
    start.setHours(start.getHours() - 24);
  } else if (presetKey === "alarm-30") {
    start.setMinutes(start.getMinutes() - 30);
    end.setMinutes(end.getMinutes() + 30);
  } else if (presetKey === "alarm-120") {
    start.setHours(start.getHours() - 2);
    end.setHours(end.getHours() + 2);
  }

  startAt.value = toDateTimeLocalValue(start);
  endAt.value = toDateTimeLocalValue(end);
}

function buildRecordWindow(record: AlarmRecord): { start: string; end: string } {
  const anchorMs = Date.parse(record.first_triggered_at);

  if (selectedPresetKey.value === "alarm-30") {
    return {
      start: new Date(anchorMs - 30 * 60 * 1000).toISOString(),
      end: new Date(anchorMs + 30 * 60 * 1000).toISOString(),
    };
  }

  if (selectedPresetKey.value === "alarm-120") {
    return {
      start: new Date(anchorMs - 120 * 60 * 1000).toISOString(),
      end: new Date(anchorMs + 120 * 60 * 1000).toISOString(),
    };
  }

  const start = startAt.value
    ? new Date(parseDateTimeInput(startAt.value) ?? anchorMs).toISOString()
    : record.first_triggered_at;
  const end = endAt.value
    ? new Date(parseDateTimeInput(endAt.value) ?? anchorMs).toISOString()
    : record.last_triggered_at || record.first_triggered_at;

  return { start, end };
}

function buildDurationLabel(start: string, end: string): string {
  const diffMinutes = Math.max(1, Math.round((Date.parse(end) - Date.parse(start)) / 60000));
  if (diffMinutes >= 60) {
    const hours = (diffMinutes / 60).toFixed(diffMinutes % 60 === 0 ? 0 : 1);
    return `${hours} 小时窗口`;
  }

  return `${diffMinutes} 分钟窗口`;
}

function buildRecordWindowLabel(record: AlarmRecord): string {
  const range = buildRecordWindow(record);
  return `${formatDateTime(range.start)} 至 ${formatDateTime(range.end)}`;
}

function openRecord(record: AlarmRecord) {
  selectedRecord.value = record;
}

function closeRecord() {
  selectedRecord.value = null;
}

async function loadTelemetryWindow() {
  if (!telemetryTargetDeviceId.value) {
    telemetryHistory.value = null;
    telemetryError.value = "";
    return;
  }

  telemetryLoading.value = true;
  telemetryError.value = "";

  try {
    telemetryHistory.value = await fetchTelemetryHistory({
      deviceId: telemetryTargetDeviceId.value,
      startAt: toApiDateTime(startAt.value),
      endAt: toApiDateTime(endAt.value),
      fieldId: selectedFieldId.value || undefined,
      sampleIntervalSeconds: telemetryIntervalSeconds(),
    });
  } catch (error) {
    telemetryHistory.value = null;
    telemetryError.value = error instanceof Error ? error.message : "加载遥测窗口失败。";
  } finally {
    telemetryLoading.value = false;
  }
}

async function loadHistoryWorkspace() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [workspace, dictionaryAlarmStatusOptions, dictionaryDeviceStatusOptions] = await Promise.all([
      fetchMonitorCatalogWorkspace(),
      loadDictionaryOptions<AlarmStatus>("alarm_status", fallbackAlarmStatusOptions),
      loadDictionaryOptions<DeviceStatus>("device_status", fallbackDeviceStatusOptions),
    ]);

    devices.value = workspace.devices;
    fields.value = workspace.deviceFields;
    datasources.value = workspace.datasources;
    deviceTypes.value = workspace.deviceTypes;
    records.value = workspace.alarmRecords;
    alarmStatusOptions.value = dictionaryAlarmStatusOptions;
    deviceStatusOptions.value = dictionaryDeviceStatusOptions;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载历史查询工作区失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadHistoryWorkspace();
});
</script>

