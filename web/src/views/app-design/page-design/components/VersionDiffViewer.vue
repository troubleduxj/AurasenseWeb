<template>
  <n-modal v-model:show="visible" preset="card" title="版本对比" style="width: 900px; max-width: 90vw;">
    <template #header-extra>
      <div class="version-selector">
        <n-select
          v-model:value="fromVersion"
          :options="versionOptions"
          placeholder="选择源版本"
          size="small"
          style="width: 150px"
          @update:value="loadDiff"
        />
        <n-icon :component="ArrowForwardIcon" class="mx-2" />
        <n-select
          v-model:value="toVersion"
          :options="versionOptions"
          placeholder="选择目标版本"
          size="small"
          style="width: 150px"
          @update:value="loadDiff"
        />
      </div>
    </template>

    <n-spin :show="loading">
      <div v-if="diffData" class="diff-container">
        <!-- 差异摘要 -->
        <n-alert type="info" :bordered="false" class="mb-4">
          <template #icon>
            <n-icon :component="InformationCircleIcon" />
          </template>
          {{ diffData.diff_summary }}
        </n-alert>

        <!-- 差异详情 -->
        <div class="diff-content">
          <n-tabs type="line" animated>
            <n-tab-pane name="visual" tab="可视化对比">
              <div class="visual-diff">
                <div class="diff-panel">
                  <div class="panel-header">
                    <span>版本 {{ fromVersion }}</span>
                    <n-tag size="tiny" type="error">旧版本</n-tag>
                  </div>
                  <div class="panel-content">
                    <pre>{{ formatJson(diffData.from_snapshot) }}</pre>
                  </div>
                </div>
                <div class="diff-panel">
                  <div class="panel-header">
                    <span>版本 {{ toVersion }}</span>
                    <n-tag size="tiny" type="success">新版本</n-tag>
                  </div>
                  <div class="panel-content">
                    <pre>{{ formatJson(diffData.to_snapshot) }}</pre>
                  </div>
                </div>
              </div>
            </n-tab-pane>

            <n-tab-pane name="changes" tab="变更列表">
              <n-data-table
                :columns="diffColumns"
                :data="diffData.diff_items"
                :bordered="false"
                :single-line="false"
                size="small"
                max-height="400"
              />
            </n-tab-pane>
          </n-tabs>
        </div>
      </div>

      <n-empty v-else-if="!loading" description="请选择要对比的版本" />
    </n-spin>

    <template #footer>
      <div class="flex justify-between">
        <n-button @click="visible = false">关闭</n-button>
        <n-button 
          type="warning" 
          :disabled="!fromVersion || fromVersion === currentVersion"
          @click="handleRollback"
        >
          回滚到版本 {{ fromVersion }}
        </n-button>
      </div>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, computed, h } from 'vue'
import {
  NModal, NSelect, NIcon, NSpin, NAlert, NTabs, NTabPane,
  NDataTable, NTag, NButton, NEmpty, useMessage
} from 'naive-ui'
import { ArrowForward as ArrowForwardIcon, InformationCircle as InformationCircleIcon } from '@vicons/ionicons5'
import { compareVersions, getVersionList } from '@/api/v2/page-version'

interface Props {
  pageId: number
  currentVersion: number
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'rollback', version: number): void
}>()

const message = useMessage()

const visible = ref(false)
const loading = ref(false)
const versions = ref<any[]>([])
const fromVersion = ref<number | null>(null)
const toVersion = ref<number | null>(null)
const diffData = ref<any>(null)

const versionOptions = computed(() => {
  return versions.value.map(v => ({
    label: v.version_name || `版本 ${v.version}`,
    value: v.version
  }))
})

const diffColumns = [
  {
    title: '路径',
    key: 'path',
    width: 200,
    ellipsis: { tooltip: true }
  },
  {
    title: '类型',
    key: 'type',
    width: 80,
    render: (row: any) => {
      const typeMap: Record<string, { text: string; type: string }> = {
        added: { text: '新增', type: 'success' },
        removed: { text: '删除', type: 'error' },
        changed: { text: '修改', type: 'warning' }
      }
      const config = typeMap[row.type] || { text: row.type, type: 'default' }
      return h(NTag, { size: 'tiny', type: config.type as any }, () => config.text)
    }
  },
  {
    title: '旧值',
    key: 'old_value',
    ellipsis: { tooltip: true },
    render: (row: any) => row.old_value || '-'
  },
  {
    title: '新值',
    key: 'new_value',
    ellipsis: { tooltip: true },
    render: (row: any) => row.new_value || '-'
  }
]

async function open(from?: number, to?: number) {
  visible.value = true
  fromVersion.value = from || null
  toVersion.value = to || props.currentVersion
  diffData.value = null
  
  await loadVersions()
  
  if (fromVersion.value && toVersion.value) {
    await loadDiff()
  }
}

function close() {
  visible.value = false
}

async function loadVersions() {
  try {
    const res = await getVersionList(props.pageId, { limit: 50 })
    versions.value = res.data || res
  } catch (err) {
    console.error('加载版本列表失败:', err)
  }
}

async function loadDiff() {
  if (!fromVersion.value || !toVersion.value) return
  if (fromVersion.value === toVersion.value) {
    message.warning('请选择不同的版本进行对比')
    return
  }
  
  loading.value = true
  try {
    const res = await compareVersions(props.pageId, fromVersion.value, toVersion.value)
    diffData.value = res.data || res
  } catch (err) {
    console.error('加载版本差异失败:', err)
    message.error('加载版本差异失败')
  } finally {
    loading.value = false
  }
}

function formatJson(obj: any) {
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}

function handleRollback() {
  if (fromVersion.value) {
    emit('rollback', fromVersion.value)
    visible.value = false
  }
}

defineExpose({
  open,
  close
})
</script>

<style scoped>
.version-selector {
  display: flex;
  align-items: center;
}

.diff-container {
  min-height: 300px;
}

.visual-diff {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.diff-panel {
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  overflow: hidden;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f5f5;
  border-bottom: 1px solid #e0e0e0;
  font-weight: 500;
}

.panel-content {
  padding: 12px;
  max-height: 400px;
  overflow: auto;
  background: #fafafa;
}

.panel-content pre {
  margin: 0;
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
