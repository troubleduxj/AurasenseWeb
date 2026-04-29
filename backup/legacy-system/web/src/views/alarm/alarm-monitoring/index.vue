<template>
  <CommonPage show-footer title="报警系统监控">
    <template #action>
      <NButton type="primary" @click="refreshData">
        <TheIcon icon="material-symbols:refresh" :size="16" class="mr-5" />
        刷新
      </NButton>
      <NButton type="info" @click="refreshRules" :loading="refreshingRules">
        <TheIcon icon="material-symbols:cached" :size="16" class="mr-5" />
        刷新规则缓存
      </NButton>
    </template>

    <NSpin :show="loading">
      <!-- 系统状态概览 -->
      <NCard title="系统状态" class="mb-15" size="small">
        <div class="grid grid-cols-4 gap-15">
          <div class="stat-card">
            <div class="stat-icon" :style="{ background: systemStatus === 'running' ? '#18a058' : '#d03050' }">
              <TheIcon :icon="systemStatus === 'running' ? 'material-symbols:check-circle' : 'material-symbols:error'" :size="32" />
            </div>
            <div class="stat-content">
              <div class="stat-label">系统状态</div>
              <div class="stat-value">{{ systemStatus === 'running' ? '运行中' : '已停止' }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background: #2080f0">
              <TheIcon icon="material-symbols:rule" :size="32" />
            </div>
            <div class="stat-content">
              <div class="stat-label">启用规则</div>
              <div class="stat-value">{{ statistics.enabled_rules }} / {{ statistics.total_rules }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background: #f0a020">
              <TheIcon icon="material-symbols:notifications-active" :size="32" />
            </div>
            <div class="stat-content">
              <div class="stat-label">活跃报警</div>
              <div class="stat-value">{{ statistics.active_alarms }}</div>
            </div>
          </div>

          <div class="stat-card">
            <div class="stat-icon" style="background: #d03050">
              <TheIcon icon="material-symbols:priority-high" :size="32" />
            </div>
            <div class="stat-content">
              <div class="stat-label">待处理</div>
              <div class="stat-value">{{ statistics.pending_alarms }}</div>
            </div>
          </div>
        </div>
      </NCard>

      <!-- 报警引擎状态 -->
      <NCard title="报警引擎" class="mb-15" size="small">
        <NDescriptions :column="3" bordered size="small">
          <NDescriptionsItem label="状态">
            <NTag :type="engineStatus.status === 'running' ? 'success' : 'error'">
              {{ engineStatus.status === 'running' ? '运行中' : '已停止' }}
            </NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="规则缓存">
            {{ engineStatus.cache_info?.total_rules || 0 }} 条规则
          </NDescriptionsItem>
          <NDescriptionsItem label="缓存时间">
            {{ formatTime(engineStatus.cache_info?.cache_time) }}
          </NDescriptionsItem>
          <NDescriptionsItem label="活跃报警">
            {{ engineStatus.active_alarms_count || 0 }} 个设备
          </NDescriptionsItem>
          <NDescriptionsItem label="维护设备">
            {{ engineStatus.maintenance_devices_count || 0 }} 个设备
          </NDescriptionsItem>
          <NDescriptionsItem label="触发计数">
            {{ engineStatus.trigger_counts || 0 }} 个设备
          </NDescriptionsItem>
        </NDescriptions>

        <div v-if="engineStatus.cache_info?.device_types?.length" class="mt-15">
          <div class="text-sm mb-10">设备类型覆盖:</div>
          <div class="flex flex-wrap gap-5">
            <NTag v-for="type in engineStatus.cache_info.device_types" :key="type" size="small">
              {{ type }}
            </NTag>
          </div>
        </div>
      </NCard>

      <!-- 调度器状态 -->
      <NCard title="定时任务调度器" class="mb-15" size="small">
        <NDescriptions :column="3" bordered size="small">
          <NDescriptionsItem label="状态">
            <NTag :type="schedulerStatus.running ? 'success' : 'error'">
              {{ schedulerStatus.running ? '运行中' : '已停止' }}
            </NTag>
          </NDescriptionsItem>
          <NDescriptionsItem label="启动时间">
            {{ formatTime(schedulerStatus.start_time) }}
          </NDescriptionsItem>
          <NDescriptionsItem label="运行时长">
            {{ formatDuration(schedulerStatus.uptime_seconds) }}
          </NDescriptionsItem>
          <NDescriptionsItem label="超时检查">
            {{ schedulerStatus.stats?.timeout_checks || 0 }} 次
          </NDescriptionsItem>
          <NDescriptionsItem label="规则刷新">
            {{ schedulerStatus.stats?.rule_refreshes || 0 }} 次
          </NDescriptionsItem>
          <NDescriptionsItem label="数据清理">
            {{ schedulerStatus.stats?.cleanup_runs || 0 }} 次
          </NDescriptionsItem>
        </NDescriptions>

        <div v-if="schedulerStatus.jobs?.length" class="mt-15">
          <div class="text-sm mb-10">定时任务:</div>
          <NDataTable
            :columns="jobColumns"
            :data="schedulerStatus.jobs"
            :pagination="false"
            size="small"
            :bordered="false"
          />
        </div>
      </NCard>

      <!-- 报警统计 -->
      <NCard title="报警统计（最近7天）" class="mb-15" size="small">
        <div class="grid grid-cols-2 gap-15">
          <div>
            <div class="text-sm mb-10">按级别统计:</div>
            <NDataTable
              :columns="levelStatsColumns"
              :data="levelStatsData"
              :pagination="false"
              size="small"
              :bordered="false"
            />
          </div>
          <div>
            <div class="text-sm mb-10">按状态统计:</div>
            <NDataTable
              :columns="statusStatsColumns"
              :data="statusStatsData"
              :pagination="false"
              size="small"
              :bordered="false"
            />
          </div>
        </div>

        <NDivider />

        <NDescriptions :column="2" bordered size="small">
          <NDescriptionsItem label="平均响应时间">
            {{ formatDuration(alarmStats.avg_response_time_seconds) }}
          </NDescriptionsItem>
          <NDescriptionsItem label="平均解决时间">
            {{ formatDuration(alarmStats.avg_resolution_time_seconds) }}
          </NDescriptionsItem>
        </NDescriptions>
      </NCard>

      <!-- 最近报警 -->
      <NCard title="最近活跃报警" size="small">
        <NDataTable
          :columns="recentAlarmColumns"
          :data="recentAlarms"
          :pagination="false"
          size="small"
          :bordered="false"
        />
      </NCard>
    </NSpin>
  </CommonPage>
</template>

<script setup>
import { ref, h, computed, onMounted, onUnmounted } from "vue";
import {
  NCard,
  NButton,
  NTag,
  NDataTable,
  NDescriptions,
  NDescriptionsItem,
  NDivider,
  NSpin,
  useMessage,
} from "naive-ui";
import CommonPage from "@/components/page/CommonPage.vue";
import TheIcon from "@/components/icon/TheIcon.vue";
import { requestV2 } from "@/utils/http/v2-interceptors";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";
import "dayjs/locale/zh-cn";

dayjs.extend(relativeTime);
dayjs.locale("zh-cn");

const message = useMessage();

// 状态数据
const loading = ref(false);
const refreshingRules = ref(false);
const systemStatus = ref("running");
const statistics = ref({
  total_rules: 0,
  enabled_rules: 0,
  active_alarms: 0,
  pending_alarms: 0,
});
const engineStatus = ref({
  status: "running",
  cache_info: {},
  active_alarms_count: 0,
  maintenance_devices_count: 0,
  trigger_counts: 0,
});
const schedulerStatus = ref({
  running: false,
  start_time: null,
  uptime_seconds: 0,
  jobs: [],
  stats: {},
});
const alarmStats = ref({
  avg_response_time_seconds: 0,
  avg_resolution_time_seconds: 0,
  level_stats: {},
  status_stats: {},
});
const recentAlarms = ref([]);

// 自动刷新定时器
let refreshTimer = null;

// 表格列定义
const jobColumns = [
  { title: "任务名称", key: "name" },
  { title: "任务ID", key: "id" },
  {
    title: "下次运行",
    key: "next_run",
    render: (row) => formatTime(row.next_run),
  },
];

const levelStatsColumns = [
  {
    title: "级别",
    key: "level",
    render: (row) => {
      const typeMap = {
        info: "default",
        warning: "warning",
        critical: "error",
        emergency: "error",
      };
      const labelMap = {
        info: "信息",
        warning: "警告",
        critical: "严重",
        emergency: "紧急",
      };
      return h(NTag, { type: typeMap[row.level], size: "small" }, () => labelMap[row.level]);
    },
  },
  { title: "数量", key: "count" },
];

const statusStatsColumns = [
  {
    title: "状态",
    key: "status",
    render: (row) => {
      const typeMap = {
        active: "error",
        acknowledged: "warning",
        resolved: "success",
      };
      const labelMap = {
        active: "活跃",
        acknowledged: "已确认",
        resolved: "已解决",
      };
      return h(NTag, { type: typeMap[row.status], size: "small" }, () => labelMap[row.status]);
    },
  },
  { title: "数量", key: "count" },
];

const recentAlarmColumns = [
  { title: "ID", key: "id", width: 60 },
  { title: "标题", key: "alarm_title", ellipsis: { tooltip: true } },
  {
    title: "级别",
    key: "alarm_level",
    width: 80,
    render: (row) => {
      const typeMap = {
        info: "default",
        warning: "warning",
        critical: "error",
        emergency: "error",
      };
      const labelMap = {
        info: "信息",
        warning: "警告",
        critical: "严重",
        emergency: "紧急",
      };
      return h(NTag, { type: typeMap[row.alarm_level], size: "small" }, () => labelMap[row.alarm_level]);
    },
  },
  { title: "设备", key: "device_code", width: 150 },
  {
    title: "触发时间",
    key: "triggered_at",
    width: 180,
    render: (row) => formatTime(row.triggered_at),
  },
];

// 计算属性
const levelStatsData = computed(() => {
  const stats = alarmStats.value.level_stats || {};
  return Object.entries(stats).map(([level, count]) => ({
    level,
    count,
  }));
});

const statusStatsData = computed(() => {
  const stats = alarmStats.value.status_stats || {};
  return Object.entries(stats).map(([status, count]) => ({
    status,
    count,
  }));
});

// 方法
const loadData = async () => {
  loading.value = true;
  try {
    // 获取系统整体状态
    const statusRes = await requestV2.get("/alarm-monitoring/status");
    if (statusRes.success && statusRes.data) {
      systemStatus.value = statusRes.data.system_status;
      statistics.value = statusRes.data.statistics;
      engineStatus.value = statusRes.data.engine;
      schedulerStatus.value = statusRes.data.scheduler;
      recentAlarms.value = statusRes.data.recent_alarms || [];
    }

    // 获取报警统计
    const statsRes = await requestV2.get("/alarm-monitoring/statistics", {
      params: { days: 7 },
    });
    if (statsRes.success && statsRes.data) {
      alarmStats.value = statsRes.data;
    }
  } catch (error) {
    console.error("加载监控数据失败:", error);
    message.error("加载监控数据失败");
  } finally {
    loading.value = false;
  }
};

const refreshData = () => {
  loadData();
};

const refreshRules = async () => {
  refreshingRules.value = true;
  try {
    const res = await requestV2.post("/alarm-monitoring/engine/refresh");
    if (res.success) {
      message.success("规则缓存已刷新");
      await loadData();
    }
  } catch (error) {
    console.error("刷新规则缓存失败:", error);
    message.error("刷新规则缓存失败");
  } finally {
    refreshingRules.value = false;
  }
};

const formatTime = (time) => {
  if (!time) return "-";
  return dayjs(time).format("YYYY-MM-DD HH:mm:ss");
};

const formatDuration = (seconds) => {
  if (!seconds || seconds === 0) return "-";
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;
  
  if (hours > 0) {
    return `${hours}小时${minutes}分钟`;
  } else if (minutes > 0) {
    return `${minutes}分钟${secs}秒`;
  } else {
    return `${secs}秒`;
  }
};

// 生命周期
onMounted(() => {
  loadData();
  
  // 每30秒自动刷新
  refreshTimer = setInterval(() => {
    loadData();
  }, 30000);
});

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer);
  }
});
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
  padding: 15px;
  background: var(--n-color);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 15px;
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: 12px;
  color: var(--n-text-color-3);
  margin-bottom: 5px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: var(--n-text-color-1);
}
</style>

