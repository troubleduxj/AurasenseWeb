<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      eyebrow="告警"
      title="告警监控"
      description="汇总现场未闭环事件和规则态势，帮助值班人员快速判断哪些信号仍需跟进处理。"
      chip-label="监控中心"
      :chip-title="`${openRecords.length} 条未恢复告警`"
      chip-note="同时呈现活动事件、确认状态和规则覆盖情况。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadMonitoringData" :disabled="loading">
            刷新
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        label="未恢复事件"
        :value="openRecords.length"
        note="仍需值班人员关注和处置的告警事件。"
        tone="accent"
      />
      <MonitorStatCard
        label="活动告警"
        :value="activeRecords.length"
        note="当前仍处于活动状态、尚未确认的事件。"
      />
      <MonitorStatCard
        label="严重事件"
        :value="criticalOpenCount"
        note="当前未恢复且等级为严重的告警数量。"
        tone="warning"
      />
    </div>

    <div v-if="submitError" class="state-banner state-banner-error">{{ submitError }}</div>
    <div v-else-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>
    <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
    <div v-else-if="loading" class="state-banner">正在加载告警监控总览...</div>

    <div class="content-grid">
      <section class="page-card">
        <MonitorSectionHeader
          title="待处理告警队列"
          description="提供事件详情、确认和恢复入口，便于快速处理未闭环告警。"
          :meta="`${openRecords.length} 条`"
        />

        <div class="alarm-list">
          <article v-for="record in openRecords" :key="record.id" class="alarm-item">
            <div class="alarm-topline">
              <strong>{{ record.message }}</strong>
              <span class="alarm-level" :data-level="record.level">{{ alarmLevelLabelMap[record.level] ?? record.level }}</span>
            </div>
            <p>{{ deviceNameMap[record.device_id] || record.device_id }} / {{ fieldLabel(record.field_id) }}</p>
            <p>
              当前值 {{ record.current_value || "-" }} / 首次触发
              {{ formatDateTime(record.first_triggered_at) }}
            </p>
            <div class="table-actions">
              <button class="ghost-button" type="button" @click="openDetail(record)">详情</button>
              <button
                v-if="record.status === 'active'"
                class="secondary-button"
                type="button"
                :disabled="isUpdating(record.id)"
                @click="applyStatus(record, 'acknowledged')"
              >
                {{ isUpdating(record.id) ? "处理中..." : "确认" }}
              </button>
              <button
                v-if="record.status !== 'resolved'"
                class="primary-button"
                type="button"
                :disabled="isUpdating(record.id)"
                @click="applyStatus(record, 'resolved')"
              >
                {{ isUpdating(record.id) ? "处理中..." : "恢复" }}
              </button>
            </div>
          </article>
          <div v-if="!loading && openRecords.length === 0" class="state-banner state-banner-success">
            当前没有未恢复告警。
          </div>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          title="规则运行概览"
          description="基于 `/api/v1/alarm-rules` 汇总当前规则覆盖范围、目标映射和启停状态。"
          :meta="`${rules.length} 条`"
        />

        <div class="table-shell">
          <table class="data-table table-layout-fixed">
            <thead>
              <tr>
                <th>规则</th>
                <th>作用目标</th>
                <th>等级</th>
                <th>状态</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="rule in rules" :key="rule.id">
                <td>
                  <strong>{{ rule.name }}</strong>
                  <div class="table-meta">{{ rule.code }}</div>
                </td>
                <td>{{ ruleTargetLabel(rule) }}</td>
                <td>
                  <span class="alarm-level" :data-level="rule.level">{{ alarmLevelLabelMap[rule.level] ?? rule.level }}</span>
                </td>
                <td>
                  <span class="status-pill" :data-status="rule.enabled ? 'online' : 'offline'">
                    {{ rule.enabled ? "启用" : "停用" }}
                  </span>
                </td>
              </tr>
              <tr v-if="!loading && rules.length === 0">
                <td colspan="4" class="empty-cell">当前暂无告警规则。</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>

    <section class="page-card">
      <MonitorSectionHeader
        title="运行快照"
        description="快速了解当前事件处理压力和规则边界。"
        meta="4 项指标"
      />

      <div class="catalog-grid">
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>启用规则</strong>
            <span class="catalog-tag">{{ enabledRulesCount }}</span>
          </div>
          <p>当前实际参与事件判定的规则数量。</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>已确认</strong>
            <span class="catalog-tag">{{ acknowledgedCount }}</span>
          </div>
          <p>已经确认但尚未完全恢复的事件数量。</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>严重规则</strong>
            <span class="catalog-tag">{{ criticalRulesCount }}</span>
          </div>
          <p>标记为严重等级的规则数量。</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>已恢复</strong>
            <span class="catalog-tag">{{ resolvedCount }}</span>
          </div>
          <p>已经恢复并完成闭环的事件数量。</p>
        </article>
      </div>
    </section>

    <div v-if="detailRecord" class="modal-backdrop" @click.self="closeDetail">
      <section class="modal-panel modal-panel-wide">
        <div class="modal-header">
          <div>
            <div class="page-eyebrow">告警事件</div>
            <h2>{{ detailRecord.message }}</h2>
            <p class="editor-note">在同一处理窗口中查看事件上下文、时间线和规则映射。</p>
          </div>
          <button class="ghost-button" type="button" @click="closeDetail">关闭</button>
        </div>

        <div class="modal-body">
          <div class="detail-grid">
            <article class="detail-card">
              <span class="detail-label">设备</span>
              <strong>{{ deviceNameMap[detailRecord.device_id] || detailRecord.device_id }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">字段</span>
              <strong>{{ fieldLabel(detailRecord.field_id) }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">规则</span>
              <strong>{{ ruleNameMap[detailRecord.rule_id ?? ""] || "手动 / 未知" }}</strong>
            </article>
            <article class="detail-card">
              <span class="detail-label">状态</span>
              <strong>{{ detailRecord.status }}</strong>
            </article>
          </div>

          <div class="detail-stack">
            <section class="detail-section">
              <h3>时间线</h3>
              <dl class="detail-list">
                <div>
                  <dt>首次触发</dt>
                  <dd>{{ formatDateTime(detailRecord.first_triggered_at) }}</dd>
                </div>
                <div>
                  <dt>最近触发</dt>
                  <dd>{{ detailRecord.last_triggered_at ? formatDateTime(detailRecord.last_triggered_at) : "-" }}</dd>
                </div>
                <div>
                  <dt>确认时间</dt>
                  <dd>{{ detailRecord.acknowledged_at ? formatDateTime(detailRecord.acknowledged_at) : "-" }}</dd>
                </div>
                <div>
                  <dt>恢复时间</dt>
                  <dd>{{ detailRecord.resolved_at ? formatDateTime(detailRecord.resolved_at) : "-" }}</dd>
                </div>
              </dl>
            </section>

            <section class="detail-section">
              <h3>负载内容</h3>
              <dl class="detail-list">
                <div>
                  <dt>当前值</dt>
                  <dd>{{ detailRecord.current_value || "-" }}</dd>
                </div>
                <div>
                  <dt>阈值快照</dt>
                  <dd>
                    <pre class="detail-pre">{{ formatJson(detailRecord.threshold_snapshot) }}</pre>
                  </dd>
                </div>
                <div>
                  <dt>详情</dt>
                  <dd>
                    <pre class="detail-pre">{{ formatJson(detailRecord.detail) }}</pre>
                  </dd>
                </div>
              </dl>
            </section>
          </div>

          <div class="form-actions">
            <button
              v-if="detailRecord.status === 'active'"
              class="secondary-button"
              type="button"
              :disabled="isUpdating(detailRecord.id)"
              @click="applyStatus(detailRecord, 'acknowledged')"
            >
              {{ isUpdating(detailRecord.id) ? "处理中..." : "确认" }}
            </button>
            <button
              v-if="detailRecord.status !== 'resolved'"
              class="primary-button"
              type="button"
              :disabled="isUpdating(detailRecord.id)"
              @click="applyStatus(detailRecord, 'resolved')"
            >
              {{ isUpdating(detailRecord.id) ? "处理中..." : "恢复" }}
            </button>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";

import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { updateAlarmRecord } from "@/api/monitor/catalog";
import { formatDateTime } from "@/features/monitor/formatters";
import { fetchMonitorRuleWorkspace } from "@/features/monitor/workspace";
import { createDictionaryLabelMap, loadDictionaryOptions } from "@/features/system/dictionaries";
import type { AlarmRecord, AlarmRule, AlarmStatus, Device, DeviceField } from "@/types/monitor";

const loading = ref(true);
const updatingRecordId = ref<string | null>(null);
const errorMessage = ref("");
const submitError = ref("");
const submitSuccess = ref("");
const records = ref<AlarmRecord[]>([]);
const rules = ref<AlarmRule[]>([]);
const devices = ref<Device[]>([]);
const fields = ref<DeviceField[]>([]);
const detailRecord = ref<AlarmRecord | null>(null);
const showSummaryCards = useSummaryCardVisibility("monitor.alarm.monitoring");
const alarmStatusLabelMap: Record<AlarmStatus, string> = {
  active: "活动中",
  acknowledged: "已确认",
  resolved: "已恢复",
  suppressed: "已抑制",
};
const alarmLevelLabelMap = ref<Record<string, string>>({
  info: "提示",
  warning: "预警",
  critical: "严重",
});

const openRecords = computed(() => records.value.filter((item) => item.status !== "resolved"));
const activeRecords = computed(() => records.value.filter((item) => item.status === "active"));
const acknowledgedCount = computed(() => records.value.filter((item) => item.status === "acknowledged").length);
const resolvedCount = computed(() => records.value.filter((item) => item.status === "resolved").length);
const criticalOpenCount = computed(() => openRecords.value.filter((item) => item.level === "critical").length);
const enabledRulesCount = computed(() => rules.value.filter((item) => item.enabled).length);
const criticalRulesCount = computed(() => rules.value.filter((item) => item.level === "critical").length);
const deviceNameMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item.name])));
const fieldNameMap = computed(() => Object.fromEntries(fields.value.map((item) => [item.id, item.name])));
const ruleNameMap = computed(() => Object.fromEntries(rules.value.map((item) => [item.id, item.name])));

function formatJson(value: Record<string, unknown>): string {
  return JSON.stringify(value, null, 2);
}

function fieldLabel(fieldId: string | null): string {
  if (!fieldId) {
    return "无字段";
  }

  return fieldNameMap.value[fieldId] || fieldId;
}

function ruleTargetLabel(rule: AlarmRule): string {
  const device = rule.device_id ? deviceNameMap.value[rule.device_id] || rule.device_id : "全部设备";
  const field = rule.field_id ? fieldLabel(rule.field_id) : "全部字段";
  return `${device} / ${field}`;
}

function isUpdating(recordId: string): boolean {
  return updatingRecordId.value === recordId;
}

function openDetail(record: AlarmRecord) {
  detailRecord.value = record;
}

function closeDetail() {
  detailRecord.value = null;
}

async function loadMonitoringData() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [workspace, alarmLevelOptions] = await Promise.all([
      fetchMonitorRuleWorkspace(),
      loadDictionaryOptions("alarm_level", [
        { label: "提示", value: "info" },
        { label: "预警", value: "warning" },
        { label: "严重", value: "critical" },
      ]),
    ]);
    records.value = workspace.alarmRecords;
    rules.value = workspace.alarmRules;
    devices.value = workspace.devices;
    fields.value = workspace.deviceFields;
    alarmLevelLabelMap.value = createDictionaryLabelMap(alarmLevelOptions);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载告警监控数据失败。";
  } finally {
    loading.value = false;
  }
}

async function applyStatus(record: AlarmRecord, status: AlarmStatus) {
  if (updatingRecordId.value) {
    return;
  }

  updatingRecordId.value = record.id;
  submitError.value = "";
  submitSuccess.value = "";

  try {
    const updated = await updateAlarmRecord(record.id, { status });
    await loadMonitoringData();
    detailRecord.value = updated;
    submitSuccess.value = `告警记录已更新为 ${updated.status}。`;
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : "更新告警记录失败。";
  } finally {
    updatingRecordId.value = null;
  }
}

onMounted(() => {
  void loadMonitoringData();
});
</script>

