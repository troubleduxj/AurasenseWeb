<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      eyebrow="业务统计"
      title="统计分析"
      description="聚合设备状态、告警等级、规则覆盖和采集接入情况，为运维评估、周报输出和后续优化提供统一视角。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadStatistics" :disabled="loading">
            刷新
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <article class="summary-card summary-card-accent">
        <label>在线率</label>
        <strong>{{ onlineRate }}%</strong>
        <p>当前在线状态设备占全部设备的比例。</p>
      </article>
      <article class="summary-card">
        <label>规则覆盖率</label>
        <strong>{{ ruleCoverageRate }}%</strong>
        <p>已被告警规则覆盖的监测字段占全部字段的比例。</p>
      </article>
      <article class="summary-card summary-card-warning">
        <label>严重告警</label>
        <strong>{{ criticalAlarmCount }}</strong>
        <p>当前等级为“严重”的告警事件数量。</p>
      </article>
    </div>

    <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
    <div v-else-if="loading" class="state-banner">正在加载统计分析数据...</div>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="设备状态分布"
          description="按设备运行状态查看当前结构分布，便于识别离线、维护和异常设备占比。"
          :meta="`${statusSegments.length} 组`"
        />

        <div class="distribution-list">
          <div v-for="segment in statusSegments" :key="segment.label" class="distribution-row">
            <div class="distribution-head">
              <strong>{{ segment.label }}</strong>
              <span>{{ segment.count }} / {{ devices.length || 1 }}</span>
            </div>
            <div class="distribution-track">
              <div class="distribution-fill" :class="segment.tone" :style="{ width: `${segment.percent}%` }" />
            </div>
          </div>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="告警等级分布"
          description="根据当前告警记录统计事件等级结构，用于观察现场风险重心。"
          :meta="`${alarmSegments.length} 组`"
        />

        <div class="distribution-list">
          <div v-for="segment in alarmSegments" :key="segment.label" class="distribution-row">
            <div class="distribution-head">
              <strong>{{ segment.label }}</strong>
              <span>{{ segment.count }} / {{ alarms.length || 1 }}</span>
            </div>
            <div class="distribution-track">
              <div class="distribution-fill" :class="segment.tone" :style="{ width: `${segment.percent}%` }" />
            </div>
          </div>
        </div>
      </section>
    </div>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="设备类型覆盖"
          description="按设备类型聚合设备数、字段数、规则数和事件数，判断哪些模型需要优先深化。"
          :meta="`${typeSummaries.length} 行`"
        />

        <div class="table-shell">
          <table class="data-table table-layout-fixed">
            <thead>
              <tr>
                <th>类型</th>
                <th>设备数</th>
                <th>字段数</th>
                <th>规则数</th>
                <th>事件数</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="summary in typeSummaries" :key="summary.id">
                <td>
                  <strong>{{ summary.name }}</strong>
                  <div class="table-meta">{{ summary.code }}</div>
                </td>
                <td>{{ summary.deviceCount }}</td>
                <td>{{ summary.fieldCount }}</td>
                <td>{{ summary.ruleCount }}</td>
                <td>{{ summary.alarmCount }}</td>
              </tr>
              <tr v-if="!loading && typeSummaries.length === 0">
                <td colspan="5" class="empty-cell">当前暂无设备类型统计数据。</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="采集接入统计"
          description="从数据源维度查看设备挂载数量和轮询配置，判断采集链路覆盖情况。"
          :meta="`${datasourceSummaries.length} 项`"
        />

        <div class="catalog-grid">
          <article v-for="item in datasourceSummaries" :key="item.id" class="catalog-card">
            <div class="catalog-topline">
              <strong>{{ item.name }}</strong>
              <span class="catalog-tag">{{ datasourceTypeLabelMap[item.type] ?? item.type }}</span>
            </div>
            <p>{{ item.enabled ? "当前处于启用状态。" : "当前处于停用状态。" }}</p>
            <dl class="catalog-meta">
              <div>
                <dt>挂载设备</dt>
                <dd>{{ item.deviceCount }}</dd>
              </div>
              <div>
                <dt>轮询周期</dt>
                <dd>{{ item.pollingLabel }}</dd>
              </div>
              <div>
                <dt>状态</dt>
                <dd>{{ item.enabled ? "启用" : "停用" }}</dd>
              </div>
            </dl>
          </article>
          <div v-if="!loading && datasourceSummaries.length === 0" class="state-banner">
            当前暂无数据源统计数据。
          </div>
        </div>
      </section>
    </div>

    <section class="page-card">
      <MonitorSectionHeader
        title="事件状态观察"
        description="按事件生命周期查看待处理、已确认、已恢复和已抑制的分布情况。"
        :meta="`${statusCards.length} 项`"
      />

      <div class="catalog-grid">
        <article v-for="card in statusCards" :key="card.title" class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ card.title }}</strong>
            <span class="catalog-tag">{{ card.count }}</span>
          </div>
          <p>{{ card.description }}</p>
        </article>
      </div>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";

import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import { fetchMonitorRuleWorkspace } from "@/features/monitor/workspace";
import type {
  AlarmLevel,
  AlarmRecord,
  AlarmRule,
  Datasource,
  Device,
  DeviceField,
  DeviceStatus,
  DeviceType,
} from "@/types/monitor";

type DistributionSegment = {
  label: string;
  tone: string;
  count: number;
  percent: number;
};

type TypeSummary = {
  id: string;
  code: string;
  name: string;
  deviceCount: number;
  fieldCount: number;
  ruleCount: number;
  alarmCount: number;
};

type DatasourceSummary = {
  id: string;
  name: string;
  type: string;
  enabled: boolean;
  deviceCount: number;
  pollingLabel: string;
};

const datasourceTypeLabelMap: Record<string, string> = {
  tdengine: "TDengine",
  mqtt: "MQTT",
  opc_ua: "OPC UA",
  modbus_tcp: "Modbus TCP",
  http_pull: "HTTP 拉取",
};

const loading = ref(true);
const errorMessage = ref("");
const devices = ref<Device[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const fields = ref<DeviceField[]>([]);
const alarms = ref<AlarmRecord[]>([]);
const alarmRules = ref<AlarmRule[]>([]);
const datasources = ref<Datasource[]>([]);
const showSummaryCards = useSummaryCardVisibility("monitor.statistics");

const onlineRate = computed(() => {
  if (devices.value.length === 0) {
    return 0;
  }

  const onlineCount = devices.value.filter((item) => item.status === "online").length;
  return Math.round((onlineCount / devices.value.length) * 100);
});

const criticalAlarmCount = computed(() => alarms.value.filter((item) => item.level === "critical").length);

const ruleCoverageRate = computed(() => {
  if (fields.value.length === 0) {
    return 0;
  }

  const coveredFieldIds = new Set(alarmRules.value.map((item) => item.field_id).filter(Boolean));
  return Math.round((coveredFieldIds.size / fields.value.length) * 100);
});

function createSegment<T extends string>(
  label: string,
  tone: string,
  values: T[],
  targets: readonly T[],
  total: number,
): DistributionSegment {
  const count = values.filter((item) => targets.includes(item)).length;
  const percent = total === 0 ? 0 : Math.max(8, Math.round((count / total) * 100));

  return {
    label,
    tone,
    count,
    percent: count === 0 ? 0 : percent,
  };
}

const statusSegments = computed(() => {
  const values = devices.value.map((item) => item.status);
  return [
    createSegment<DeviceStatus>("在线", "distribution-fill-success", values, ["online"], devices.value.length),
    createSegment<DeviceStatus>("维护", "distribution-fill-info", values, ["maintenance"], devices.value.length),
    createSegment<DeviceStatus>("离线", "distribution-fill-muted", values, ["offline"], devices.value.length),
    createSegment<DeviceStatus>("预警 / 告警", "distribution-fill-warning", values, ["warning", "alarm"], devices.value.length),
  ];
});

const alarmSegments = computed(() => {
  const values = alarms.value.map((item) => item.level);
  return [
    createSegment<AlarmLevel>("严重", "distribution-fill-danger", values, ["critical"], alarms.value.length),
    createSegment<AlarmLevel>("预警", "distribution-fill-warning", values, ["warning"], alarms.value.length),
    createSegment<AlarmLevel>("提示", "distribution-fill-info", values, ["info"], alarms.value.length),
  ];
});

const fieldCountByTypeId = computed<Record<string, number>>(() => {
  return fields.value.reduce<Record<string, number>>((result, item) => {
    result[item.device_type_id] = (result[item.device_type_id] || 0) + 1;
    return result;
  }, {});
});

const deviceCountByTypeId = computed<Record<string, number>>(() => {
  return devices.value.reduce<Record<string, number>>((result, item) => {
    result[item.device_type_id] = (result[item.device_type_id] || 0) + 1;
    return result;
  }, {});
});

const ruleCountByTypeId = computed<Record<string, number>>(() => {
  return alarmRules.value.reduce<Record<string, number>>((result, item) => {
    if (item.device_type_id) {
      result[item.device_type_id] = (result[item.device_type_id] || 0) + 1;
    }

    return result;
  }, {});
});

const alarmCountByTypeId = computed<Record<string, number>>(() => {
  const deviceTypeByDeviceId = Object.fromEntries(devices.value.map((item) => [item.id, item.device_type_id]));

  return alarms.value.reduce<Record<string, number>>((result, item) => {
    const typeId = deviceTypeByDeviceId[item.device_id];
    if (typeId) {
      result[typeId] = (result[typeId] || 0) + 1;
    }

    return result;
  }, {});
});

const typeSummaries = computed<TypeSummary[]>(() => {
  return deviceTypes.value.map((item) => ({
    id: item.id,
    code: item.code,
    name: item.name,
    deviceCount: deviceCountByTypeId.value[item.id] || 0,
    fieldCount: fieldCountByTypeId.value[item.id] || 0,
    ruleCount: ruleCountByTypeId.value[item.id] || 0,
    alarmCount: alarmCountByTypeId.value[item.id] || 0,
  }));
});

const datasourceSummaries = computed<DatasourceSummary[]>(() => {
  const linkedDeviceCountMap = devices.value.reduce<Record<string, number>>((result, item) => {
    if (item.datasource_id) {
      result[item.datasource_id] = (result[item.datasource_id] || 0) + 1;
    }

    return result;
  }, {});

  return datasources.value.map((item) => {
    const interval = item.polling_config.interval_seconds;
    return {
      id: item.id,
      name: item.name,
      type: item.type,
      enabled: item.enabled,
      deviceCount: linkedDeviceCountMap[item.id] || 0,
      pollingLabel: typeof interval === "number" ? `${interval} 秒` : "-",
    };
  });
});

const statusCards = computed(() => {
  const activeCount = alarms.value.filter((item) => item.status === "active").length;
  const acknowledgedCount = alarms.value.filter((item) => item.status === "acknowledged").length;
  const resolvedCount = alarms.value.filter((item) => item.status === "resolved").length;
  const suppressedCount = alarms.value.filter((item) => item.status === "suppressed").length;

  return [
    {
      title: "待处理",
      count: activeCount,
      description: "仍需立即关注和处理的事件数量。",
    },
    {
      title: "已确认",
      count: acknowledgedCount,
      description: "已被值班人员确认，但尚未完全恢复的事件数量。",
    },
    {
      title: "已恢复",
      count: resolvedCount,
      description: "已经恢复并完成闭环的事件数量。",
    },
    {
      title: "已抑制",
      count: suppressedCount,
      description: "被抑制或暂不参与处置的事件数量。",
    },
  ];
});

async function loadStatistics() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const workspace = await fetchMonitorRuleWorkspace();

    devices.value = workspace.devices;
    deviceTypes.value = workspace.deviceTypes;
    fields.value = workspace.deviceFields;
    alarms.value = workspace.alarmRecords;
    alarmRules.value = workspace.alarmRules;
    datasources.value = workspace.datasources;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载统计分析数据失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadStatistics();
});
</script>

