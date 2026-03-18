<template>
  <div class="device-alarm-rules">
    <SectionHeader
      title="报警规则配置"
      icon="material-symbols:notifications-active-outline"
    >
      <template #actions>
        <n-button type="primary" size="small" @click="handleAddRule">
          <template #icon>
            <the-icon icon="material-symbols:add" />
          </template>
          添加规则
        </n-button>
      </template>
    </SectionHeader>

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
import SectionHeader from "@/components/common/SectionHeader.vue";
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

    // 仅保留在“指标定义”中勾选了 MON（监测关键字段）的字段
    const monitoringFields = fields.filter(
      (f) => f.is_monitoring_key === true
    );

    fieldOptions.value = monitoringFields.map((f) => ({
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
      const levelConfig = config[row.alarm_level] || {};
      
      let condition = "";
      let value = "";
      
      if (config.type === "upper" && levelConfig.max !== undefined) {
        condition = ">";
        value = levelConfig.max;
      } else if (config.type === "lower" && levelConfig.min !== undefined) {
        condition = "<";
        value = levelConfig.min;
      } else if (config.type === "range") {
        if (levelConfig.min === levelConfig.max) {
          condition = "=";
          value = levelConfig.min;
        } else if (levelConfig.max !== undefined) {
          condition = "范围";
          value = `${levelConfig.min || 0} ~ ${levelConfig.max}`;
        }
      }
      
      return condition && value !== "" ? `${condition} ${value}` : "-";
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
            type: "info",
            secondary: true,
            class: "mr-2",
            onClick: () => handleTestRule(targetId),
          },
          { default: () => "测试" }
        ),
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
    
    // 处理分页响应格式
    let deviceRules = [];
    if (Array.isArray(deviceRulesRes.data)) {
      deviceRules = deviceRulesRes.data;
    } else if (deviceRulesRes.data?.items) {
      deviceRules = deviceRulesRes.data.items;
    } else if (deviceRulesRes.data?.data) {
      deviceRules = Array.isArray(deviceRulesRes.data.data) 
        ? deviceRulesRes.data.data 
        : deviceRulesRes.data.data?.items || [];
    }

    let templateRules = [];
    if (props.deviceType) {
      const templateRes = await alarmRulesApi.list({
        device_type_code: props.deviceType,
        is_template: true,
        page_size: 100,
      });
      
      // 处理分页响应格式
      if (Array.isArray(templateRes.data)) {
        templateRules = templateRes.data;
      } else if (templateRes.data?.items) {
        templateRules = templateRes.data.items;
      } else if (templateRes.data?.data) {
        templateRules = Array.isArray(templateRes.data.data) 
          ? templateRes.data.data 
          : templateRes.data.data?.items || [];
      }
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
    message.error("加载报警规则失败");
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
  
  // 从新格式的 threshold_config 中提取条件和阈值
  let condition = ">";
  let threshold = 0;
  
  // 获取报警级别对应的阈值配置
  const levelConfig = config[row.alarm_level] || {};
  
  if (config.type === "upper") {
    condition = ">";
    threshold = levelConfig.max || 0;
  } else if (config.type === "lower") {
    condition = "<";
    threshold = levelConfig.min || 0;
  } else if (config.type === "range") {
    if (levelConfig.min === levelConfig.max) {
      condition = "=";
      threshold = levelConfig.min || 0;
    } else {
      condition = ">";
      threshold = levelConfig.max || 0;
    }
  }
  
  ruleForm.value = {
    id: row.id,
    rule_name: row.rule_name,
    field_code: row.field_code,
    alarm_level: row.alarm_level,
    condition: condition,
    threshold: threshold,
    is_enabled: row.is_enabled,
  };
  ruleModalVisible.value = true;
};

const handleTestRule = async (id) => {
  try {
    message.loading("正在测试报警规则...", { duration: 0, key: "test-rule" });
    const response = await alarmRulesApi.testRule(id);
    message.destroyAll();
    
    // 格式化阈值显示
    let thresholdText = "";
    const thresholdValue = response.data?.threshold_value;
    if (thresholdValue && typeof thresholdValue === 'object') {
      if (thresholdValue.max !== undefined && thresholdValue.min !== undefined) {
        if (thresholdValue.max === thresholdValue.min) {
          thresholdText = `= ${thresholdValue.max}`;
        } else {
          thresholdText = `${thresholdValue.min} ~ ${thresholdValue.max}`;
        }
      } else if (thresholdValue.max !== undefined) {
        thresholdText = `> ${thresholdValue.max}`;
      } else if (thresholdValue.min !== undefined) {
        thresholdText = `< ${thresholdValue.min}`;
      }
    } else {
      thresholdText = thresholdValue;
    }
    
    if (response.data?.triggered) {
      message.success(`测试完成：触发${response.data.level}级报警！当前值 ${response.data.current_value}，阈值 ${thresholdText}`, { duration: 5000 });
    } else {
      message.info(`测试完成：未触发报警。当前值 ${response.data.current_value}，阈值 ${thresholdText}`, { duration: 5000 });
    }
  } catch (error) {
    message.destroyAll();
    message.error(`测试失败: ${error.message || "未知错误"}`);
  }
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
    console.log('=== 开始保存报警规则 ===');
    console.log('ruleForm.value:', ruleForm.value);
    console.log('props.deviceCode:', props.deviceCode);
    console.log('props.deviceType:', props.deviceType);
    
    // 构建符合后端要求的 threshold_config 格式
    const thresholdConfig = {
      type: "upper", // 默认类型，根据条件判断
      [ruleForm.value.alarm_level]: {} // 使用当前报警级别
    };

    // 根据条件设置阈值类型和值
    const condition = ruleForm.value.condition;
    const threshold = ruleForm.value.threshold;

    if (condition === '>' || condition === '>=') {
      thresholdConfig.type = "upper";
      thresholdConfig[ruleForm.value.alarm_level] = { max: threshold };
    } else if (condition === '<' || condition === '<=') {
      thresholdConfig.type = "lower";
      thresholdConfig[ruleForm.value.alarm_level] = { min: threshold };
    } else if (condition === '=') {
      thresholdConfig.type = "range";
      thresholdConfig[ruleForm.value.alarm_level] = { min: threshold, max: threshold };
    } else if (condition === '!=') {
      thresholdConfig.type = "range";
      thresholdConfig[ruleForm.value.alarm_level] = { min: threshold - 0.01, max: threshold + 0.01 };
    }

    const data = {
      rule_name: ruleForm.value.rule_name,
      device_code: props.deviceCode,
      device_type_code: props.deviceType,
      field_code: ruleForm.value.field_code,
      alarm_level: ruleForm.value.alarm_level,
      threshold_config: thresholdConfig,
      is_enabled: ruleForm.value.is_enabled,
    };

    const field = fieldOptions.value.find((f) => f.value === data.field_code);
    if (field) {
      // 从label中提取纯名称 "名称 (Code)"
      const nameMatch = field.label.match(/^(.*)\s\(/);
      data.field_name = nameMatch ? nameMatch[1] : field.label;
    }

    if (ruleModalAction.value === "add") {
      // 生成唯一的 rule_code（必需字段）
      const timestamp = Date.now();
      data.rule_code = `${props.deviceType}_${data.field_code}_${timestamp}`;
      
      console.log('创建报警规则，发送数据:', JSON.stringify(data, null, 2));
      console.log('threshold_config:', data.threshold_config);
      
      const response = await alarmRulesApi.create(data);
      console.log('创建成功，响应:', response);
      message.success("创建规则成功");
    } else {
      console.log('更新报警规则，发送数据:', JSON.stringify(data, null, 2));
      await alarmRulesApi.update(ruleForm.value.id, data);
      message.success("更新规则成功");
    }

    ruleModalVisible.value = false;
    loadRules();
  } catch (error) {
    console.error("保存规则失败:", error);
    message.error(`保存规则失败: ${error.message || "未知错误"}`);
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
