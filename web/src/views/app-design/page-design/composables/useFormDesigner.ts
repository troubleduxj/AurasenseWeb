/**
 * 表单设计器 Composable
 * 管理表单字段、验证规则、联动规则和表单数据
 */
import { ref, reactive, computed, watch, toRaw } from 'vue';
import type {
  FormSchema,
  FormField,
  FormFieldType,
  FieldRule,
  FieldLinkage,
  FieldDataSource,
  FieldOption,
  FormRules,
  FormAction,
  FormDesignerState,
  FieldState,
  LinkageCondition,
  LinkageAction,
  FormTemplate,
} from '../types/form-schema';
import {
  createDefaultFormSchema,
  createDefaultField,
  generateFormRules,
  FIELD_CATEGORIES,
} from '../types/form-schema';

/** 生成唯一ID */
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

export function useFormDesigner() {
  // ==================== 状态 ====================
  
  /** 表单Schema */
  const schema = ref<FormSchema>(createDefaultFormSchema());
  
  /** 选中的字段ID */
  const selectedFieldId = ref<string | null>(null);
  
  /** 拖拽中的字段类型 */
  const draggingFieldType = ref<FormFieldType | null>(null);
  
  /** 表单数据 */
  const formData = reactive<Record<string, any>>({});
  
  /** 字段状态 */
  const fieldStates = reactive<Record<string, FieldState>>({});
  
  /** 验证错误 */
  const validationErrors = reactive<Record<string, string[]>>({});
  
  /** 是否预览模式 */
  const isPreview = ref(false);
  
  /** 历史记录 */
  const history = ref<FormSchema[]>([]);
  
  /** 历史索引 */
  const historyIndex = ref(-1);
  
  /** 最大历史记录数 */
  const maxHistoryLength = 50;
  
  // ==================== 计算属性 ====================
  
  /** 选中的字段 */
  const selectedField = computed(() => {
    if (!selectedFieldId.value) return null;
    return schema.value.fields.find(f => f.id === selectedFieldId.value) || null;
  });
  
  /** 排序后的字段列表 */
  const sortedFields = computed(() => {
    return [...schema.value.fields].sort((a, b) => a.order - b.order);
  });
  
  /** 可见字段列表 */
  const visibleFields = computed(() => {
    return sortedFields.value.filter(f => {
      const state = fieldStates[f.id];
      return !f.hidden && (!state || state.visible);
    });
  });
  
  /** 表单验证规则 */
  const formRules = computed(() => {
    return generateFormRules(schema.value.fields);
  });
  
  /** 是否可撤销 */
  const canUndo = computed(() => historyIndex.value > 0);
  
  /** 是否可重做 */
  const canRedo = computed(() => historyIndex.value < history.value.length - 1);
  
  // ==================== 字段管理 ====================
  
  /** 添加字段 */
  function addField(type: FormFieldType, index?: number): FormField {
    const field = createDefaultField(type);
    field.order = index ?? schema.value.fields.length;
    
    if (index !== undefined) {
      // 更新后续字段的顺序
      schema.value.fields.forEach(f => {
        if (f.order >= index) f.order++;
      });
      schema.value.fields.splice(index, 0, field);
    } else {
      schema.value.fields.push(field);
    }
    
    // 初始化字段状态
    initFieldState(field);
    
    // 初始化表单数据
    if (field.defaultValue !== undefined) {
      formData[field.name] = field.defaultValue;
    }
    
    saveHistory();
    return field;
  }
  
  /** 更新字段 */
  function updateField(fieldId: string, updates: Partial<FormField>): void {
    const index = schema.value.fields.findIndex(f => f.id === fieldId);
    if (index === -1) return;
    
    const oldField = schema.value.fields[index];
    const newField = { ...oldField, ...updates };
    
    // 如果字段名变更，更新表单数据
    if (updates.name && updates.name !== oldField.name) {
      formData[updates.name] = formData[oldField.name];
      delete formData[oldField.name];
    }
    
    schema.value.fields[index] = newField;
    saveHistory();
  }
  
  /** 删除字段 */
  function removeField(fieldId: string): void {
    const index = schema.value.fields.findIndex(f => f.id === fieldId);
    if (index === -1) return;
    
    const field = schema.value.fields[index];
    
    // 删除表单数据
    delete formData[field.name];
    
    // 删除字段状态
    delete fieldStates[field.id];
    
    // 删除验证错误
    delete validationErrors[field.name];
    
    // 删除字段
    schema.value.fields.splice(index, 1);
    
    // 更新后续字段顺序
    schema.value.fields.forEach((f, i) => {
      if (f.order > field.order) f.order--;
    });
    
    // 清除选中
    if (selectedFieldId.value === fieldId) {
      selectedFieldId.value = null;
    }
    
    saveHistory();
  }
  
  /** 移动字段 */
  function moveField(fieldId: string, newIndex: number): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field) return;
    
    const oldIndex = field.order;
    if (oldIndex === newIndex) return;
    
    // 更新所有字段的顺序
    schema.value.fields.forEach(f => {
      if (f.id === fieldId) {
        f.order = newIndex;
      } else if (oldIndex < newIndex) {
        // 向下移动
        if (f.order > oldIndex && f.order <= newIndex) {
          f.order--;
        }
      } else {
        // 向上移动
        if (f.order >= newIndex && f.order < oldIndex) {
          f.order++;
        }
      }
    });
    
    saveHistory();
  }
  
  /** 复制字段 */
  function duplicateField(fieldId: string): FormField | null {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field) return null;
    
    const newField: FormField = {
      ...JSON.parse(JSON.stringify(field)),
      id: generateId(),
      name: `${field.name}_copy`,
      label: `${field.label} (副本)`,
      order: field.order + 1,
    };
    
    // 更新后续字段顺序
    schema.value.fields.forEach(f => {
      if (f.order > field.order) f.order++;
    });
    
    schema.value.fields.push(newField);
    initFieldState(newField);
    
    saveHistory();
    return newField;
  }
  
  /** 选择字段 */
  function selectField(fieldId: string | null): void {
    selectedFieldId.value = fieldId;
  }
  
  /** 初始化字段状态 */
  function initFieldState(field: FormField): void {
    fieldStates[field.id] = {
      visible: !field.hidden,
      disabled: field.disabled || false,
      readonly: field.readonly || false,
      required: field.required || false,
      validationStatus: null,
      validationMessage: null,
      options: field.dataSource?.options,
    };
  }
  
  // ==================== 验证规则管理 ====================
  
  /** 添加验证规则 */
  function addFieldRule(fieldId: string, rule: FieldRule): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field) return;
    
    if (!field.rules) field.rules = [];
    field.rules.push(rule);
    saveHistory();
  }
  
  /** 更新验证规则 */
  function updateFieldRule(fieldId: string, ruleIndex: number, updates: Partial<FieldRule>): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field || !field.rules || !field.rules[ruleIndex]) return;
    
    field.rules[ruleIndex] = { ...field.rules[ruleIndex], ...updates };
    saveHistory();
  }
  
  /** 删除验证规则 */
  function removeFieldRule(fieldId: string, ruleIndex: number): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field || !field.rules) return;
    
    field.rules.splice(ruleIndex, 1);
    saveHistory();
  }
  
  // ==================== 联动规则管理 ====================
  
  /** 添加联动规则 */
  function addFieldLinkage(fieldId: string, linkage: Omit<FieldLinkage, 'id'>): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field) return;
    
    if (!field.linkages) field.linkages = [];
    field.linkages.push({
      ...linkage,
      id: generateId(),
    });
    saveHistory();
  }
  
  /** 更新联动规则 */
  function updateFieldLinkage(fieldId: string, linkageId: string, updates: Partial<FieldLinkage>): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field || !field.linkages) return;
    
    const linkageIndex = field.linkages.findIndex(l => l.id === linkageId);
    if (linkageIndex === -1) return;
    
    field.linkages[linkageIndex] = { ...field.linkages[linkageIndex], ...updates };
    saveHistory();
  }
  
  /** 删除联动规则 */
  function removeFieldLinkage(fieldId: string, linkageId: string): void {
    const field = schema.value.fields.find(f => f.id === fieldId);
    if (!field || !field.linkages) return;
    
    const linkageIndex = field.linkages.findIndex(l => l.id === linkageId);
    if (linkageIndex !== -1) {
      field.linkages.splice(linkageIndex, 1);
      saveHistory();
    }
  }
  
  /** 执行联动规则 */
  function executeLinkages(): void {
    for (const field of schema.value.fields) {
      if (!field.linkages?.length) continue;
      
      for (const linkage of field.linkages) {
        if (!linkage.enabled) continue;
        
        const triggerValue = formData[linkage.triggerField];
        const conditionMet = evaluateCondition(linkage.condition, triggerValue);
        
        if (conditionMet) {
          executeLinkageAction(field, linkage.action, linkage.value);
        } else {
          // 恢复默认状态
          resetLinkageAction(field, linkage.action);
        }
      }
    }
  }
  
  /** 评估联动条件 */
  function evaluateCondition(condition: LinkageCondition, value: any): boolean {
    switch (condition.type) {
      case 'equals':
        return value === condition.value;
      case 'notEquals':
        return value !== condition.value;
      case 'contains':
        return String(value).includes(String(condition.value));
      case 'notContains':
        return !String(value).includes(String(condition.value));
      case 'gt':
        return Number(value) > Number(condition.value);
      case 'gte':
        return Number(value) >= Number(condition.value);
      case 'lt':
        return Number(value) < Number(condition.value);
      case 'lte':
        return Number(value) <= Number(condition.value);
      case 'empty':
        return value === null || value === undefined || value === '' || (Array.isArray(value) && value.length === 0);
      case 'notEmpty':
        return value !== null && value !== undefined && value !== '' && !(Array.isArray(value) && value.length === 0);
      case 'expression':
        try {
          const fn = new Function('value', 'formData', `return ${condition.expression}`);
          return fn(value, formData);
        } catch {
          return false;
        }
      default:
        return false;
    }
  }
  
  /** 执行联动动作 */
  function executeLinkageAction(field: FormField, action: LinkageAction, value?: any): void {
    const state = fieldStates[field.id];
    if (!state) return;
    
    switch (action) {
      case 'show':
        state.visible = true;
        break;
      case 'hide':
        state.visible = false;
        break;
      case 'enable':
        state.disabled = false;
        break;
      case 'disable':
        state.disabled = true;
        break;
      case 'setValue':
        formData[field.name] = value;
        break;
      case 'setOptions':
        state.options = value;
        break;
      case 'setRequired':
        state.required = value ?? true;
        break;
      case 'clearValue':
        formData[field.name] = undefined;
        break;
    }
  }
  
  /** 重置联动动作 */
  function resetLinkageAction(field: FormField, action: LinkageAction): void {
    const state = fieldStates[field.id];
    if (!state) return;
    
    switch (action) {
      case 'show':
        state.visible = !field.hidden;
        break;
      case 'hide':
        state.visible = !field.hidden;
        break;
      case 'enable':
        state.disabled = field.disabled || false;
        break;
      case 'disable':
        state.disabled = field.disabled || false;
        break;
      case 'setRequired':
        state.required = field.required || false;
        break;
      case 'setOptions':
        state.options = field.dataSource?.options;
        break;
    }
  }
  
  // ==================== 表单数据管理 ====================
  
  /** 设置字段值 */
  function setFieldValue(name: string, value: any): void {
    formData[name] = value;
    executeLinkages();
  }
  
  /** 获取字段值 */
  function getFieldValue(name: string): any {
    return formData[name];
  }
  
  /** 设置表单数据 */
  function setFormData(data: Record<string, any>): void {
    Object.keys(formData).forEach(key => delete formData[key]);
    Object.assign(formData, data);
    executeLinkages();
  }
  
  /** 获取表单数据 */
  function getFormData(): Record<string, any> {
    return { ...formData };
  }
  
  /** 重置表单 */
  function resetForm(): void {
    // 重置为默认值
    for (const field of schema.value.fields) {
      formData[field.name] = field.defaultValue;
    }
    
    // 清除验证错误
    Object.keys(validationErrors).forEach(key => delete validationErrors[key]);
    
    // 重置字段状态
    for (const field of schema.value.fields) {
      initFieldState(field);
    }
    
    executeLinkages();
  }
  
  // ==================== 表单验证 ====================
  
  /** 验证单个字段 */
  async function validateField(fieldName: string): Promise<boolean> {
    const field = schema.value.fields.find(f => f.name === fieldName);
    if (!field) return true;
    
    const rules = formRules.value[fieldName];
    if (!rules?.length) return true;
    
    const value = formData[fieldName];
    const errors: string[] = [];
    
    for (const rule of rules) {
      const error = await validateRule(value, rule, field);
      if (error) errors.push(error);
    }
    
    if (errors.length > 0) {
      validationErrors[fieldName] = errors;
      if (fieldStates[field.id]) {
        fieldStates[field.id].validationStatus = 'error';
        fieldStates[field.id].validationMessage = errors[0];
      }
      return false;
    } else {
      delete validationErrors[fieldName];
      if (fieldStates[field.id]) {
        fieldStates[field.id].validationStatus = 'success';
        fieldStates[field.id].validationMessage = null;
      }
      return true;
    }
  }
  
  /** 验证整个表单 */
  async function validateForm(): Promise<boolean> {
    let isValid = true;
    
    for (const field of visibleFields.value) {
      const fieldValid = await validateField(field.name);
      if (!fieldValid) isValid = false;
    }
    
    return isValid;
  }
  
  /** 验证单条规则 */
  async function validateRule(value: any, rule: FieldRule, field: FormField): Promise<string | null> {
    // 必填验证
    if (rule.required) {
      const isEmpty = value === null || value === undefined || value === '' || 
        (Array.isArray(value) && value.length === 0);
      if (isEmpty) {
        return rule.message || `${field.label}不能为空`;
      }
    }
    
    // 如果值为空且非必填，跳过其他验证
    if (value === null || value === undefined || value === '') {
      return null;
    }
    
    // 类型验证
    if (rule.type === 'email') {
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailRegex.test(value)) {
        return rule.message || '请输入有效的邮箱地址';
      }
    }
    
    if (rule.type === 'url') {
      try {
        new URL(value);
      } catch {
        return rule.message || '请输入有效的URL';
      }
    }
    
    // 长度验证
    if (rule.min !== undefined) {
      const len = typeof value === 'string' ? value.length : (Array.isArray(value) ? value.length : Number(value));
      if (len < rule.min) {
        return rule.message || `最小长度为${rule.min}`;
      }
    }
    
    if (rule.max !== undefined) {
      const len = typeof value === 'string' ? value.length : (Array.isArray(value) ? value.length : Number(value));
      if (len > rule.max) {
        return rule.message || `最大长度为${rule.max}`;
      }
    }
    
    // 正则验证
    if (rule.pattern) {
      const regex = new RegExp(rule.pattern);
      if (!regex.test(String(value))) {
        return rule.message || '格式不正确';
      }
    }
    
    // 自定义验证器
    if (rule.validator) {
      try {
        const fn = new Function('value', 'formData', 'field', rule.validator);
        const result = fn(value, formData, field);
        if (result !== true && result !== undefined) {
          return typeof result === 'string' ? result : (rule.message || '验证失败');
        }
      } catch (e) {
        console.error('Validator error:', e);
      }
    }
    
    // 异步验证器
    if (rule.asyncValidator) {
      try {
        const fn = new Function('value', 'formData', 'field', `return (async () => { ${rule.asyncValidator} })()`);
        const result = await fn(value, formData, field);
        if (result !== true && result !== undefined) {
          return typeof result === 'string' ? result : (rule.message || '验证失败');
        }
      } catch (e) {
        console.error('Async validator error:', e);
      }
    }
    
    return null;
  }
  
  // ==================== Schema 管理 ====================
  
  /** 加载Schema */
  function loadSchema(newSchema: FormSchema): void {
    schema.value = JSON.parse(JSON.stringify(newSchema));
    
    // 初始化字段状态和表单数据
    Object.keys(fieldStates).forEach(key => delete fieldStates[key]);
    Object.keys(formData).forEach(key => delete formData[key]);
    
    for (const field of schema.value.fields) {
      initFieldState(field);
      if (field.defaultValue !== undefined) {
        formData[field.name] = field.defaultValue;
      }
    }
    
    // 清空历史
    history.value = [JSON.parse(JSON.stringify(schema.value))];
    historyIndex.value = 0;
  }
  
  /** 导出Schema */
  function exportSchema(): FormSchema {
    return JSON.parse(JSON.stringify(schema.value));
  }
  
  /** 更新Schema属性 */
  function updateSchema(updates: Partial<FormSchema>): void {
    Object.assign(schema.value, updates);
    saveHistory();
  }
  
  // ==================== 表单动作管理 ====================
  
  /** 添加表单动作 */
  function addFormAction(action: Omit<FormAction, 'id' | 'order'>): void {
    schema.value.actions.push({
      ...action,
      id: generateId(),
      order: schema.value.actions.length,
    });
    saveHistory();
  }
  
  /** 更新表单动作 */
  function updateFormAction(actionId: string, updates: Partial<FormAction>): void {
    const index = schema.value.actions.findIndex(a => a.id === actionId);
    if (index !== -1) {
      schema.value.actions[index] = { ...schema.value.actions[index], ...updates };
      saveHistory();
    }
  }
  
  /** 删除表单动作 */
  function removeFormAction(actionId: string): void {
    const index = schema.value.actions.findIndex(a => a.id === actionId);
    if (index !== -1) {
      schema.value.actions.splice(index, 1);
      saveHistory();
    }
  }
  
  // ==================== 历史记录 ====================
  
  /** 保存历史 */
  function saveHistory(): void {
    // 删除当前位置之后的历史
    history.value = history.value.slice(0, historyIndex.value + 1);
    
    // 添加新历史
    history.value.push(JSON.parse(JSON.stringify(schema.value)));
    
    // 限制历史长度
    if (history.value.length > maxHistoryLength) {
      history.value.shift();
    } else {
      historyIndex.value++;
    }
  }
  
  /** 撤销 */
  function undo(): void {
    if (!canUndo.value) return;
    historyIndex.value--;
    schema.value = JSON.parse(JSON.stringify(history.value[historyIndex.value]));
  }
  
  /** 重做 */
  function redo(): void {
    if (!canRedo.value) return;
    historyIndex.value++;
    schema.value = JSON.parse(JSON.stringify(history.value[historyIndex.value]));
  }
  
  // ==================== 预览模式 ====================
  
  /** 切换预览模式 */
  function togglePreview(): void {
    isPreview.value = !isPreview.value;
  }
  
  // ==================== 拖拽 ====================
  
  /** 开始拖拽字段 */
  function startDragField(type: FormFieldType): void {
    draggingFieldType.value = type;
  }
  
  /** 结束拖拽字段 */
  function endDragField(): void {
    draggingFieldType.value = null;
  }
  
  // ==================== 监听表单数据变化执行联动 ====================
  
  watch(formData, () => {
    executeLinkages();
  }, { deep: true });
  
  // ==================== 初始化 ====================
  
  // 初始化历史
  history.value = [JSON.parse(JSON.stringify(schema.value))];
  historyIndex.value = 0;
  
  return {
    // 状态
    schema,
    selectedFieldId,
    selectedField,
    draggingFieldType,
    formData,
    fieldStates,
    validationErrors,
    isPreview,
    sortedFields,
    visibleFields,
    formRules,
    canUndo,
    canRedo,
    
    // 字段管理
    addField,
    updateField,
    removeField,
    moveField,
    duplicateField,
    selectField,
    
    // 验证规则管理
    addFieldRule,
    updateFieldRule,
    removeFieldRule,
    
    // 联动规则管理
    addFieldLinkage,
    updateFieldLinkage,
    removeFieldLinkage,
    executeLinkages,
    
    // 表单数据管理
    setFieldValue,
    getFieldValue,
    setFormData,
    getFormData,
    resetForm,
    
    // 表单验证
    validateField,
    validateForm,
    
    // Schema 管理
    loadSchema,
    exportSchema,
    updateSchema,
    
    // 表单动作管理
    addFormAction,
    updateFormAction,
    removeFormAction,
    
    // 历史记录
    undo,
    redo,
    
    // 预览模式
    togglePreview,
    
    // 拖拽
    startDragField,
    endDragField,
  };
}

export default useFormDesigner;
