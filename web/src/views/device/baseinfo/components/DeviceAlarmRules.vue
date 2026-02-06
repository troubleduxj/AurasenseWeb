<template>
  <div class="device-alarm-rules">
    <div class="mb-4 flex items-center justify-between">
      <h3 class="text-base font-medium">报警规则配置</h3>
      <n-button type="primary" size="small" @click="handleAddRule">
        <template #icon>
          <the-icon icon="material-symbols:add" />
        </template>
        添加规则
      </n-button>
    </div>

    <n-data-table
      :columns="ruleColumns"
      :data="ruleList"
      :loading="ruleLoading"
      :bordered="false"
      size="small"
    />

    <!-- 规则编辑弹窗 -->
    <n-modal
      v-model:show="ruleModalVisible"
      preset="card"
      :title="ruleModalAction === 'add' ? '添加报警规则' : '编辑报警规则'"
      class="w-[600px]"
    >
      <n-form
        ref="ruleFormRef"
        :model="ruleForm"
        label-placement="left"
        label-width="100"
        require-mark-placement="right-hanging"
      >
        <n-form-item label="规则名称" path="rule_name" rule-path="rule_name">
          <n-input
            v-model:value="ruleForm.rule_name"
            placeholder="请输入规则名称"
          />
        </n-form-item>

        <n-form-item label="监测字段" path="field_code">
          <n-select
            v-model:value="ruleForm.field_code"
            :options="fieldOptions"
            placeholder="请选择监测字段"
            filterable
          />
        </n-form-item>

        <n-form-item label="报警级别" path="alarm_level">
          <n-select
            v-model:value="ruleForm.alarm_level"
            :options="AlarmLevelOptions"
          />
        </n-form-item>

        <n-form-item label="阈值条件">
          <n-input-group>
            <n-select
              v-model:value="ruleForm.condition"
              :options="[
                { label: '大于 (>)', value: '>' },
                { label: '小于 (<)', value: '<' },
                { label: '等于 (=)', value: '=' },
                { label: '不等于 (!=)', value: '!=' },
                { label: '大于等于 (>=)', value: '>=' },
                { label: '小于等于 (<=)', value: '<=' },
              ]"
              style="width: 140px"
            />
            <n-input-number
              v-model:value="ruleForm.threshold"
              placeholder="阈值"
              :show-button="false"
              class="flex-1"
            />
          </n-input-group>
        </n-form-item>

        <n-form-item label="启用状态" path="is_enabled">
          <n-switch v-model:value="ruleForm.is_enabled" />
        </n-form-item>
      </n-form>
      <template #footer>
        <div class="flex justify-end space-x-2">
          <n-button @click="ruleModalVisible = false">取消</n-button>
          <n-button type="primary" @click="handleSaveRule">保存</n-button>
        </div>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, h, onMounted, watch } from "vue";
import {
  NButton,
  NDataTable,
  NTag,
  NSwitch,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NInputGroup,
  NInputNumber,
  useMessage,
  NPopconfirm,
} from "naive-ui";
import TheIcon from "@/components/icon/TheIcon.vue";
import { alarmRulesApi, AlarmLevelOptions } from "@/api/alarm-rules";
import { deviceApi } from "@/api/device-shared";

const props = defineProps<{
  deviceCode: string;
  deviceType: string;
}>();

const message = useMessage();
const ruleList = ref([]);
const ruleLoading = ref(false);
const ruleModalVisible = ref(false);
const ruleModalAction = ref<"add" | "edit">("add");
const ruleFormRef = ref(null);
const fieldOptions = ref([]);

const ruleForm = ref({
  id: undefined,
  rule_name: "",
  field_code: "",
  alarm_level: "warning",
  condition: ">",
  threshold: 0,
  is_enabled: true,
});

// 加载设备类型字段作为选项
const loadFieldOptions = async () => {
  if (!props.deviceType) return;
  try {
    const res = await deviceApi.getFieldConfig(props.deviceType);
    const fields = Array.isArray(res.data) ? res.data : res.data?.fields || [];
    fieldOptions.value = fields.map((f) => ({
      label: `${f.field_name} (${f.field_code})`,
      value: f.field_code,
    }));
  } catch (error) {
    console.error("加载字段选项失败", error);
  }
};

// 列定义
const ruleColumns = [
  {
    title: "启用",
    key: "is_active",
    width: 80,
    align: "center",
    render: (row) => {
      const isChecked = row.source === "device" || row.is_instantiated;
      return h(NSwitch, {
        value: isChecked,
        size: "small",
        loading: row.loading,
        onUpdateValue: (val) => handleToggleRule(row, val),
      });
    },
  },
  { title: "规则名称", key: "rule_name" },
  {
    title: "监测字段",
    key: "field_name",
    render: (row) => row.field_name || row.field_code,
  },
  {
    title: "阈值条件",
    key: "threshold",
    render: (row) => {
      const config = row.threshold_config || {};
      const op = config.operator || ">";
      const val = config.value || 0;
      return `${op} ${val}`;
    },
  },
  {
    title: "来源",
    key: "source",
    width: 100,
    render: (row) => {
      return row.source === "template"
        ? h(
            NTag,
            { type: "info", size: "small" },
            { default: () => "分类模板" }
          )
        : h(
            NTag,
            { type: "success", size: "small" },
            { default: () => "设备专属" }
          );
    },
  },
  {
    title: "报警级别",
    key: "alarm_level",
    width: 100,
    render: (row) => {
      const level = AlarmLevelOptions.find((l) => l.value === row.alarm_level);
      return h(
        NTag,
        { color: { color: level?.color || "#909399", textColor: "#fff" } },
        { default: () => level?.label || row.alarm_level }
      );
    },
  },
  {
    title: "操作",
    key: "actions",
    width: 150,
    render: (row) => {
      if (row.source === "template" && !row.is_instantiated) return null;
      const targetId = row.source === "device" ? row.id : row.instance_id;
      if (!targetId) return null;

      return [
        h(
          NButton,
          {
            size: "tiny",
            type: "primary",
            secondary: true,
            class: "mr-2",
            onClick: () => handleEditRule({ ...row, id: targetId }),
          },
          { default: () => "编辑" }
        ),
        h(
          NPopconfirm,
          {
            onPositiveClick: () => handleDeleteRule(targetId),
          },
          {
            trigger: () =>
              h(
                NButton,
                { size: "tiny", type: "error", secondary: true },
                { default: () => "删除" }
              ),
            default: () => "确定删除该规则吗？",
          }
        ),
      ];
    },
  },
];

// 加载规则列表
const loadRules = async () => {
  if (!props.deviceCode) return;
  ruleLoading.value = true;
  try {
    const deviceRulesRes = await alarmRulesApi.list({
      device_code: props.deviceCode,
      page_size: 100,
    });
    const deviceRules = deviceRulesRes.data || [];

    let templateRules = [];
    if (props.deviceType) {
      const templateRes = await alarmRulesApi.list({
        device_type_code: props.deviceType,
        is_template: true,
        page_size: 100,
      });
      templateRules = templateRes.data || [];
    }

    const mergedList = [];
    templateRules.forEach((template) => {
      const instance = deviceRules.find(
        (d) => d.rule_name === template.rule_name
      );
      if (instance) {
        mergedList.push({
          ...template,
          source: "template",
          is_instantiated: true,
          instance_id: instance.id,
          threshold_config: instance.threshold_config,
          alarm_level: instance.alarm_level,
          is_enabled: instance.is_enabled,
        });
        const idx = deviceRules.indexOf(instance);
        if (idx > -1) deviceRules.splice(idx, 1);
      } else {
        mergedList.push({
          ...template,
          source: "template",
          is_instantiated: false,
        });
      }
    });

    deviceRules.forEach((rule) => {
      mergedList.push({ ...rule, source: "device" });
    });

    ruleList.value = mergedList;
  } catch (error) {
    console.error("加载报警规则失败:", error);
  } finally {
    ruleLoading.value = false;
  }
};

// 切换规则状态
const handleToggleRule = async (row, checked) => {
  row.loading = true;
  try {
    if (checked) {
      if (row.source === "template") {
        const data = {
          ...row,
          device_code: props.deviceCode,
          device_type_code: props.deviceType,
          rule_code: `${row.rule_code}_${props.deviceCode}`,
          is_enabled: true,
        };
        delete data.id;
        delete data.created_at;
        delete data.updated_at;
        await alarmRulesApi.create(data);
        message.success("已启用该规则");
      } else {
        await alarmRulesApi.update(row.id, { is_enabled: true });
        message.success("已启用规则");
      }
    } else {
      if (row.source === "template") {
        if (row.instance_id) {
          await alarmRulesApi.delete(row.instance_id);
          message.success("已禁用该规则");
        }
      } else {
        await alarmRulesApi.update(row.id, { is_enabled: false });
        message.success("已禁用规则");
      }
    }
    loadRules();
  } catch (error) {
    message.error("操作失败");
  } finally {
    row.loading = false;
  }
};

const handleAddRule = () => {
  ruleModalAction.value = "add";
  ruleForm.value = {
    id: undefined,
    rule_name: "",
    field_code: "",
    alarm_level: "warning",
    condition: ">",
    threshold: 0,
    is_enabled: true,
  };
  ruleModalVisible.value = true;
};

const handleEditRule = (row) => {
  ruleModalAction.value = "edit";
  const config = row.threshold_config || {};
  ruleForm.value = {
    id: row.id,
    rule_name: row.rule_name,
    field_code: row.field_code,
    alarm_level: row.alarm_level,
    condition: config.operator || ">",
    threshold: config.value || 0,
    is_enabled: row.is_enabled,
  };
  ruleModalVisible.value = true;
};

const handleDeleteRule = async (id) => {
  try {
    await alarmRulesApi.delete(id);
    message.success("删除规则成功");
    loadRules();
  } catch (error) {
    message.error("删除规则失败");
  }
};

const handleSaveRule = async () => {
  try {
    const data = {
      ...ruleForm.value,
      device_code: props.deviceCode,
      device_type_code: props.deviceType,
      threshold_config: {
        operator: ruleForm.value.condition,
        value: ruleForm.value.threshold,
      },
    };

    const field = fieldOptions.value.find((f) => f.value === data.field_code);
    if (field) {
      // 从label中提取纯名称 "名称 (Code)"
      const nameMatch = field.label.match(/^(.*)\s\(/);
      data.field_name = nameMatch ? nameMatch[1] : field.label;
    }

    if (ruleModalAction.value === "add") {
      await alarmRulesApi.create(data);
      message.success("创建规则成功");
    } else {
      await alarmRulesApi.update(data.id, data);
      message.success("更新规则成功");
    }

    ruleModalVisible.value = false;
    loadRules();
  } catch (error) {
    message.error("保存规则失败");
  }
};

watch(
  () => props.deviceCode,
  (newVal) => {
    if (newVal) {
      loadRules();
      loadFieldOptions();
    }
  },
  { immediate: true }
);
</script>
