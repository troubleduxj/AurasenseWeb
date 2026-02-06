<script setup>
import { ref, nextTick, computed, onMounted } from "vue";
import { NButton, NCard, NInput, NSelect, NTag, useMessage } from "naive-ui";
import QueryBarItem from "@/components/page/QueryBarItem.vue";
import TheIcon from "@/components/icon/TheIcon.vue";

const message = useMessage();

const props = defineProps({
  modelValue: {
    type: Object,
    required: true,
  },
  deviceTypeOptions: {
    type: Array,
    default: () => [
      { label: "全部设备", value: "" },
      { label: "焊机", value: "welding" },
      { label: "服务器", value: "server" },
      { label: "网络设备", value: "network" },
      { label: "存储设备", value: "storage" },
      { label: "安全设备", value: "security" },
      { label: "其他", value: "other" },
    ],
  },
});

const emit = defineEmits(["update:modelValue", "search", "reset"]);

// 状态
const showAdvanced = ref(false);
const quickFilter = ref("");
const searchHistory = ref([]);

// 计算属性
const hasSearchConditions = computed(() => {
  return Object.values(props.modelValue).some((value) => {
    if (Array.isArray(value)) {
      return value.length > 0;
    }
    return value !== "" && value !== null && value !== undefined;
  });
});

const handleSearch = () => {
  const searchParams = {
    device_name: props.modelValue.device_name?.trim(),
    device_code: props.modelValue.device_code?.trim(),
    manufacturer: props.modelValue.manufacturer?.trim(),
    device_type: props.modelValue.device_type,
    is_virtual: props.modelValue.is_virtual,
    is_locked: props.modelValue.is_locked,
    device_model: props.modelValue.device_model?.trim(),
    online_address: props.modelValue.online_address?.trim(),
  };

  // 过滤掉空值
  const filteredParams = Object.fromEntries(
    Object.entries(searchParams).filter(
      ([_, v]) => v !== undefined && v !== "" && v !== null
    )
  );

  // 保存搜索历史
  if (hasSearchConditions.value) {
    saveToHistory();
  }

  console.log("设备搜索参数:", filteredParams);
  emit("search", filteredParams);
};

const handleReset = () => {
  const emptyValues = {
    device_name: "",
    device_code: "",
    manufacturer: "",
    device_type: "",
    is_virtual: null,
    is_locked: null,
    device_model: "",
    online_address: "",
  };
  quickFilter.value = "";
  emit("update:modelValue", emptyValues);
  emit("reset");
  nextTick(() => {
    emit("update:modelValue", emptyValues);
  });
};

const updateValue = (key, value) => {
  emit("update:modelValue", { ...props.modelValue, [key]: value });
};

// 高级查询功能
const toggleAdvanced = () => {
  showAdvanced.value = !showAdvanced.value;
};

// 快捷筛选
const setQuickFilter = (type) => {
  handleReset();

  switch (type) {
    case "physical":
      updateValue("is_virtual", false);
      break;
    case "virtual":
      updateValue("is_virtual", true);
      break;
    case "active":
      updateValue("is_locked", false);
      break;
    case "locked":
      updateValue("is_locked", true);
      break;
  }

  quickFilter.value = type;
  nextTick(() => {
    handleSearch();
  });
};

const saveCurrentSearch = () => {
  const searchName = prompt("请输入搜索条件名称：");
  if (searchName) {
    const searchCondition = {
      name: searchName,
      conditions: { ...props.modelValue },
      timestamp: Date.now(),
    };
    saveToHistory(searchCondition);
    message.success("搜索条件已保存");
  }
};

const saveToHistory = (customCondition = null) => {
  const condition = customCondition || {
    name: generateSearchName(),
    conditions: { ...props.modelValue },
    timestamp: Date.now(),
  };

  const exists = searchHistory.value.some(
    (item) =>
      JSON.stringify(item.conditions) === JSON.stringify(condition.conditions)
  );

  if (!exists) {
    searchHistory.value.unshift(condition);
    if (searchHistory.value.length > 10) {
      searchHistory.value = searchHistory.value.slice(0, 10);
    }
    localStorage.setItem(
      "device-search-history",
      JSON.stringify(searchHistory.value)
    );
  }
};

const generateSearchName = () => {
  const conditions = [];
  if (props.modelValue.device_name)
    conditions.push(`名称:${props.modelValue.device_name}`);
  if (props.modelValue.device_code)
    conditions.push(`编码:${props.modelValue.device_code}`);
  if (props.modelValue.device_type)
    conditions.push(`类型:${props.modelValue.device_type}`);
  if (props.modelValue.is_virtual !== null)
    conditions.push(`性质:${props.modelValue.is_virtual ? "虚拟" : "物理"}`);

  return conditions.length > 0 ? conditions.join(", ") : "搜索条件";
};

const formatSearchHistory = (history) => {
  return history.name;
};

const applySearchHistory = (history) => {
  emit("update:modelValue", { ...history.conditions });
  handleSearch();
};

const removeSearchHistory = (index) => {
  searchHistory.value.splice(index, 1);
  localStorage.setItem(
    "device-search-history",
    JSON.stringify(searchHistory.value)
  );
};

onMounted(() => {
  const savedHistory = localStorage.getItem("device-search-history");
  if (savedHistory) {
    try {
      searchHistory.value = JSON.parse(savedHistory);
    } catch (error) {
      console.error("Failed to load search history:", error);
    }
  }
});
</script>

<template>
  <NCard class="mb-15" rounded-10>
    <div class="search-container">
      <!-- 基础搜索行 -->
      <div flex flex-wrap items-center gap-15>
        <QueryBarItem label="设备类型" :label-width="70">
          <NSelect
            :value="modelValue.device_type"
            style="width: 180px"
            :options="props.deviceTypeOptions"
            clearable
            filterable
            placeholder="搜索或选择类型"
            @update:value="(val) => updateValue('device_type', val)"
          />
        </QueryBarItem>
        <QueryBarItem label="设备名称" :label-width="70">
          <NInput
            :value="modelValue.device_name"
            clearable
            type="text"
            placeholder="请输入设备名称"
            @update:value="(val) => updateValue('device_name', val)"
            @keypress.enter="handleSearch"
          />
        </QueryBarItem>
        <QueryBarItem label="设备编码" :label-width="70">
          <NInput
            :value="modelValue.device_code"
            clearable
            type="text"
            placeholder="请输入设备编码"
            @update:value="(val) => updateValue('device_code', val)"
            @keypress.enter="handleSearch"
          />
        </QueryBarItem>
      </div>

      <!-- 高级搜索行 -->
      <div v-show="showAdvanced" class="search-row advanced-row">
        <div flex flex-wrap items-center gap-15>
          <QueryBarItem label="设备厂家" :label-width="70">
            <NInput
              :value="modelValue.manufacturer"
              clearable
              type="text"
              placeholder="请输入设备厂家"
              @update:value="(val) => updateValue('manufacturer', val)"
              @keypress.enter="handleSearch"
            />
          </QueryBarItem>
          <QueryBarItem label="设备型号" :label-width="70">
            <NInput
              :value="modelValue.device_model"
              clearable
              type="text"
              placeholder="请输入设备型号"
              @update:value="(val) => updateValue('device_model', val)"
              @keypress.enter="handleSearch"
            />
          </QueryBarItem>
          <QueryBarItem label="在线地址" :label-width="70">
            <NInput
              :value="modelValue.online_address"
              clearable
              type="text"
              placeholder="请输入在线地址"
              @update:value="(val) => updateValue('online_address', val)"
              @keypress.enter="handleSearch"
            />
          </QueryBarItem>
          <QueryBarItem label="设备性质" :label-width="70">
            <NSelect
              :value="modelValue.is_virtual"
              style="width: 140px"
              :options="[
                { label: '全部', value: null },
                { label: '物理设备', value: false },
                { label: '虚拟设备', value: true },
              ]"
              clearable
              placeholder="请选择"
              @update:value="(val) => updateValue('is_virtual', val)"
            />
          </QueryBarItem>
          <QueryBarItem label="设备状态" :label-width="70">
            <NSelect
              :value="modelValue.is_locked"
              style="width: 140px"
              :options="[
                { label: '全部', value: null },
                { label: '在用', value: false },
                { label: '锁定', value: true },
              ]"
              clearable
              placeholder="请选择"
              @update:value="(val) => updateValue('is_locked', val)"
            />
          </QueryBarItem>
        </div>
      </div>

      <!-- 快捷筛选 -->
      <div v-show="showAdvanced" class="quick-filters">
        <div class="filter-group">
          <span class="filter-label">快捷筛选：</span>
          <NButton
            size="small"
            :type="quickFilter === 'physical' ? 'primary' : 'default'"
            @click="setQuickFilter('physical')"
          >
            物理设备
          </NButton>
          <NButton
            size="small"
            :type="quickFilter === 'virtual' ? 'primary' : 'default'"
            @click="setQuickFilter('virtual')"
          >
            虚拟设备
          </NButton>
          <NButton
            size="small"
            :type="quickFilter === 'active' ? 'primary' : 'default'"
            @click="setQuickFilter('active')"
          >
            在用设备
          </NButton>
          <NButton
            size="small"
            :type="quickFilter === 'locked' ? 'primary' : 'default'"
            @click="setQuickFilter('locked')"
          >
            锁定设备
          </NButton>
        </div>
      </div>

      <!-- 搜索历史 -->
      <div
        v-show="showAdvanced && searchHistory.length > 0"
        class="search-history"
      >
        <div class="history-group">
          <span class="history-label">搜索历史：</span>
          <NTag
            v-for="(history, index) in searchHistory"
            :key="index"
            closable
            size="small"
            style="margin-right: 8px; margin-bottom: 4px; cursor: pointer"
            @click="applySearchHistory(history)"
            @close="removeSearchHistory(index)"
          >
            {{ formatSearchHistory(history) }}
          </NTag>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="search-actions">
        <NButton type="primary" @click="handleSearch">
          <TheIcon icon="material-symbols:search" :size="16" class="mr-5" />查询
        </NButton>
        <NButton @click="handleReset">
          <TheIcon
            icon="material-symbols:refresh"
            :size="16"
            class="mr-5"
          />重置
        </NButton>
        <NButton text @click="toggleAdvanced">
          {{ showAdvanced ? "收起" : "展开" }}高级搜索
          <TheIcon
            :icon="
              showAdvanced
                ? 'material-symbols:expand-less'
                : 'material-symbols:expand-more'
            "
            :size="16"
            class="ml-1"
          />
        </NButton>
        <NButton v-if="hasSearchConditions" text @click="saveCurrentSearch">
          <TheIcon
            icon="material-symbols:bookmark-add"
            :size="16"
            class="mr-5"
          />
          保存搜索
        </NButton>
      </div>
    </div>
  </NCard>
</template>

<style scoped>
.search-container {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.search-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
}

.advanced-row {
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  animation: slideDown 0.3s ease-out;
}

.search-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid #e0e0e6;
}

.quick-filters {
  padding: 12px 0;
  border-top: 1px solid #f0f0f0;
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.filter-label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
}

.search-history {
  padding: 12px 0;
  border-top: 1px solid #f0f0f0;
}

.history-group {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  flex-wrap: wrap;
}

.history-label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
  line-height: 24px;
}

@media (max-width: 768px) {
  .search-row {
    flex-direction: column;
    align-items: stretch;
  }

  .search-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-group,
  .history-group {
    flex-direction: column;
    align-items: flex-start;
  }
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

[flex~="wrap"] {
  flex-wrap: wrap;
}
</style>
