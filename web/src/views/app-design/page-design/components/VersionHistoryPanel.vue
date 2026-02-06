<template>
  <n-drawer v-model:show="visible" :width="400" placement="right" :mask-closable="true">
    <n-drawer-content title="版本历史" closable>
      <template #header-extra>
        <n-button size="small" type="primary" @click="handleCreateVersion">
          <template #icon><n-icon :component="AddIcon" /></template>
          保存版本
        </n-button>
      </template>

      <!-- 版本列表 -->
      <div class="version-list">
        <n-spin :show="loading">
          <n-empty v-if="!loading && versions.length === 0" description="暂无版本记录" />
          
          <n-timeline v-else>
            <n-timeline-item
              v-for="version in versions"
              :key="version.id"
              :type="getVersionType(version)"
              :title="version.version_name || `版本 ${version.version}`"
              :time="formatTime(version.created_at)"
            >
              <template #icon>
                <n-icon v-if="version.is_published" :component="CheckmarkCircleIcon" />
                <n-icon v-else-if="version.is_auto_save" :component="TimeIcon" />
              </template>
              
              <div class="version-item">
                <div class="version-meta">
                  <n-tag v-if="version.version_tag" size="tiny" type="info">
                    {{ version.version_tag }}
                  </n-tag>
                  <n-tag v-if="version.is_published" size="tiny" type="success">已发布</n-tag>
                  <n-tag v-if="version.is_auto_save" size="tiny" type="warning">自动保存</n-tag>
                  <n-tag v-if="version.version === currentVersion" size="tiny" type="primary">当前</n-tag>
                </div>
                
                <p v-if="version.description" class="version-desc">{{ version.description }}</p>
                
                <div class="version-changes" v-if="version.change_summary?.length">
                  <span v-for="(change, idx) in version.change_summary" :key="idx" class="change-item">
                    {{ change }}
                  </span>
                </div>
                
                <div class="version-actions">
                  <n-button text size="tiny" @click="handlePreview(version)">
                    <template #icon><n-icon :component="EyeIcon" /></template>
                    预览
                  </n-button>
                  <n-button 
                    text 
                    size="tiny" 
                    @click="handleCompare(version)"
                    :disabled="version.version === currentVersion"
                  >
                    <template #icon><n-icon :component="GitCompareIcon" /></template>
                    对比
                  </n-button>
                  <n-button 
                    text 
                    size="tiny" 
                    type="warning"
                    @click="handleRollback(version)"
                    :disabled="version.version === currentVersion"
                  >
                    <template #icon><n-icon :component="RefreshIcon" /></template>
                    回滚
                  </n-button>
                </div>
              </div>
            </n-timeline-item>
          </n-timeline>
        </n-spin>
      </div>

      <!-- 创建版本对话框 -->
      <n-modal v-model:show="showCreateModal" preset="dialog" title="保存新版本">
        <n-form ref="formRef" :model="createForm" :rules="formRules" label-placement="left" label-width="80">
          <n-form-item label="版本名称" path="versionName">
            <n-input v-model:value="createForm.versionName" placeholder="输入版本名称" />
          </n-form-item>
          <n-form-item label="版本标签" path="versionTag">
            <n-input v-model:value="createForm.versionTag" placeholder="如 v1.0.0（可选）" />
          </n-form-item>
          <n-form-item label="版本描述" path="description">
            <n-input 
              v-model:value="createForm.description" 
              type="textarea" 
              placeholder="描述本次变更内容（可选）"
              :rows="3"
            />
          </n-form-item>
        </n-form>
        <template #action>
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button type="primary" :loading="creating" @click="confirmCreateVersion">保存</n-button>
        </template>
      </n-modal>

      <!-- 回滚确认对话框 -->
      <n-modal v-model:show="showRollbackModal" preset="dialog" title="确认回滚" type="warning">
        <p>确定要回滚到 <strong>{{ rollbackTarget?.version_name || `版本 ${rollbackTarget?.version}` }}</strong> 吗？</p>
        <p class="text-gray-500 text-sm">回滚前会自动创建当前版本的备份。</p>
        <n-form-item label="回滚说明">
          <n-input 
            v-model:value="rollbackDescription" 
            type="textarea" 
            placeholder="说明回滚原因（可选）"
            :rows="2"
          />
        </n-form-item>
        <template #action>
          <n-button @click="showRollbackModal = false">取消</n-button>
          <n-button type="warning" :loading="rolling" @click="confirmRollback">确认回滚</n-button>
        </template>
      </n-modal>
    </n-drawer-content>
  </n-drawer>
</template>

<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { 
  NDrawer, NDrawerContent, NButton, NIcon, NTimeline, NTimelineItem,
  NTag, NEmpty, NSpin, NModal, NForm, NFormItem, NInput, useMessage
} from 'naive-ui'
import {
  Add as AddIcon,
  Eye as EyeIcon,
  GitCompare as GitCompareIcon,
  Refresh as RefreshIcon,
  CheckmarkCircle as CheckmarkCircleIcon,
  Time as TimeIcon
} from '@vicons/ionicons5'
import { 
  getVersionList, 
  createVersion, 
  rollbackVersion 
} from '@/api/v2/page-version'
import { formatDateTime } from '@/utils/date'

interface Props {
  pageId: number
  currentVersion: number
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'preview', version: any): void
  (e: 'compare', version: any): void
  (e: 'rollback', version: any): void
  (e: 'refresh'): void
}>()

const message = useMessage()

const visible = ref(false)
const loading = ref(false)
const versions = ref<any[]>([])

// 创建版本
const showCreateModal = ref(false)
const creating = ref(false)
const formRef = ref()
const createForm = ref({
  versionName: '',
  versionTag: '',
  description: ''
})
const formRules = {
  versionName: { required: true, message: '请输入版本名称', trigger: 'blur' }
}

// 回滚
const showRollbackModal = ref(false)
const rolling = ref(false)
const rollbackTarget = ref<any>(null)
const rollbackDescription = ref('')

function open() {
  visible.value = true
  loadVersions()
}

function close() {
  visible.value = false
}

async function loadVersions() {
  if (!props.pageId) return
  
  loading.value = true
  try {
    const res = await getVersionList(props.pageId, { includeAutoSave: true })
    versions.value = res.data || res
  } catch (err) {
    console.error('加载版本历史失败:', err)
    message.error('加载版本历史失败')
  } finally {
    loading.value = false
  }
}

function getVersionType(version: any) {
  if (version.is_published) return 'success'
  if (version.is_auto_save) return 'warning'
  if (version.version === props.currentVersion) return 'info'
  return 'default'
}

function formatTime(time: string) {
  return formatDateTime(time)
}

function handleCreateVersion() {
  createForm.value = {
    versionName: `版本 ${(versions.value[0]?.version || 0) + 1}`,
    versionTag: '',
    description: ''
  }
  showCreateModal.value = true
}

async function confirmCreateVersion() {
  try {
    await formRef.value?.validate()
  } catch {
    return
  }
  
  creating.value = true
  try {
    await createVersion(props.pageId, createForm.value)
    message.success('版本保存成功')
    showCreateModal.value = false
    loadVersions()
    emit('refresh')
  } catch (err) {
    console.error('保存版本失败:', err)
    message.error('保存版本失败')
  } finally {
    creating.value = false
  }
}

function handlePreview(version: any) {
  emit('preview', version)
}

function handleCompare(version: any) {
  emit('compare', version)
}

function handleRollback(version: any) {
  rollbackTarget.value = version
  rollbackDescription.value = ''
  showRollbackModal.value = true
}

async function confirmRollback() {
  if (!rollbackTarget.value) return
  
  rolling.value = true
  try {
    await rollbackVersion(props.pageId, {
      targetVersion: rollbackTarget.value.version,
      createBackup: true,
      description: rollbackDescription.value
    })
    message.success('回滚成功')
    showRollbackModal.value = false
    loadVersions()
    emit('rollback', rollbackTarget.value)
    emit('refresh')
  } catch (err) {
    console.error('回滚失败:', err)
    message.error('回滚失败')
  } finally {
    rolling.value = false
  }
}

watch(() => props.pageId, () => {
  if (visible.value) {
    loadVersions()
  }
})

defineExpose({
  open,
  close,
  refresh: loadVersions
})
</script>

<style scoped>
.version-list {
  padding: 8px 0;
}

.version-item {
  padding: 8px 0;
}

.version-meta {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  margin-bottom: 4px;
}

.version-desc {
  color: #666;
  font-size: 12px;
  margin: 4px 0;
}

.version-changes {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin: 4px 0;
}

.change-item {
  font-size: 11px;
  color: #999;
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 2px;
}

.version-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
}
</style>
