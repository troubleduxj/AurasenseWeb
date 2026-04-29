<template>
  <div class="device-attribute-form">
    <!-- 属性组（TAG字段） - 表格模式 -->
    <div v-if="tagFields.length > 0" class="mb-6">
      <SectionHeader
        title="属性 (TAG)"
        type="tag"
        :count="tagFields.length"
        icon="material-symbols:label-outline"
      >
        <template #actions>
          <n-button
            v-if="deviceCode"
            size="small"
            type="primary"
            :loading="importLoading"
            @click="handleImportFromTDengine"
          >
            <template #icon>
              <TheIcon icon="material-symbols:download" />
            </template>
            从TDengine导入
          </n-button>
        </template>
      </SectionHeader>
      <n-data-table
        :columns="tagColumns"
        :data="tagFields"
        :bordered="true"
        :single-line="false"
        size="small"
        :max-height="300"
      />
    </div>

    <!-- 指标组（COL字段） - 表格模式 -->
    <div v-if="colFields.length > 0" class="mb-6">
      <SectionHeader
        title="指标 (COL)"
        type="col"
        :count="colFields.length"
        icon="material-symbols:monitoring-outline"
      />
      <n-data-table
        :columns="colColumns"
        :data="colFields"
        :bordered="true"
        :single-line="false"
        size="small"
        :max-height="400"
      />
    </div>

    <div v-if="definedFields.length === 0" class="mb-6 rounded bg-gray-50 p-4 text-center text-gray-400">
      该设备类型暂无标准属性定义
    </div>

    <!-- 自定义KV属性 -->
    <div class="mt-6">
      <SectionHeader
        title="自定义扩展属性"
        icon="material-symbols:extension-outline"
      />
      <n-dynamic-input
        v-model:value="customAttributes"
        preset="pair"
        key-placeholder="属性名"
        value-placeholder="属性值"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed, nextTick, h } from "vue";
import { useMessage, NInput, NInputNumber, NSwitch, NSelect } from "naive-ui";
import { deviceFieldApi } from "@/api/device-field";
import { request } from "@/utils/http";
import TheIcon from "@/components/icon/TheIcon.vue";
import SectionHeader from "@/components/common/SectionHeader.vue";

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
  deviceCode: {
    type: String,
    default: "",
  },
});

const emit = defineEmits(["update:modelValue"]);
const $message = useMessage();

// 本地维护的 attributes 对象（包含定义属性）
const attributes = ref({});
// 本地维护的自定义属性数组
const customAttributes = ref([]);
// 动态字段定义
const definedFields = ref([]);
// 导入加载状态
const importLoading = ref(false);

// TAG字段（属性）
const tagFields = computed(() => 
  definedFields.value.filter(f => f.field_category === 'TAG')
);

// COL字段（指标）
const colFields = computed(() => 
  definedFields.value.filter(f => f.field_category === 'COL')
);

// TAG字段表格列定义
const tagColumns = computed(() => [
  {
    title: '字段标识',
    key: 'field_code',
    width: 150,
  },
  {
    title: '显示名称',
    key: 'field_name',
    width: 150,
  },
  {
    title: '数据类型',
    key: 'field_type',
    width: 100,
  },
  {
    title: '单位',
    key: 'unit',
    width: 80,
    render: (row) => row.unit || '-',
  },
  {
    title: '当前值',
    key: 'value',
    render: (row) => {
      return h(
        'div',
        { style: { width: '100%' } },
        [
          renderValueInput(row)
        ]
      );
    },
  },
]);

// COL字段表格列定义
const colColumns = computed(() => [
  {
    title: '字段标识',
    key: 'field_code',
    width: 150,
  },
  {
    title: '显示名称',
    key: 'field_name',
    width: 150,
  },
  {
    title: '数据类型',
    key: 'field_type',
    width: 100,
  },
  {
    title: '单位',
    key: 'unit',
    width: 80,
    render: (row) => row.unit || '-',
  },
  {
    title: '当前值',
    key: 'value',
    render: (row) => {
      return h(
        'div',
        { style: { width: '100%' } },
        [
          renderValueInput(row, true)
        ]
      );
    },
  },
]);

// 渲染值输入组件
function renderValueInput(field, disabled = false) {
  const fieldCode = field.field_code;
  
  if (['string', 'json'].includes(field.field_type)) {
    return h(NInput, {
      value: attributes.value[fieldCode],
      size: 'small',
      placeholder: field.description || '请输入',
      disabled,
      onUpdateValue: (v) => {
        attributes.value[fieldCode] = v;
      },
    });
  }
  
  if (['integer', 'float', 'int'].includes(field.field_type)) {
    return h(NInputNumber, {
      value: attributes.value[fieldCode],
      size: 'small',
      placeholder: field.description || '请输入',
      disabled,
      showButton: false,
      style: { width: '100%' },
      onUpdateValue: (v) => {
        attributes.value[fieldCode] = v;
      },
    });
  }
  
  if (field.field_type === 'boolean') {
    return h(NSwitch, {
      value: attributes.value[fieldCode],
      disabled,
      onUpdateValue: (v) => {
        attributes.value[fieldCode] = v;
      },
    });
  }
  
  if (['select', 'dict_select'].includes(field.field_type)) {
    return h(NSelect, {
      value: attributes.value[fieldCode],
      options: field.options || [],
      size: 'small',
      disabled,
      clearable: true,
      onUpdateValue: (v) => {
        attributes.value[fieldCode] = v;
      },
    });
  }
  
  return h(NInput, {
    value: attributes.value[fieldCode],
    size: 'small',
    disabled,
    onUpdateValue: (v) => {
      attributes.value[fieldCode] = v;
    },
  });
}

// 加载设备类型字段定义
const loadTypeFields = async (typeCode) => {
  if (!typeCode) {
    definedFields.value = [];
    return;
  }
  try {
    const res = await deviceFieldApi.getByDeviceType(typeCode);
    const fields = Array.isArray(res.data) ? res.data : res.data?.fields || [];

    if (fields && fields.length > 0) {
      // 按字段分类排序：TAG在前，COL在后
      definedFields.value = fields.sort((a, b) => {
        if (a.field_category === 'TAG' && b.field_category === 'COL') return -1;
        if (a.field_category === 'COL' && b.field_category === 'TAG') return 1;
        return (a.sort_order || 0) - (b.sort_order || 0);
      });

      // 使用临时对象避免触发watch
      const newAttributes = { ...attributes.value };
      let hasChanges = false;
      
      definedFields.value.forEach((field) => {
        if (newAttributes[field.field_code] === undefined) {
          newAttributes[field.field_code] = field.default_value ?? null;
          hasChanges = true;
        }
      });
      
      // 只在有变化时才更新
      if (hasChanges) {
        attributes.value = newAttributes;
      }
    } else {
      definedFields.value = [];
    }
  } catch (error) {
    console.error("加载字段配置失败", error);
    definedFields.value = [];
  }
};

// 从TDengine导入TAG字段数据
const handleImportFromTDengine = async () => {
  if (!props.deviceCode) {
    $message.warning("设备编码为空，无法导入数据");
    return;
  }
  
  if (!props.deviceType) {
    $message.warning("设备类型为空，无法导入数据");
    return;
  }

  importLoading.value = true;
  try {
    // 获取设备类型的超级表名称（使用精确匹配）
    const typeRes = await request({
      url: `/device/types/${props.deviceType}`,
      method: 'get'
    });
    
    console.log('设备类型API响应:', typeRes);
    
    // 解析响应数据
    let deviceType = null;
    if (typeRes.data) {
      deviceType = typeRes.data;
    }
    
    console.log('找到的设备类型:', deviceType);
    
    if (!deviceType) {
      $message.error(`未找到设备类型: ${props.deviceType}`);
      return;
    }
    
    if (!deviceType.tdengine_stable_name) {
      $message.error("该设备类型未配置TDengine超级表");
      return;
    }

    // 从TDengine查询最新的TAG数据
    const res = await request({
      url: `/v2/tdengine/device-tags/${deviceType.tdengine_stable_name}/${props.deviceCode}`,
      method: 'get'
    });

    console.log('TDengine TAG数据响应:', res);

    // 处理不同的响应情况
    if (res.success || res.code === 200) {
      const tagData = res.data?.data || res.data || {};
      console.log('解析后的TAG数据:', tagData);
      
      if (tagData && Object.keys(tagData).length > 0) {
        // 成功获取到数据
        let importedCount = 0;
        const newAttributes = { ...attributes.value };
        
        tagFields.value.forEach(field => {
          if (tagData[field.field_code] !== undefined) {
            newAttributes[field.field_code] = tagData[field.field_code];
            importedCount++;
            console.log(`导入字段 ${field.field_code}:`, tagData[field.field_code]);
          }
        });
        
        // 一次性更新所有字段
        attributes.value = newAttributes;
        
        if (importedCount > 0) {
          $message.success(`成功导入 ${importedCount} 个TAG字段数据`);
        } else {
          $message.warning("未找到匹配的TAG字段数据");
        }
      } else {
        // 返回成功但没有数据
        $message.warning(res.message || "未找到该设备的TAG数据");
      }
    } else {
      // 请求失败，显示详细错误信息
      const errorMsg = res.message || "导入失败";
      const suggestion = res.data?.suggestion;
      
      if (suggestion) {
        $message.error(`${errorMsg}\n${suggestion}`, {
          duration: 5000
        });
      } else {
        $message.error(errorMsg);
      }
    }
  } catch (error) {
    console.error("从TDengine导入数据失败:", error);
    
    // 解析错误响应
    let errorMessage = "导入失败";
    
    if (error.response?.data) {
      const errorData = error.response.data;
      
      // 优先使用后端返回的 message 或 msg
      if (errorData.message) {
        errorMessage = errorData.message;
      } else if (errorData.msg) {
        errorMessage = errorData.msg;
      }
      
      // 如果有额外的建议信息，追加显示
      if (errorData.data?.suggestion) {
        errorMessage += `\n\n${errorData.data.suggestion}`;
      }
    } else if (error.message) {
      errorMessage = error.message;
    }
    
    // 使用 warning 类型显示，持续时间更长，方便用户阅读
    $message.warning(errorMessage, {
      duration: 8000
    });
  } finally {
    importLoading.value = false;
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
let isUpdating = false;
const updateModelValue = () => {
  if (isUpdating) return;
  
  isUpdating = true;
  const merged = { ...attributes.value };
  customAttributes.value.forEach((item) => {
    if (item.key) merged[item.key] = item.value;
  });
  emit("update:modelValue", merged);
  
  // 使用 nextTick 确保更新完成后再允许下次更新
  nextTick(() => {
    isUpdating = false;
  });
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
