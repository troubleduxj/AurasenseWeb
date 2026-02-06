<template>
  <n-form
    ref="formRef"
    :model="formModel"
    :rules="rules"
    label-placement="left"
    label-width="100"
    require-mark-placement="right-hanging"
  >
    <n-grid :cols="24" :x-gap="24">
      <n-form-item-gi :span="12" label="设备名称" path="device_name">
        <n-input
          v-model:value="formModel.device_name"
          placeholder="请输入设备名称"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="设备编号" path="device_code">
        <n-input
          v-model:value="formModel.device_code"
          placeholder="请输入设备编号"
          :disabled="action === 'edit'"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="设备类型" path="device_type">
        <n-select
          v-model:value="formModel.device_type"
          :options="deviceTypeOptions"
          placeholder="请选择设备类型"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="设备型号" path="device_model">
        <n-input
          v-model:value="formModel.device_model"
          placeholder="请输入设备型号"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="制造商" path="manufacturer">
        <n-input
          v-model:value="formModel.manufacturer"
          placeholder="请输入制造商"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="安装位置" path="install_location">
        <n-input
          v-model:value="formModel.install_location"
          placeholder="请输入安装位置"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="在线地址" path="online_address">
        <n-input
          v-model:value="formModel.online_address"
          placeholder="例如: 192.168.1.100"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="设备状态">
        <n-select
          v-model:value="formModel.is_locked"
          :options="statusOptions"
          placeholder="请选择设备状态"
        />
      </n-form-item-gi>
      <n-form-item-gi :span="12" label="虚拟设备">
        <n-switch v-model:value="formModel.is_virtual" />
      </n-form-item-gi>
      <n-form-item-gi v-if="formModel.is_virtual" :span="24" label="父级设备">
        <n-select
          v-model:value="formModel.parent_id"
          filterable
          placeholder="搜索父级设备"
          :options="parentDeviceOptions"
          :loading="parentLoading"
          clearable
          remote
          @search="handleParentSearch"
        />
      </n-form-item-gi>
    </n-grid>
  </n-form>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from "vue";
import { deviceApi } from "@/api/device-shared";

const props = defineProps({
  modelValue: {
    type: Object,
    default: () => ({}),
  },
  action: {
    type: String,
    default: "add",
  },
  deviceTypes: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(["update:modelValue"]);

const formRef = ref(null);
const formModel = computed({
  get: () => props.modelValue,
  set: (val) => emit("update:modelValue", val),
});

// 父级设备搜索
const parentDeviceOptions = ref([]);
const parentLoading = ref(false);

const rules = {
  device_name: { required: true, message: "请输入设备名称", trigger: "blur" },
  device_code: { required: true, message: "请输入设备编号", trigger: "blur" },
  device_type: { required: true, message: "请选择设备类型", trigger: "change" },
};

const deviceTypeOptions = computed(() => {
  return props.deviceTypes.map((t) => ({
    label: t.type_name,
    value: t.type_code,
  }));
});

// 设备状态选项
const statusOptions = [
  { label: "在用", value: false },
  { label: "锁定", value: true },
];

// 加载父级设备列表（非虚拟设备）
const loadParentDevices = async (query = "") => {
  parentLoading.value = true;
  try {
    const params = {
      page: 1,
      page_size: 50,
      is_virtual: false,
      ...(query ? { device_name: query } : {}),
    };
    const response = await deviceApi.list(params);
    const items = Array.isArray(response.data)
      ? response.data
      : response.data.items || [];
    parentDeviceOptions.value = items.map((d) => ({
      label: `${d.device_name} (${d.device_code})`,
      value: d.id,
    }));
  } catch (error) {
    console.error("加载父级设备失败:", error);
  } finally {
    parentLoading.value = false;
  }
};

// 远程搜索父级设备
const handleParentSearch = async (query) => {
  await loadParentDevices(query);
};

// 监听虚拟设备开关，打开时自动加载父级设备列表
watch(
  () => formModel.value?.is_virtual,
  (isVirtual) => {
    if (isVirtual && parentDeviceOptions.value.length === 0) {
      loadParentDevices();
    }
  },
  { immediate: true }
);

// 暴露 validate 方法
defineExpose({
  validate: () => formRef.value?.validate(),
});
</script>
