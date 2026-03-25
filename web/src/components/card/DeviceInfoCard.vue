<template>
  <div class="device-card group cursor-pointer" @click="handleClick">
    <!-- 卡片主体 -->
    <div class="card-inner" :data-theme="colorTheme">
      <!-- 左侧彩色边条 -->
      <div class="card-accent"></div>

      <!-- 内容区域 -->
      <div class="card-content">
        <!-- 头部：设备名称和状态 -->
        <div class="card-header">
          <div class="device-icon">
            <TheIcon :icon="deviceIcon" :size="22" />
          </div>
          <div class="device-info">
            <div class="device-name-row">
              <h3 class="device-name" :title="displayData.device_name">
                {{ displayData.device_name || "未命名设备" }}
              </h3>
              <span
                v-if="displayData.is_virtual"
                class="virtual-badge"
                title="虚拟设备"
              >
                <TheIcon icon="mdi:cloud-outline" :size="14" />
              </span>
              <!-- 数据视图状态指示器 -->
              <span
                v-if="useDataView"
                class="dataview-badge"
                :class="dataViewStatusClass"
                :title="dataViewStatusTitle"
              >
                <TheIcon :icon="dataViewStatusIcon" :size="12" />
              </span>
            </div>
            <span class="device-code">{{
              displayData.device_code || "N/A"
            }}</span>
          </div>
          <div class="status-badge" :class="statusClass">
            <span class="status-dot"></span>
            {{ statusText }}
          </div>
        </div>

        <!-- 设备详情 - 通过数据视图配置的字段 -->
        <div class="card-details">
          <div
            v-for="field in displayFields"
            :key="field.field"
            class="detail-row"
          >
            <span class="detail-label">{{ field.label }}</span>
            <span class="detail-value" :class="{ 'detail-mono': field.mono }">
              {{ formatFieldValue(field) }}
            </span>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div v-if="showActions" class="card-actions">
          <slot name="actions" :device="displayData">
            <button
              class="action-btn action-data"
              @click.stop="$emit('view-data', displayData)"
            >
              <TheIcon icon="mdi:chart-box-outline" :size="16" />
              <span>数据</span>
            </button>
            <button
              class="action-btn action-repair"
              @click.stop="$emit('view-repair', displayData)"
            >
              <TheIcon icon="mdi:tools" :size="16" />
              <span>维修</span>
            </button>
            <button
              class="action-btn action-edit"
              @click.stop="$emit('edit', displayData)"
            >
              <TheIcon icon="mdi:square-edit-outline" :size="16" />
              <span>编辑</span>
            </button>
            <button
              class="action-btn action-delete"
              @click.stop="$emit('delete', displayData)"
            >
              <TheIcon icon="mdi:trash-can-outline" :size="16" />
            </button>
          </slot>
        </div>
      </div>
    </div>

    <!-- 加载遮罩 -->
    <div v-if="loading" class="loading-overlay">
      <n-spin size="small" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { NSpin } from "naive-ui";
import TheIcon from "@/components/icon/TheIcon.vue";
import { useAutoDataView } from "@/composables/useAutoDataView";

/**
 * 设备信息卡片组件
 *
 * 支持两种数据模式：
 * 1. 直接传入 device 数据（传统模式）
 * 2. 通过数据视图获取扩展数据（数据视图模式）
 */
const props = defineProps({
  /** 设备基础数据 */
  device: {
    type: Object,
    required: true,
  },

  /** 是否启用数据视图 */
  useDataView: {
    type: Boolean,
    default: false,
  },

  /** 数据视图配置 */
  dataViewConfig: {
    type: Object,
    default: () => ({
      viewCode: null, // 手动指定视图编码
      autoMatch: true, // 是否自动匹配
      fallbackViewCode: null, // 降级视图
    }),
  },

  /** 字段显示配置（覆盖数据视图配置） */
  fieldConfig: {
    type: Array,
    default: null,
    // 格式: [{ field: 'device_type', label: '类型', mono: false }]
  },

  /** 设备类型映射函数 */
  getDeviceTypeName: {
    type: Function,
    default: (code) => code,
  },

  /** 设备图标映射函数 */
  getDeviceTypeIcon: {
    type: Function,
    default: () => "material-symbols:precision-manufacturing",
  },

  /** 组件编码（用于匹配数据视图绑定） */
  componentCode: {
    type: String,
    default: "device_info_card",
  },

  /** 是否显示操作按钮 */
  showActions: {
    type: Boolean,
    default: true,
  },

  /** 颜色主题 */
  colorTheme: {
    type: String,
    default: 'blue',
  },
});

const emit = defineEmits([
  "click",
  "edit",
  "delete",
  "view-data",
  "view-repair",
]);

// ==================== 数据视图集成 ====================

const viewData = ref(null);
const loading = ref(false);

// 自动数据视图 Hook
let dataViewHook = null;

// 初始化数据视图
async function initDataView() {
  if (!props.useDataView) return;

  const config = props.dataViewConfig;

  if (config.viewCode) {
    // 手动指定视图 - 使用动态导入
    const { useDataView: useDataViewHook } = await import(
      "@/composables/useDataView"
    );
    dataViewHook = useDataViewHook(config.viewCode);
  } else if (config.autoMatch) {
    // 自动匹配视图
    dataViewHook = useAutoDataView(props.device.device_type, {
      fallbackViewCode: config.fallbackViewCode,
    });
  }
}

// 查询数据视图数据
async function fetchViewData() {
  if (!dataViewHook || !props.device.device_code) return;

  loading.value = true;
  try {
    await dataViewHook.query({ device_code: props.device.device_code });
    viewData.value = dataViewHook.data.value;
  } catch (err) {
    console.error("获取数据视图数据失败:", err);
  } finally {
    loading.value = false;
  }
}

// 获取组件绑定配置
const componentBinding = computed(() => {
  if (!props.useDataView || !dataViewHook?.viewInfo?.value?.component_bindings)
    return null;

  const bindings = dataViewHook.viewInfo.value.component_bindings;
  // 优先匹配指定 componentCode
  let binding = bindings.find((b) => b.component_code === props.componentCode);

  // 如果没找到，尝试找默认绑定
  if (!binding) {
    binding = bindings.find((b) => b.is_default);
  }

  return binding;
});

// ==================== 显示数据计算 ====================

// 合并设备数据和视图数据
const displayData = computed(() => {
  const rawViewData = viewData.value || {};
  const binding = componentBinding.value;

  // 如果有组件绑定，根据映射关系转换数据
  if (binding && binding.field_mappings && binding.field_mappings.length > 0) {
    const mappedData = {};
    binding.field_mappings.forEach((m) => {
      // 将视图字段的值映射到组件属性上
      if (
        m.view_field &&
        m.component_prop &&
        rawViewData[m.view_field] !== undefined
      ) {
        mappedData[m.component_prop] = rawViewData[m.view_field];
      }
    });
    return {
      ...props.device,
      ...mappedData,
    };
  }

  return {
    ...props.device,
    ...rawViewData,
  };
});

// 默认字段配置
const defaultFieldConfig = [
  { field: "device_type", label: "类型", format: "deviceType" },
  { field: "manufacturer", label: "厂家" },
  { field: "device_model", label: "型号" },
  { field: "online_address", label: "地址", mono: true },
];

// 显示字段列表
const displayFields = computed(() => {
  // 优先使用 props 配置
  if (props.fieldConfig && props.fieldConfig.length > 0) {
    return props.fieldConfig;
  }

  const binding = componentBinding.value;
  const viewInfo = dataViewHook?.viewInfo?.value;

  // 1. 如果有组件绑定配置，严格按照配置显示
  if (binding && binding.field_mappings && binding.field_mappings.length > 0) {
    const viewFieldDefs = viewInfo?.field_mappings || [];

    // 过滤出那些不仅用于属性映射（如 header显示），还应该在 details 区域显示的字段
    // 这里我们假设所有映射的字段，只要不是 device_name/device_code/status 等核心字段，都显示在详情区
    // 或者简单起见，显示配置中 explicitly mapped 的字段

    // 改进：我们可以约定，组件属性中 'details' 列表中的字段才显示？
    // 目前没有这样的约定。
    // 策略：显示所有映射了的字段，除了核心字段。
    const coreFields = [
      "device_name",
      "device_code",
      "is_virtual",
      "status",
      "device_type",
    ];

    return binding.field_mappings
      .filter((m) => !coreFields.includes(m.component_prop))
      .map((m) => {
        const viewFieldDef = viewFieldDefs.find(
          (f) => f.field_name === m.view_field
        );

        // 尝试获取合理的 Label
        // 1. 视图字段别名
        // 2. 组件属性名（翻译）
        // 3. 视图字段名

        // 简单的属性名翻译映射
        const propLabels = {
          manufacturer: "厂家",
          device_model: "型号",
          online_address: "地址",
          // ... 其他常用属性
        };

        const label =
          viewFieldDef?.field_alias ||
          propLabels[m.component_prop] ||
          viewFieldDef?.field_name ||
          m.component_prop;

        return {
          field: m.component_prop,
          label: label,
          type: viewFieldDef?.field_type,
          mono:
            viewFieldDef?.field_type === "string" &&
            (m.view_field.includes("address") ||
              m.component_prop.includes("address")),
          format: m.component_prop === "device_type" ? "deviceType" : undefined,
        };
      });
  }

  // 2. 如果启用数据视图且有视图信息，但没有绑定
  // 为了避免"混乱"，我们不再显示所有字段，而是尝试匹配默认字段
  if (props.useDataView && viewInfo?.field_mappings) {
    const viewFields = viewInfo.field_mappings;

    // 尝试在视图字段中查找与默认配置匹配的字段 (name match)
    const matchedFields = defaultFieldConfig
      .map((defaultField) => {
        const match = viewFields.find(
          (vf) => vf.field_name === defaultField.field
        );
        if (match) {
          return {
            ...defaultField,
            label: match.field_alias || defaultField.label,
          };
        }
        return null;
      })
      .filter(Boolean);

    // 如果找到了匹配字段，使用它们
    if (matchedFields.length > 0) {
      return matchedFields;
    }

    // 如果一个都没匹配上，才降级显示所有字段（或者显示前4个以防过多）
    return viewFields.slice(0, 6).map((f) => ({
      field: f.field_name,
      label: f.field_alias || f.field_name,
      type: f.field_type,
      mono: f.field_type === "string" && f.field_name.includes("address"),
    }));
  }

  // 使用默认配置
  return defaultFieldConfig;
});

// 格式化字段值
function formatFieldValue(field) {
  const value = displayData.value[field.field];

  if (value === null || value === undefined || value === "") {
    return "-";
  }

  // 特殊格式化
  if (field.format === "deviceType") {
    return props.getDeviceTypeName(value);
  }

  if (field.type === "datetime" || field.format === "datetime") {
    return formatDateTime(value);
  }

  if (field.type === "date" || field.format === "date") {
    return formatDate(value);
  }

  if (field.type === "integer" || field.type === "number") {
    const num = Number(value);
    if (field.unit) {
      return `${num} ${field.unit}`;
    }
    return num;
  }

  return value;
}

// 日期格式化
function formatDateTime(value) {
  if (!value) return "-";
  try {
    const date = new Date(value);
    return date.toLocaleString("zh-CN", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return value;
  }
}

function formatDate(value) {
  if (!value) return "-";
  try {
    const date = new Date(value);
    return date.toLocaleDateString("zh-CN");
  } catch {
    return value;
  }
}

// ==================== 样式计算 ====================

const deviceIcon = computed(() => {
  return props.getDeviceTypeIcon(props.device.device_type);
});

const statusClass = computed(() => {
  return props.device.is_locked ? "status-locked" : "status-active";
});

const statusText = computed(() => {
  return props.device.is_locked ? "锁定" : "在用";
});

// 数据视图状态
const dataViewStatus = ref("idle"); // idle | loading | success | error | fallback

const dataViewStatusClass = computed(() => {
  const classMap = {
    idle: "dv-idle",
    loading: "dv-loading",
    success: "dv-success",
    error: "dv-error",
    fallback: "dv-fallback",
  };
  return classMap[dataViewStatus.value] || "dv-idle";
});

const dataViewStatusIcon = computed(() => {
  const iconMap = {
    idle: "mdi:database-outline",
    loading: "mdi:loading",
    success: "mdi:database-check",
    error: "mdi:database-alert",
    fallback: "mdi:database-off",
  };
  return iconMap[dataViewStatus.value] || "mdi:database-outline";
});

const dataViewStatusTitle = computed(() => {
  const titleMap = {
    idle: "数据视图：未启用",
    loading: "数据视图：加载中...",
    success: "数据视图：已加载",
    error: "数据视图：加载失败",
    fallback: "数据视图：未匹配，使用默认数据",
  };
  return titleMap[dataViewStatus.value] || "";
});

// ==================== 事件处理 ====================

function handleClick() {
  emit("click", displayData.value);
}

// ==================== 生命周期 ====================

onMounted(async () => {
  if (props.useDataView) {
    dataViewStatus.value = "loading";
    await initDataView();
    await fetchViewData();

    // 更新状态
    if (viewData.value && Object.keys(viewData.value).length > 0) {
      dataViewStatus.value = "success";
    } else if (dataViewHook?.isMatched?.value === false) {
      dataViewStatus.value = "fallback";
    } else if (dataViewHook?.error?.value) {
      dataViewStatus.value = "error";
    } else {
      dataViewStatus.value = "fallback";
    }
  }
});

// 监听设备变化
watch(
  () => props.device.device_code,
  async () => {
    if (props.useDataView) {
      dataViewStatus.value = "loading";
      await fetchViewData();

      if (viewData.value && Object.keys(viewData.value).length > 0) {
        dataViewStatus.value = "success";
      } else {
        dataViewStatus.value = "fallback";
      }
    }
  }
);
</script>

<style scoped>
/* 卡片容器 */
.device-card {
  position: relative;
  height: 100%;
  width: 100%;
  display: flex;
  flex-direction: column;
  min-width: 0;
  box-sizing: border-box;
}

/* 卡片内部 */
.card-inner {
  position: relative;
  display: flex;
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  border: 1px solid #e5e7eb;
  flex: 1;
  min-width: 0;
  box-sizing: border-box;
}

.device-card:hover .card-inner {
  box-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.15),
    0 4px 12px -4px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
  border-color: var(--accent-start);
}

/* 左侧彩色边条 */
.card-accent {
  width: 4px;
  flex-shrink: 0;
  background: linear-gradient(
    180deg,
    var(--accent-start) 0%,
    var(--accent-end) 100%
  );
}

/* 颜色主题定义 */
.card-inner[data-theme="blue"] {
  --accent-start: #3b82f6;
  --accent-end: #1d4ed8;
  --icon-start: #3b82f6;
  --icon-end: #1d4ed8;
}

.card-inner[data-theme="orange"] {
  --accent-start: #f97316;
  --accent-end: #ea580c;
  --icon-start: #f97316;
  --icon-end: #ea580c;
}

.card-inner[data-theme="purple"] {
  --accent-start: #a855f7;
  --accent-end: #7c3aed;
  --icon-start: #a855f7;
  --icon-end: #7c3aed;
}

.card-inner[data-theme="teal"] {
  --accent-start: #14b8a6;
  --accent-end: #0d9488;
  --icon-start: #14b8a6;
  --icon-end: #0d9488;
}

.card-inner[data-theme="indigo"] {
  --accent-start: #6366f1;
  --accent-end: #4f46e5;
  --icon-start: #6366f1;
  --icon-end: #4f46e5;
}

.card-inner[data-theme="gray"] {
  --accent-start: #6b7280;
  --accent-end: #4b5563;
  --icon-start: #6b7280;
  --icon-end: #4b5563;
}

.card-inner[data-theme="red"] {
  --accent-start: #ef4444;
  --accent-end: #dc2626;
  --icon-start: #ef4444;
  --icon-end: #dc2626;
}

.card-inner[data-theme="slate"] {
  --accent-start: #64748b;
  --accent-end: #475569;
  --icon-start: #64748b;
  --icon-end: #475569;
}

.card-inner[data-theme="pink"] {
  --accent-start: #ec4899;
  --accent-end: #db2777;
  --icon-start: #ec4899;
  --icon-end: #db2777;
}

.card-inner[data-theme="cyan"] {
  --accent-start: #06b6d4;
  --accent-end: #0891b2;
  --icon-start: #06b6d4;
  --icon-end: #0891b2;
}

.card-inner[data-theme="lime"] {
  --accent-start: #84cc16;
  --accent-end: #65a30d;
  --icon-start: #84cc16;
  --icon-end: #65a30d;
}

.card-inner[data-theme="emerald"] {
  --accent-start: #10b981;
  --accent-end: #059669;
  --icon-start: #10b981;
  --icon-end: #059669;
}

.card-inner[data-theme="violet"] {
  --accent-start: #8b5cf6;
  --accent-end: #7c3aed;
  --icon-start: #8b5cf6;
  --icon-end: #7c3aed;
}

.card-inner[data-theme="amber"] {
  --accent-start: #f59e0b;
  --accent-end: #d97706;
  --icon-start: #f59e0b;
  --icon-end: #d97706;
}

/* 内容区域 */
.card-content {
  flex: 1;
  padding: 12px;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

/* 头部区域 */
.card-header {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 12px;
}

/* 设备图标 */
.device-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.15);
  background: linear-gradient(
    135deg,
    var(--icon-start) 0%,
    var(--icon-end) 100%
  );
}

/* 设备信息 */
.device-info {
  flex: 1;
  min-width: 0;
}

.device-name-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.device-name {
  font-size: 14px;
  font-weight: 700;
  color: #1e293b;
  line-height: 1.3;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 虚拟设备标识 */
.virtual-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 4px;
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
  color: white;
  flex-shrink: 0;
  box-shadow: 0 2px 4px rgba(139, 92, 246, 0.3);
}

/* 数据视图状态标识 */
.dataview-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 4px;
  flex-shrink: 0;
  font-size: 10px;
}

.dataview-badge.dv-idle {
  background: #f1f5f9;
  color: #94a3b8;
}

.dataview-badge.dv-loading {
  background: #e0f2fe;
  color: #0284c7;
  animation: spin 1s linear infinite;
}

.dataview-badge.dv-success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
}

.dataview-badge.dv-error {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(239, 68, 68, 0.3);
}

.dataview-badge.dv-fallback {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3);
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.device-code {
  font-size: 11px;
  color: #94a3b8;
  font-family: "SF Mono", Monaco, monospace;
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 状态标签 */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  flex-shrink: 0;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  animation: pulse-status 2s ease-in-out infinite;
}

.status-active {
  background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
  color: #15803d;
  border: 1px solid #86efac;
}

.status-active .status-dot {
  background: #22c55e;
  box-shadow: 0 0 6px #22c55e;
}

.status-locked {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #b91c1c;
  border: 1px solid #fca5a5;
}

.status-locked .status-dot {
  background: #ef4444;
  box-shadow: 0 0 6px #ef4444;
}

@keyframes pulse-status {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* 详情区域 */
.card-details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px 12px;
  padding: 10px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
  margin-bottom: 10px;
  flex: 1;
  align-content: start;
  max-height: 80px;
  overflow: hidden;
}

.detail-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.detail-label {
  font-size: 11px;
  color: #94a3b8;
  flex-shrink: 0;
  width: 24px;
}

.detail-value {
  font-size: 12px;
  color: #334155;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.detail-mono {
  font-family: "SF Mono", Monaco, monospace;
  font-size: 11px;
}

/* 操作按钮区域 */
.card-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  padding-top: 10px;
  border-top: 1px solid #f1f5f9;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn span {
  display: none;
}

@media (min-width: 1280px) {
  .action-btn span {
    display: inline;
  }
}

.action-data {
  background: color-mix(in srgb, var(--accent-start) 10%, white);
  color: var(--accent-start);
}
.action-data:hover {
  background: color-mix(in srgb, var(--accent-start) 20%, white);
  color: var(--accent-end);
}

.action-repair {
  background: #fef3c7;
  color: #d97706;
}
.action-repair:hover {
  background: #fde68a;
  color: #b45309;
}

.action-edit {
  background: #e0f2fe;
  color: #0284c7;
}
.action-edit:hover {
  background: #bae6fd;
  color: #0369a1;
}

.action-delete {
  background: #fee2e2;
  color: #dc2626;
  padding: 6px 8px;
}
.action-delete:hover {
  background: #fecaca;
  color: #b91c1c;
}

/* 加载遮罩 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
}
</style>
