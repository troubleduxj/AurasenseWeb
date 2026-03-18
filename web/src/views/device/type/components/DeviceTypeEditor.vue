<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import {
  NDrawer,
  NDrawerContent,
  NTabs,
  NTabPane,
  NButton,
  NSpace,
} from 'naive-ui'
import {
  useDeviceTypeEditor,
  generateDisplayOptions,
  type DeviceTypeRecord,
} from '../useDeviceTypeEditor'
import BasicPropertiesTab from './BasicPropertiesTab.vue'
import MetricsDefinitionTab from './MetricsDefinitionTab.vue'
import DisplaySettingsTab from './DisplaySettingsTab.vue'
import EventRulesTab from './EventRulesTab.vue'

interface Props {
  visible: boolean
  mode: 'add' | 'edit'
  deviceType?: DeviceTypeRecord
}

interface Emits {
  (e: 'update:visible', value: boolean): void
  (e: 'saved'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const modeRef = computed(() => props.mode)
const deviceTypeRef = computed(() => props.deviceType)
const activeTab = ref('basic')

const {
  basicForm,
  metricsRows,
  displaySettings,
  saving,
  save,
  datasourceOptions,
  stableOptions,
  loadDatasources,
  loadStables,
  addMetricRow,
  removeMetricRow,
  importFromTDengine,
} = useDeviceTypeEditor({
  mode: modeRef,
  deviceType: deviceTypeRef,
})

// Generate display options from metricsRows
const displayOptions = computed(() => generateDisplayOptions(metricsRows.value))

// Has stable configured (for MetricsDefinitionTab)
const hasStable = computed(() => !!basicForm.value.tdengine_stable_name)

// Load datasources on mount and when drawer becomes visible
onMounted(() => {
  loadDatasources()
})

watch(
  () => props.visible,
  (val) => {
    if (val) {
      activeTab.value = 'basic'
      loadDatasources()
    }
  }
)

// On datasource change, reload stables
function handleDatasourceChange(code: string) {
  loadStables(code)
}

function handleClose() {
  emit('update:visible', false)
}

async function handleSave() {
  const success = await save()
  if (success) {
    emit('update:visible', false)
    emit('saved')
  }
  // On failure, drawer stays open (requirement 6.4)
}
</script>

<template>
  <NDrawer
    :show="visible"
    :width="720"
    placement="right"
    @update:show="(val: boolean) => emit('update:visible', val)"
  >
    <NDrawerContent
      title="编辑分类 / Category Metadata"
      closable
      @close="handleClose"
    >
      <NTabs v-model:value="activeTab" type="line" animated>
        <NTabPane name="basic" tab="基本属性">
          <BasicPropertiesTab
            v-model:basic-form="basicForm"
            :mode="mode"
            :datasource-options="datasourceOptions"
            :stable-options="stableOptions"
            @datasource-change="handleDatasourceChange"
          />
        </NTabPane>

        <NTabPane name="metrics" tab="指标定义">
          <MetricsDefinitionTab
            :metrics-rows="metricsRows"
            :has-stable="hasStable"
            @update:metrics-rows="metricsRows = $event"
            @add-row="addMetricRow"
            @remove-row="removeMetricRow"
            @import-from-t-dengine="importFromTDengine"
          />
        </NTabPane>

        <NTabPane name="display" tab="显示设置">
          <DisplaySettingsTab
            :display-settings="displaySettings"
            :display-options="displayOptions"
            @update:display-settings="displaySettings = $event"
          />
        </NTabPane>

        <NTabPane name="events" tab="事件规则">
          <EventRulesTab />
        </NTabPane>
      </NTabs>

      <template #footer>
        <NSpace justify="end">
          <NButton @click="handleClose">取消</NButton>
          <NButton type="primary" :loading="saving" @click="handleSave">
            保存
          </NButton>
        </NSpace>
      </template>
    </NDrawerContent>
  </NDrawer>
</template>
