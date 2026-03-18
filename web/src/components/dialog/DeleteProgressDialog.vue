<template>
  <n-modal
    v-model:show="visible"
    preset="card"
    :title="title"
    :closable="!deleting"
    :mask-closable="false"
    :close-on-esc="false"
    style="width: 500px"
  >
    <div class="delete-progress-content">
      <!-- 确认阶段 -->
      <div v-if="!deleting && !completed" class="confirm-stage">
        <div class="warning-icon">
          <TheIcon icon="material-symbols:warning" :size="48" />
        </div>
        <div class="warning-message">
          <p v-html="message"></p>
        </div>
      </div>

      <!-- 删除进度阶段 -->
      <div v-if="deleting" class="progress-stage">
        <div class="progress-header">
          <TheIcon
            icon="material-symbols:delete-outline"
            :size="32"
            class="progress-icon"
          />
          <h3>正在删除...</h3>
        </div>

        <div class="progress-info">
          <div class="progress-stats">
            <span class="stat-item">
              <span class="stat-label">总数：</span>
              <span class="stat-value">{{ totalCount }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">已完成：</span>
              <span class="stat-value success">{{ completedCount }}</span>
            </span>
            <span class="stat-item">
              <span class="stat-label">失败：</span>
              <span class="stat-value error">{{ failedCount }}</span>
            </span>
          </div>

          <n-progress
            type="line"
            :percentage="progressPercentage"
            :status="progressStatus"
            :show-indicator="true"
            :height="24"
            :border-radius="12"
          >
            <template #default="{ percentage }">
              <span class="progress-text">{{ percentage }}%</span>
            </template>
          </n-progress>

          <div v-if="currentItem" class="current-item">
            <span class="current-label">当前：</span>
            <span class="current-value">{{ currentItem }}</span>
          </div>

          <div v-if="estimatedTime > 0" class="estimated-time">
            <TheIcon icon="material-symbols:schedule" :size="16" />
            <span>预计剩余时间：{{ formatTime(estimatedTime) }}</span>
          </div>
        </div>
      </div>

      <!-- 完成阶段 -->
      <div v-if="completed" class="complete-stage">
        <div class="result-icon" :class="hasErrors ? 'error' : 'success'">
          <TheIcon
            :icon="
              hasErrors
                ? 'material-symbols:error-outline'
                : 'material-symbols:check-circle-outline'
            "
            :size="48"
          />
        </div>
        <div class="result-message">
          <h3>{{ hasErrors ? '删除完成（部分失败）' : '删除完成' }}</h3>
          <p>
            成功删除 {{ completedCount }} 项
            <span v-if="failedCount > 0">，失败 {{ failedCount }} 项</span>
          </p>
        </div>
        <div v-if="errors.length > 0" class="error-list">
          <n-collapse>
            <n-collapse-item title="查看失败详情" name="errors">
              <div class="error-item" v-for="(error, index) in errors" :key="index">
                <span class="error-name">{{ error.name }}</span>
                <span class="error-reason">{{ error.reason }}</span>
              </div>
            </n-collapse-item>
          </n-collapse>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="dialog-footer">
        <n-button
          v-if="!deleting && !completed"
          @click="handleCancel"
        >
          取消
        </n-button>
        <n-button
          v-if="!deleting && !completed"
          type="error"
          @click="handleConfirm"
        >
          确认删除
        </n-button>
        <n-button
          v-if="completed"
          type="primary"
          @click="handleClose"
        >
          关闭
        </n-button>
      </div>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import { NModal, NProgress, NButton, NCollapse, NCollapseItem } from 'naive-ui';
import TheIcon from '@/components/icon/TheIcon.vue';

interface DeleteProgressProps {
  visible: boolean;
  title?: string;
  message?: string;
  totalCount?: number;
}

interface DeleteError {
  name: string;
  reason: string;
}

const props = withDefaults(defineProps<DeleteProgressProps>(), {
  title: '删除确认',
  message: '确定要删除吗？',
  totalCount: 0,
});

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'confirm'): void;
  (e: 'cancel'): void;
  (e: 'complete'): void;
}>();

const visible = computed({
  get: () => props.visible,
  set: (val) => emit('update:visible', val),
});

// 删除状态
const deleting = ref(false);
const completed = ref(false);
const completedCount = ref(0);
const failedCount = ref(0);
const currentItem = ref('');
const errors = ref<DeleteError[]>([]);

// 时间估算
const startTime = ref(0);
const estimatedTime = ref(0);

// 进度计算
const progressPercentage = computed(() => {
  if (props.totalCount === 0) return 0;
  return Math.round(((completedCount.value + failedCount.value) / props.totalCount) * 100);
});

const progressStatus = computed(() => {
  if (failedCount.value > 0) return 'warning';
  if (completed.value) return 'success';
  return 'default';
});

const hasErrors = computed(() => errors.value.length > 0);

// 格式化时间
function formatTime(seconds: number): string {
  if (seconds < 60) {
    return `${Math.ceil(seconds)} 秒`;
  }
  const minutes = Math.floor(seconds / 60);
  const secs = Math.ceil(seconds % 60);
  return `${minutes} 分 ${secs} 秒`;
}

// 更新进度
function updateProgress(current: number, total: number, itemName?: string) {
  completedCount.value = current;
  if (itemName) {
    currentItem.value = itemName;
  }

  // 估算剩余时间
  if (current > 0) {
    const elapsed = (Date.now() - startTime.value) / 1000;
    const avgTime = elapsed / current;
    const remaining = total - current - failedCount.value;
    estimatedTime.value = avgTime * remaining;
  }
}

// 添加错误
function addError(name: string, reason: string) {
  failedCount.value++;
  errors.value.push({ name, reason });
}

// 开始删除
function startDelete() {
  deleting.value = true;
  completed.value = false;
  completedCount.value = 0;
  failedCount.value = 0;
  currentItem.value = '';
  errors.value = [];
  startTime.value = Date.now();
  estimatedTime.value = 0;
}

// 完成删除
function finishDelete() {
  deleting.value = false;
  completed.value = true;
  estimatedTime.value = 0;
  emit('complete');
}

// 重置状态
function reset() {
  deleting.value = false;
  completed.value = false;
  completedCount.value = 0;
  failedCount.value = 0;
  currentItem.value = '';
  errors.value = [];
  estimatedTime.value = 0;
}

// 事件处理
function handleConfirm() {
  emit('confirm');
}

function handleCancel() {
  visible.value = false;
  emit('cancel');
}

function handleClose() {
  visible.value = false;
  reset();
}

// 监听visible变化，重置状态
watch(visible, (newVal) => {
  if (!newVal) {
    setTimeout(reset, 300); // 延迟重置，等待动画完成
  }
});

// 暴露方法给父组件
defineExpose({
  startDelete,
  updateProgress,
  addError,
  finishDelete,
  reset,
});
</script>

<style scoped>
.delete-progress-content {
  min-height: 200px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

/* 确认阶段 */
.confirm-stage {
  text-align: center;
  padding: 20px 0;
}

.warning-icon {
  color: #f59e0b;
  margin-bottom: 16px;
}

.warning-message {
  font-size: 14px;
  color: #4b5563;
  line-height: 1.6;
}

.warning-message p {
  margin: 0;
  white-space: pre-line;
}

/* 进度阶段 */
.progress-stage {
  padding: 20px 0;
}

.progress-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
  justify-content: center;
}

.progress-icon {
  color: #ef4444;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.progress-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.progress-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.progress-stats {
  display: flex;
  justify-content: space-around;
  padding: 12px;
  background: #f9fafb;
  border-radius: 8px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: #6b7280;
}

.stat-value {
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
}

.stat-value.success {
  color: #10b981;
}

.stat-value.error {
  color: #ef4444;
}

.progress-text {
  font-size: 12px;
  font-weight: 600;
  color: white;
}

.current-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #eff6ff;
  border-radius: 6px;
  font-size: 13px;
}

.current-label {
  color: #6b7280;
  font-weight: 500;
}

.current-value {
  color: #1f2937;
  font-weight: 600;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.estimated-time {
  display: flex;
  align-items: center;
  gap: 6px;
  justify-content: center;
  font-size: 13px;
  color: #6b7280;
}

/* 完成阶段 */
.complete-stage {
  text-align: center;
  padding: 20px 0;
}

.result-icon {
  margin-bottom: 16px;
}

.result-icon.success {
  color: #10b981;
}

.result-icon.error {
  color: #f59e0b;
}

.result-message h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  font-weight: 600;
  color: #1f2937;
}

.result-message p {
  margin: 0;
  font-size: 14px;
  color: #6b7280;
}

.error-list {
  margin-top: 16px;
  text-align: left;
}

.error-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px 0;
  border-bottom: 1px solid #f3f4f6;
}

.error-item:last-child {
  border-bottom: none;
}

.error-name {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.error-reason {
  font-size: 12px;
  color: #ef4444;
}

/* 底部按钮 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>

