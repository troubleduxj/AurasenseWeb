<script setup lang="ts">
import { computed } from 'vue'
import {
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NSwitch,
} from 'naive-ui'
import type { BasicFormData, SelectOption } from '../useDeviceTypeEditor'

interface Props {
  basicForm: BasicFormData
  mode: 'add' | 'edit'
  datasourceOptions: SelectOption[]
  stableOptions: SelectOption[]
}

interface Emits {
  (e: 'update:basicForm', value: BasicFormData): void
  (e: 'datasourceChange', code: string): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

// 使用 v-model 的标准写法
const form = computed({
  get: () => props.basicForm,
  set: (val) => {
    console.log('[BasicPropertiesTab] 更新 basicForm:', val)
    emit('update:basicForm', val)
  },
})

function updateField<K extends keyof BasicFormData>(key: K, value: BasicFormData[K]) {
  const newForm = { ...props.basicForm, [key]: value }
  console.log(`[BasicPropertiesTab] 更新字段 ${String(key)}:`, value)
  console.log('[BasicPropertiesTab] 新的 form 对象:', newForm)
  emit('update:basicForm', newForm)
}

function handleDatasourceChange(value: string | null) {
  console.log('[BasicPropertiesTab] 数据源变更:', value)
  console.log('[BasicPropertiesTab] 变更前 datasource_code:', props.basicForm.datasource_code)
  
  // 一次性更新两个字段，避免状态竞态问题
  const newForm = {
    ...props.basicForm,
    datasource_code: value,
    tdengine_stable_name: null  // 清空超级表选择
  }
  
  console.log('[BasicPropertiesTab] 新的 form 对象:', newForm)
  emit('update:basicForm', newForm)
  
  console.log('[BasicPropertiesTab] 变更后 datasource_code:', value)
  console.log('[BasicPropertiesTab] 触发 datasourceChange 事件')
  
  emit('datasourceChange', value ?? '')
}
</script>

<template>
  <NForm
    label-placement="left"
    label-align="left"
    :label-width="120"
    :model="form"
  >
    <NFormItem
      label="类型编码"
      path="type_code"
      :rule="{ required: true, message: '请输入类型编码', trigger: ['input', 'blur'] }"
    >
      <NInput
        :value="form.type_code"
        placeholder="请输入类型编码"
        :disabled="mode === 'edit'"
        @update:value="(v: string) => updateField('type_code', v)"
      />
    </NFormItem>

    <NFormItem
      label="类型名称"
      path="type_name"
      :rule="{ required: true, message: '请输入类型名称', trigger: ['input', 'blur'] }"
    >
      <NInput
        :value="form.type_name"
        placeholder="请输入类型名称"
        @update:value="(v: string) => updateField('type_name', v)"
      />
    </NFormItem>

    <NFormItem label="设备型号" path="device_model">
      <NInput
        :value="form.device_model ?? ''"
        placeholder="请输入设备型号"
        @update:value="(v: string) => updateField('device_model', v || null)"
      />
    </NFormItem>

    <NFormItem label="TDengine数据源" path="datasource_code">
      <NSelect
        :value="form.datasource_code"
        placeholder="请选择TDengine数据源"
        :options="(datasourceOptions as any)"
        clearable
        filterable
        @update:value="handleDatasourceChange"
        @focus="() => console.log('[BasicPropertiesTab] 数据源下拉框焦点, 当前值:', form.datasource_code, '选项:', datasourceOptions)"
      />
    </NFormItem>

    <NFormItem label="TDengine超级表" path="tdengine_stable_name">
      <NSelect
        :value="form.tdengine_stable_name"
        placeholder="请先选择数据源，再选择超级表"
        :options="(stableOptions as any)"
        :disabled="!form.datasource_code"
        clearable
        filterable
        @update:value="(v: string | null) => updateField('tdengine_stable_name', v)"
        @focus="() => console.log('[BasicPropertiesTab] 超级表下拉框焦点, datasource_code:', form.datasource_code, '禁用状态:', !form.datasource_code, '选项数量:', stableOptions.length, '选项:', stableOptions)"
      />
    </NFormItem>

    <NFormItem label="状态" path="is_active">
      <NSwitch
        :value="form.is_active"
        @update:value="(v: boolean) => updateField('is_active', v)"
      >
        <template #checked>激活</template>
        <template #unchecked>禁用</template>
      </NSwitch>
    </NFormItem>

    <NFormItem label="描述" path="description">
      <NInput
        :value="form.description ?? ''"
        type="textarea"
        placeholder="请输入描述"
        :autosize="{ minRows: 3, maxRows: 5 }"
        @update:value="(v: string) => updateField('description', v || null)"
      />
    </NFormItem>

    <NFormItem label="扩展信息" path="extended_info">
      <NInput
        :value="form.extended_info ?? ''"
        type="textarea"
        placeholder="请输入 JSON 格式的扩展信息"
        :autosize="{ minRows: 3, maxRows: 6 }"
        @update:value="(v: string) => updateField('extended_info', v || null)"
      />
    </NFormItem>
  </NForm>
</template>
