<template>
  <div class="device-attribute-form">
    <div v-if="definedFields.length > 0">
      <div class="mb-4 text-gray-500 font-bold">
        标准属性 ({{ deviceTypeName }})
      </div>
      <n-grid :cols="24" :x-gap="24">
        <n-form-item-gi
          v-for="field in definedFields"
          :key="field.field_code"
          :span="12"
          :label="field.field_name"
        >
          <!-- 根据类型渲染不同输入控件 -->
          <n-input
            v-if="['string', 'json'].includes(field.field_type)"
            v-model:value="attributes[field.field_code]"
            :placeholder="field.description || '请输入'"
          />
          <n-input-number
            v-else-if="['integer', 'float'].includes(field.field_type)"
            v-model:value="attributes[field.field_code]"
            :placeholder="field.description || '请输入'"
            class="w-full"
            :show-button="false"
          />
          <n-switch
            v-else-if="field.field_type === 'boolean'"
            v-model:value="attributes[field.field_code]"
          />
          <n-select
            v-else-if="['select', 'dict_select'].includes(field.field_type)"
            v-model:value="attributes[field.field_code]"
            :options="field.options || []"
            clearable
          />
        </n-form-item-gi>
      </n-grid>
    </div>

    <div v-else class="mb-6 rounded bg-gray-50 p-4 text-center text-gray-400">
      该设备类型暂无标准属性定义
    </div>

    <!-- 自定义KV属性 -->
    <div class="mt-6">
      <n-divider title-placement="left">自定义扩展属性</n-divider>
      <n-dynamic-input
        v-model:value="customAttributes"
        preset="pair"
        key-placeholder="属性名"
        value-placeholder="属性值"
      />
      <div
        v-if="customAttributes.length === 0"
        class="mt-2 text-center text-xs text-gray-400"
      >
        暂无自定义扩展属性
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed } from "vue";
import { deviceApi, deviceTypeApi } from "@/api/device-shared";

const props = defineProps({
  modelValue: {
    type: Object, // 接收整个 attributes 对象
    default: () => ({}),
  },
  deviceType: {
    type: String,
    required: true,
  },
  deviceTypeName: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["update:modelValue"]);

// 本地维护的 attributes 对象（包含定义属性）
const attributes = ref({});
// 本地维护的自定义属性数组
const customAttributes = ref([]);
// 动态字段定义
const definedFields = ref([]);

// 加载设备类型字段定义
const loadTypeFields = async (typeCode) => {
  if (!typeCode) {
    definedFields.value = [];
    return;
  }
  try {
    const res = await deviceApi.getFieldConfig(typeCode);
    const fields = Array.isArray(res.data) ? res.data : res.data?.fields || [];

    if (fields && fields.length > 0) {
      definedFields.value = fields.sort((a, b) => a.sort_order - b.sort_order);

      // 确保 attributes 中有对应的 key
      definedFields.value.forEach((field) => {
        if (attributes.value[field.field_code] === undefined) {
          attributes.value[field.field_code] = field.default_value ?? null;
        }
      });
    } else {
      definedFields.value = [];
    }
  } catch (error) {
    console.error("加载字段配置失败", error);
    // 降级尝试
    try {
      const resOld = await deviceTypeApi.get(typeCode);
      const fieldsOld = resOld.data?.fields || resOld.fields || [];
      if (fieldsOld.length > 0) definedFields.value = fieldsOld;
    } catch (e) {
      /* ignore */
    }
  }
};

// 监听 deviceType 变化加载定义
watch(
  () => props.deviceType,
  (newVal) => {
    loadTypeFields(newVal);
  },
  { immediate: true }
);

// 监听传入的 modelValue 初始化本地数据
watch(
  () => props.modelValue,
  (newVal) => {
    if (newVal && typeof newVal === "object") {
      // 1. 复制所有值到 attributes
      attributes.value = { ...newVal };

      // 2. 如果 definedFields 已加载，分离出 customAttributes
      // 注意：这里需要避免无限循环，且只在初始化或重置时执行比较好
      // 为了简单，我们只在 customAttributes 为空时尝试提取
      if (
        customAttributes.value.length === 0 &&
        definedFields.value.length > 0
      ) {
        const definedKeys = definedFields.value.map((f) => f.field_code);
        const custom = [];
        Object.entries(newVal).forEach(([key, value]) => {
          if (!definedKeys.includes(key)) {
            custom.push({ key, value });
          }
        });
        customAttributes.value = custom;
      }
    }
  },
  { immediate: true, deep: true }
); // deep watch needed? Maybe just watch reference

// 监听 attributes 和 customAttributes 变化，合并后 emit
const updateModelValue = () => {
  const merged = { ...attributes.value };
  customAttributes.value.forEach((item) => {
    if (item.key) merged[item.key] = item.value;
  });
  emit("update:modelValue", merged);
};

watch(attributes, updateModelValue, { deep: true });
watch(customAttributes, updateModelValue, { deep: true });

// 当 definedFields 加载完成后，再次尝试分离 customAttributes (处理异步竞态)
watch(definedFields, () => {
  if (props.modelValue && customAttributes.value.length === 0) {
    const definedKeys = definedFields.value.map((f) => f.field_code);
    const custom = [];
    Object.entries(props.modelValue).forEach(([key, value]) => {
      if (!definedKeys.includes(key)) {
        custom.push({ key, value });
      }
    });
    customAttributes.value = custom;
  }
});

defineExpose({
  // 供父组件直接获取合并后的数据
  getAttributes: () => {
    const merged = { ...attributes.value };
    customAttributes.value.forEach((item) => {
      if (item.key) merged[item.key] = item.value;
    });
    return merged;
  },
});
</script>
