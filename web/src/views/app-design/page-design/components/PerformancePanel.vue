<template>
  <n-drawer v-model:show="visible" :width="360" placement="right">
    <n-drawer-content title="性能监控" closable>
      <div class="performance-panel">
        <!-- 监控开关 -->
        <div class="monitor-control">
          <n-switch v-model:value="isMonitoring" @update:value="toggleMonitoring">
            <template #checked>监控中</template>
            <template #unchecked>已停止</template>
          </n-switch>
          <n-button size="small" @click="resetStats" :disabled="!isMonitoring">
            重置统计
          </n-button>
        </div>

        <!-- 实时指标 -->
        <n-card title="实时指标" size="small" class="metrics-card">
          <div class="metrics-grid">
            <div class="metric-item">
              <div class="metric-label">FPS</div>
              <div class="metric-value" :style="{ color: performanceLevelColor }">
                {{ metrics.fps }}
              </div>
              <div class="metric-badge" :style="{ backgroundColor: performanceLevelColor }">
                {{ performanceLevelText }}
              </div>
            </div>
            <div class="metric-item">
              <div class="metric-label">帧时间</div>
              <div class="metric-value">{{ metrics.frameTime.toFixed(1) }}ms</div>
            </div>
            <div class="metric-item">
              <div class="metric-label">渲染次数</div>
              <div class="metric-value">{{ metrics.renderCount }}</div>
            </div>
            <div class="metric-item">
              <div class="metric-label">组件数量</div>
              <div class="metric-value">{{ metrics.componentCount }}</div>
            </div>
          </div>
        </n-card>

        <!-- 内存使用 -->
        <n-card title="内存使用" size="small" class="metrics-card" v-if="metrics.memory">
          <div class="memory-info">
            <n-progress
              type="line"
              :percentage="metrics.memory.usedPercent"
              :status="memoryStatus"
              :show-indicator="false"
            />
            <div class="memory-details">
              <span>已用: {{ formatBytes(metrics.memory.usedJSHeapSize) }}</span>
              <span>总计: {{ formatBytes(metrics.memory.totalJSHeapSize) }}</span>
              <span>限制: {{ formatBytes(metrics.memory.jsHeapSizeLimit) }}</span>
            </div>
          </div>
        </n-card>
        <n-card title="内存使用" size="small" class="metrics-card" v-else>
          <n-empty description="当前浏览器不支持内存监控" size="small" />
        </n-card>

        <!-- FPS 图表 -->
        <n-card title="FPS 历史" size="small" class="metrics-card">
          <div class="fps-chart">
            <svg viewBox="0 0 200 60" class="chart-svg">
              <polyline
                :points="fpsChartPoints"
                fill="none"
                stroke="#18a058"
                stroke-width="1.5"
              />
              <line x1="0" y1="30" x2="200" y2="30" stroke="#e0e0e0" stroke-dasharray="2" />
            </svg>
            <div class="chart-labels">
              <span>60</span>
              <span>30</span>
              <span>0</span>
            </div>
          </div>
        </n-card>

        <!-- 虚拟渲染统计 -->
        <n-card title="虚拟渲染" size="small" class="metrics-card" v-if="renderStats">
          <div class="render-stats">
            <div class="stat-row">
              <span>总组件数</span>
              <span>{{ renderStats.total }}</span>
            </div>
            <div class="stat-row">
              <span>可见组件</span>
              <span class="highlight">{{ renderStats.visible }}</span>
            </div>
            <div class="stat-row">
              <span>已裁剪</span>
              <span>{{ renderStats.culled }}</span>
            </div>
            <div class="stat-row">
              <span>已缓存</span>
              <span>{{ renderStats.cached }}</span>
            </div>
            <n-progress
              type="line"
              :percentage="renderEfficiency"
              status="success"
              :show-indicator="true"
            >
              <template #default>
                渲染效率 {{ renderEfficiency.toFixed(0) }}%
              </template>
            </n-progress>
          </div>
        </n-card>

        <!-- 生成报告 -->
        <n-button type="primary" block @click="showReport" :disabled="!isMonitoring">
          生成性能报告
        </n-button>
      </div>

      <!-- 性能报告弹窗 -->
      <n-modal v-model:show="reportVisible" preset="card" title="性能报告" style="width: 500px">
        <div class="performance-report" v-if="report">
          <n-descriptions :column="2" label-placement="left" bordered size="small">
            <n-descriptions-item label="平均 FPS">{{ report.avgFps }}</n-descriptions-item>
            <n-descriptions-item label="最低 FPS">{{ report.minFps }}</n-descriptions-item>
            <n-descriptions-item label="最高 FPS">{{ report.maxFps }}</n-descriptions-item>
            <n-descriptions-item label="平均帧时间">{{ report.avgFrameTime.toFixed(1) }}ms</n-descriptions-item>
            <n-descriptions-item label="最大帧时间">{{ report.maxFrameTime.toFixed(1) }}ms</n-descriptions-item>
            <n-descriptions-item label="内存趋势">
              <n-tag :type="memoryTrendType">{{ memoryTrendText }}</n-tag>
            </n-descriptions-item>
            <n-descriptions-item label="监控时长" :span="2">
              {{ formatDuration(report.duration) }}
            </n-descriptions-item>
          </n-descriptions>

          <div class="report-section" v-if="report.warnings.length > 0">
            <h4>⚠️ 警告</h4>
            <n-alert v-for="(warning, i) in report.warnings" :key="i" type="warning" :show-icon="false">
              {{ warning }}
            </n-alert>
          </div>

          <div class="report-section" v-if="report.suggestions.length > 0">
            <h4>💡 优化建议</h4>
            <ul class="suggestions-list">
              <li v-for="(suggestion, i) in report.suggestions" :key="i">{{ suggestion }}</li>
            </ul>
          </div>

          <div class="report-section" v-if="report.warnings.length === 0 && report.suggestions.length === 0">
            <n-result status="success" title="性能良好" description="未发现明显的性能问题" />
          </div>
        </div>
      </n-modal>
    </n-drawer-content>
  </n-drawer>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import {
  NDrawer, NDrawerContent, NCard, NSwitch, NButton, NProgress,
  NEmpty, NModal, NDescriptions, NDescriptionsItem, NTag, NAlert, NResult
} from 'naive-ui'
import { usePerformanceMonitor, formatBytes, type PerformanceReport } from '../composables/usePerformanceMonitor'

const props = defineProps<{
  modelValue: boolean
  renderStats?: {
    total: number
    visible: number
    cached: number
    culled: number
  }
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

// 性能监控
const {
  metrics,
  fpsHistory,
  isMonitoring,
  performanceLevel,
  performanceLevelColor,
  startMonitoring,
  stopMonitoring,
  generateReport,
  resetStats
} = usePerformanceMonitor()

// 报告
const reportVisible = ref(false)
const report = ref<PerformanceReport | null>(null)

// 性能等级文本
const performanceLevelText = computed(() => {
  switch (performanceLevel.value) {
    case 'excellent': return '优秀'
    case 'good': return '良好'
    case 'fair': return '一般'
    case 'poor': return '较差'
    default: return '-'
  }
})

// 内存状态
const memoryStatus = computed(() => {
  if (!metrics.memory) return 'default'
  if (metrics.memory.usedPercent > 80) return 'error'
  if (metrics.memory.usedPercent > 60) return 'warning'
  return 'success'
})

// FPS 图表点
const fpsChartPoints = computed(() => {
  const history = fpsHistory.value
  if (history.length === 0) return ''
  
  const width = 200
  const height = 60
  const step = width / Math.max(history.length - 1, 1)
  
  return history.map((fps, i) => {
    const x = i * step
    const y = height - (fps / 60) * height
    return `${x},${Math.max(0, Math.min(height, y))}`
  }).join(' ')
})

// 渲染效率
const renderEfficiency = computed(() => {
  if (!props.renderStats || props.renderStats.total === 0) return 100
  return (props.renderStats.visible / props.renderStats.total) * 100
})

// 内存趋势
const memoryTrendType = computed(() => {
  if (!report.value) return 'default'
  switch (report.value.memoryTrend) {
    case 'increasing': return 'error'
    case 'decreasing': return 'success'
    default: return 'info'
  }
})

const memoryTrendText = computed(() => {
  if (!report.value) return '-'
  switch (report.value.memoryTrend) {
    case 'increasing': return '持续增长'
    case 'decreasing': return '持续下降'
    default: return '稳定'
  }
})

// 切换监控
function toggleMonitoring(value: boolean): void {
  if (value) {
    startMonitoring()
  } else {
    stopMonitoring()
  }
}

// 显示报告
function showReport(): void {
  report.value = generateReport()
  reportVisible.value = true
}

// 格式化时长
function formatDuration(ms: number): string {
  const seconds = Math.floor(ms / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  
  if (hours > 0) {
    return `${hours}小时${minutes % 60}分${seconds % 60}秒`
  }
  if (minutes > 0) {
    return `${minutes}分${seconds % 60}秒`
  }
  return `${seconds}秒`
}

// 打开时自动开始监控
watch(visible, (val) => {
  if (val && !isMonitoring.value) {
    startMonitoring()
  }
})
</script>

<style scoped>
.performance-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.monitor-control {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.metrics-card {
  margin-bottom: 0;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.metric-item {
  text-align: center;
}

.metric-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.metric-value {
  font-size: 24px;
  font-weight: 600;
  font-family: 'Monaco', monospace;
}

.metric-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  color: white;
  margin-top: 4px;
}

.memory-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.memory-details {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
}

.fps-chart {
  position: relative;
  height: 80px;
}

.chart-svg {
  width: 100%;
  height: 60px;
  background: #f5f5f5;
  border-radius: 4px;
}

.chart-labels {
  position: absolute;
  right: 4px;
  top: 0;
  height: 60px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  font-size: 10px;
  color: #999;
}

.render-stats {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}

.stat-row .highlight {
  color: #18a058;
  font-weight: 600;
}

.performance-report {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.report-section h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
}

.report-section .n-alert {
  margin-bottom: 8px;
}

.suggestions-list {
  margin: 0;
  padding-left: 20px;
  font-size: 13px;
  color: #666;
}

.suggestions-list li {
  margin-bottom: 4px;
}
</style>
