/**
 * 事件绑定 Composable
 * 管理组件事件绑定和动作执行
 */
import { ref, reactive, computed, watch } from 'vue';
import { useMessage, useDialog } from 'naive-ui';
import { useRouter } from 'vue-router';
import type {
  EventBinding,
  EventAction,
  ActionType,
  ActionConfig,
  ApiActionConfig,
  NavigateActionConfig,
  ModalActionConfig,
  MessageActionConfig,
  SetVariableActionConfig,
  LogicActionConfig,
  CodeActionConfig,
  RefreshActionConfig,
  EmitActionConfig,
  EventContext,
  ActionResult,
  PageVariable,
  ComponentEvent,
  COMPONENT_EVENTS,
} from '../types/event-binding';

/** 生成唯一ID */
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

/** 解析表达式中的变量 */
function parseExpression(expression: string, context: EventContext): any {
  if (typeof expression !== 'string') return expression;
  
  // 简单的变量替换 ${variable}
  const result = expression.replace(/\$\{([^}]+)\}/g, (_, path) => {
    const parts = path.split('.');
    let value: any = context;
    
    for (const part of parts) {
      if (value === undefined || value === null) return '';
      if (part === 'event') value = context.event;
      else if (part === 'page') value = context.pageVariables;
      else if (part === 'global') value = context.globalVariables;
      else value = value[part];
    }
    
    return value !== undefined ? String(value) : '';
  });
  
  return result;
}

/** 深度解析对象中的表达式 */
function parseObjectExpressions(obj: any, context: EventContext): any {
  if (obj === null || obj === undefined) return obj;
  if (typeof obj === 'string') return parseExpression(obj, context);
  if (Array.isArray(obj)) return obj.map(item => parseObjectExpressions(item, context));
  if (typeof obj === 'object') {
    const result: Record<string, any> = {};
    for (const [key, value] of Object.entries(obj)) {
      result[key] = parseObjectExpressions(value, context);
    }
    return result;
  }
  return obj;
}

export function useEventBinding() {
  const message = useMessage();
  const dialog = useDialog();
  const router = useRouter();
  
  // 事件绑定列表
  const bindings = ref<EventBinding[]>([]);
  
  // 页面变量
  const pageVariables = reactive<Record<string, any>>({});
  
  // 全局变量
  const globalVariables = reactive<Record<string, any>>({});
  
  // 组件引用
  const componentRefs = reactive<Record<string, any>>({});
  
  // 事件监听器
  const eventListeners = new Map<string, Set<(data: any) => void>>();
  
  // 当前执行状态
  const executing = ref(false);
  
  // ==================== 绑定管理 ====================
  
  /** 添加事件绑定 */
  function addBinding(componentId: string, eventName: string): EventBinding {
    const binding: EventBinding = {
      id: generateId(),
      componentId,
      eventName,
      actions: [],
      enabled: true,
    };
    bindings.value.push(binding);
    return binding;
  }
  
  /** 更新事件绑定 */
  function updateBinding(bindingId: string, updates: Partial<EventBinding>): void {
    const index = bindings.value.findIndex(b => b.id === bindingId);
    if (index !== -1) {
      bindings.value[index] = { ...bindings.value[index], ...updates };
    }
  }
  
  /** 删除事件绑定 */
  function removeBinding(bindingId: string): void {
    const index = bindings.value.findIndex(b => b.id === bindingId);
    if (index !== -1) {
      bindings.value.splice(index, 1);
    }
  }
  
  /** 获取组件的事件绑定 */
  function getComponentBindings(componentId: string): EventBinding[] {
    return bindings.value.filter(b => b.componentId === componentId);
  }
  
  /** 获取特定事件的绑定 */
  function getEventBinding(componentId: string, eventName: string): EventBinding | undefined {
    return bindings.value.find(b => b.componentId === componentId && b.eventName === eventName);
  }
  
  // ==================== 动作管理 ====================
  
  /** 添加动作到绑定 */
  function addAction(bindingId: string, actionType: ActionType): EventAction {
    const binding = bindings.value.find(b => b.id === bindingId);
    if (!binding) throw new Error(`Binding ${bindingId} not found`);
    
    const action: EventAction = {
      id: generateId(),
      type: actionType,
      config: createDefaultConfig(actionType),
      order: binding.actions.length,
      enabled: true,
    };
    
    binding.actions.push(action);
    return action;
  }
  
  /** 更新动作 */
  function updateAction(bindingId: string, actionId: string, updates: Partial<EventAction>): void {
    const binding = bindings.value.find(b => b.id === bindingId);
    if (!binding) return;
    
    const actionIndex = binding.actions.findIndex(a => a.id === actionId);
    if (actionIndex !== -1) {
      binding.actions[actionIndex] = { ...binding.actions[actionIndex], ...updates };
    }
  }
  
  /** 删除动作 */
  function removeAction(bindingId: string, actionId: string): void {
    const binding = bindings.value.find(b => b.id === bindingId);
    if (!binding) return;
    
    const actionIndex = binding.actions.findIndex(a => a.id === actionId);
    if (actionIndex !== -1) {
      binding.actions.splice(actionIndex, 1);
      // 重新排序
      binding.actions.forEach((a, i) => a.order = i);
    }
  }
  
  /** 移动动作顺序 */
  function moveAction(bindingId: string, actionId: string, direction: 'up' | 'down'): void {
    const binding = bindings.value.find(b => b.id === bindingId);
    if (!binding) return;
    
    const actionIndex = binding.actions.findIndex(a => a.id === actionId);
    if (actionIndex === -1) return;
    
    const newIndex = direction === 'up' ? actionIndex - 1 : actionIndex + 1;
    if (newIndex < 0 || newIndex >= binding.actions.length) return;
    
    const [action] = binding.actions.splice(actionIndex, 1);
    binding.actions.splice(newIndex, 0, action);
    binding.actions.forEach((a, i) => a.order = i);
  }
  
  /** 创建默认配置 */
  function createDefaultConfig(type: ActionType): ActionConfig {
    switch (type) {
      case 'api':
        return { type: 'api', method: 'GET', url: '' } as ApiActionConfig;
      case 'navigate':
        return { type: 'navigate', navigateType: 'push', path: '' } as NavigateActionConfig;
      case 'modal':
        return { type: 'modal', modalType: 'dialog', title: '' } as ModalActionConfig;
      case 'message':
        return { type: 'message', messageType: 'info', content: '', duration: 3000 } as MessageActionConfig;
      case 'setVariable':
        return { type: 'setVariable', variableName: '', scope: 'page', value: '', valueType: 'static' } as SetVariableActionConfig;
      case 'logic':
        return { type: 'logic', flowId: '' } as LogicActionConfig;
      case 'code':
        return { type: 'code', code: '', async: false } as CodeActionConfig;
      case 'refresh':
        return { type: 'refresh', target: 'component' } as RefreshActionConfig;
      case 'emit':
        return { type: 'emit', eventName: '' } as EmitActionConfig;
      default:
        return { type } as ActionConfig;
    }
  }
  
  // ==================== 变量管理 ====================
  
  /** 设置页面变量 */
  function setPageVariable(name: string, value: any): void {
    pageVariables[name] = value;
  }
  
  /** 获取页面变量 */
  function getPageVariable(name: string): any {
    return pageVariables[name];
  }
  
  /** 设置全局变量 */
  function setGlobalVariable(name: string, value: any): void {
    globalVariables[name] = value;
  }
  
  /** 获取全局变量 */
  function getGlobalVariable(name: string): any {
    return globalVariables[name];
  }
  
  /** 注册组件引用 */
  function registerComponentRef(componentId: string, ref: any): void {
    componentRefs[componentId] = ref;
  }
  
  /** 注销组件引用 */
  function unregisterComponentRef(componentId: string): void {
    delete componentRefs[componentId];
  }
  
  // ==================== 事件执行 ====================
  
  /** 触发事件 */
  async function triggerEvent(componentId: string, eventName: string, eventData?: any): Promise<void> {
    const binding = getEventBinding(componentId, eventName);
    if (!binding || !binding.enabled) return;
    
    const context: EventContext = {
      event: eventData,
      componentId,
      pageVariables: { ...pageVariables },
      globalVariables: { ...globalVariables },
      componentRefs,
    };
    
    await executeActions(binding.actions, context);
  }
  
  /** 执行动作列表 */
  async function executeActions(actions: EventAction[], context: EventContext): Promise<void> {
    executing.value = true;
    
    try {
      const sortedActions = [...actions].sort((a, b) => a.order - b.order);
      
      for (const action of sortedActions) {
        if (!action.enabled) continue;
        
        const result = await executeAction(action, context);
        
        if (!result.continue) break;
        
        // 更新上下文中的变量
        context.pageVariables = { ...pageVariables };
        context.globalVariables = { ...globalVariables };
      }
    } finally {
      executing.value = false;
    }
  }
  
  /** 执行单个动作 */
  async function executeAction(action: EventAction, context: EventContext): Promise<ActionResult> {
    try {
      switch (action.type) {
        case 'api':
          return await executeApiAction(action.config as ApiActionConfig, context);
        case 'navigate':
          return await executeNavigateAction(action.config as NavigateActionConfig, context);
        case 'modal':
          return await executeModalAction(action.config as ModalActionConfig, context);
        case 'message':
          return executeMessageAction(action.config as MessageActionConfig, context);
        case 'setVariable':
          return executeSetVariableAction(action.config as SetVariableActionConfig, context);
        case 'code':
          return await executeCodeAction(action.config as CodeActionConfig, context);
        case 'refresh':
          return executeRefreshAction(action.config as RefreshActionConfig, context);
        case 'emit':
          return executeEmitAction(action.config as EmitActionConfig, context);
        case 'logic':
          return await executeLogicAction(action.config as LogicActionConfig, context);
        default:
          return { success: false, error: `Unknown action type: ${action.type}`, continue: true };
      }
    } catch (error: any) {
      console.error(`Action execution error:`, error);
      return { success: false, error: error.message, continue: true };
    }
  }
  
  /** 执行 API 调用 */
  async function executeApiAction(config: ApiActionConfig, context: EventContext): Promise<ActionResult> {
    const parsedConfig = parseObjectExpressions(config, context) as ApiActionConfig;
    
    try {
      const response = await fetch(parsedConfig.url, {
        method: parsedConfig.method,
        headers: {
          'Content-Type': 'application/json',
          ...parsedConfig.headers,
        },
        body: parsedConfig.body ? JSON.stringify(parsedConfig.body) : undefined,
      });
      
      const data = await response.json();
      
      if (parsedConfig.resultVariable) {
        setPageVariable(parsedConfig.resultVariable, data);
      }
      
      if (response.ok) {
        if (parsedConfig.onSuccess?.length) {
          await executeActions(parsedConfig.onSuccess, { ...context, event: data });
        }
        return { success: true, data, continue: true };
      } else {
        if (parsedConfig.onError?.length) {
          await executeActions(parsedConfig.onError, { ...context, event: data });
        }
        return { success: false, error: data.message || 'API call failed', continue: true };
      }
    } catch (error: any) {
      if (parsedConfig.onError?.length) {
        await executeActions(parsedConfig.onError, { ...context, event: { error: error.message } });
      }
      return { success: false, error: error.message, continue: true };
    }
  }
  
  /** 执行页面跳转 */
  async function executeNavigateAction(config: NavigateActionConfig, context: EventContext): Promise<ActionResult> {
    const parsedConfig = parseObjectExpressions(config, context) as NavigateActionConfig;
    
    switch (parsedConfig.navigateType) {
      case 'push':
        await router.push({
          path: parsedConfig.path,
          params: parsedConfig.params,
          query: parsedConfig.query,
        });
        break;
      case 'replace':
        await router.replace({
          path: parsedConfig.path,
          params: parsedConfig.params,
          query: parsedConfig.query,
        });
        break;
      case 'back':
        router.back();
        break;
      case 'external':
        if (parsedConfig.newWindow) {
          window.open(parsedConfig.url, '_blank');
        } else {
          window.location.href = parsedConfig.url || '';
        }
        break;
    }
    
    return { success: true, continue: true };
  }
  
  /** 执行弹窗 */
  async function executeModalAction(config: ModalActionConfig, context: EventContext): Promise<ActionResult> {
    const parsedConfig = parseObjectExpressions(config, context) as ModalActionConfig;
    
    return new Promise((resolve) => {
      if (parsedConfig.modalType === 'confirm') {
        dialog.warning({
          title: parsedConfig.title || '确认',
          content: parsedConfig.content,
          positiveText: parsedConfig.confirmText || '确定',
          negativeText: parsedConfig.cancelText || '取消',
          onPositiveClick: async () => {
            if (parsedConfig.onConfirm?.length) {
              await executeActions(parsedConfig.onConfirm, context);
            }
            resolve({ success: true, continue: true });
          },
          onNegativeClick: async () => {
            if (parsedConfig.onCancel?.length) {
              await executeActions(parsedConfig.onCancel, context);
            }
            resolve({ success: true, continue: true });
          },
        });
      } else {
        // dialog 和 drawer 需要通过组件实现
        // 这里简化处理，使用 dialog
        dialog.info({
          title: parsedConfig.title,
          content: parsedConfig.content,
          positiveText: '确定',
          onPositiveClick: () => {
            resolve({ success: true, continue: true });
          },
        });
      }
    });
  }
  
  /** 执行消息提示 */
  function executeMessageAction(config: MessageActionConfig, context: EventContext): ActionResult {
    const parsedConfig = parseObjectExpressions(config, context) as MessageActionConfig;
    
    const options = {
      content: parsedConfig.content,
      duration: parsedConfig.duration || 3000,
      closable: parsedConfig.closable,
    };
    
    switch (parsedConfig.messageType) {
      case 'success':
        message.success(options.content, options);
        break;
      case 'error':
        message.error(options.content, options);
        break;
      case 'warning':
        message.warning(options.content, options);
        break;
      case 'info':
        message.info(options.content, options);
        break;
      case 'loading':
        message.loading(options.content, options);
        break;
    }
    
    return { success: true, continue: true };
  }
  
  /** 执行设置变量 */
  function executeSetVariableAction(config: SetVariableActionConfig, context: EventContext): ActionResult {
    let value: any;
    
    switch (config.valueType) {
      case 'static':
        value = config.value;
        break;
      case 'expression':
        value = parseExpression(config.value, context);
        break;
      case 'fromEvent':
        value = context.event;
        break;
    }
    
    if (config.scope === 'page') {
      setPageVariable(config.variableName, value);
    } else {
      setGlobalVariable(config.variableName, value);
    }
    
    return { success: true, continue: true };
  }
  
  /** 执行自定义代码 */
  async function executeCodeAction(config: CodeActionConfig, context: EventContext): Promise<ActionResult> {
    try {
      // 创建沙箱环境
      const sandbox = {
        event: context.event,
        page: context.pageVariables,
        global: context.globalVariables,
        components: context.componentRefs,
        setPageVariable,
        setGlobalVariable,
        console: {
          log: (...args: any[]) => console.log('[UserCode]', ...args),
          warn: (...args: any[]) => console.warn('[UserCode]', ...args),
          error: (...args: any[]) => console.error('[UserCode]', ...args),
        },
      };
      
      // 构建函数
      const fn = config.async
        ? new Function(...Object.keys(sandbox), `return (async () => { ${config.code} })()`)
        : new Function(...Object.keys(sandbox), config.code);
      
      const result = await fn(...Object.values(sandbox));
      
      return { success: true, data: result, continue: true };
    } catch (error: any) {
      console.error('Code execution error:', error);
      return { success: false, error: error.message, continue: true };
    }
  }
  
  /** 执行刷新数据 */
  function executeRefreshAction(config: RefreshActionConfig, context: EventContext): ActionResult {
    switch (config.target) {
      case 'component':
        if (config.componentId && componentRefs[config.componentId]?.refresh) {
          componentRefs[config.componentId].refresh();
        }
        break;
      case 'page':
        // 触发页面刷新事件
        emitEvent('page:refresh', {});
        break;
      case 'dataView':
        // 触发 DataView 刷新事件
        emitEvent('dataView:refresh', { code: config.dataViewCode });
        break;
    }
    
    return { success: true, continue: true };
  }
  
  /** 执行触发事件 */
  function executeEmitAction(config: EmitActionConfig, context: EventContext): ActionResult {
    const parsedConfig = parseObjectExpressions(config, context) as EmitActionConfig;
    emitEvent(parsedConfig.eventName, parsedConfig.payload, parsedConfig.targetComponentId);
    return { success: true, continue: true };
  }
  
  /** 执行逻辑流程 */
  async function executeLogicAction(config: LogicActionConfig, context: EventContext): Promise<ActionResult> {
    // 这里需要与 workflow-design 模块集成
    // 暂时返回成功
    console.log('Execute logic flow:', config.flowId, config.inputs);
    return { success: true, continue: true };
  }
  
  // ==================== 事件总线 ====================
  
  /** 订阅事件 */
  function onEvent(eventName: string, handler: (data: any) => void): () => void {
    if (!eventListeners.has(eventName)) {
      eventListeners.set(eventName, new Set());
    }
    eventListeners.get(eventName)!.add(handler);
    
    // 返回取消订阅函数
    return () => {
      eventListeners.get(eventName)?.delete(handler);
    };
  }
  
  /** 发送事件 */
  function emitEvent(eventName: string, data: any, targetComponentId?: string): void {
    const listeners = eventListeners.get(eventName);
    if (listeners) {
      listeners.forEach(handler => {
        try {
          handler({ ...data, targetComponentId });
        } catch (error) {
          console.error(`Event handler error for ${eventName}:`, error);
        }
      });
    }
  }
  
  // ==================== 序列化 ====================
  
  /** 导出绑定配置 */
  function exportBindings(): EventBinding[] {
    return JSON.parse(JSON.stringify(bindings.value));
  }
  
  /** 导入绑定配置 */
  function importBindings(data: EventBinding[]): void {
    bindings.value = data;
  }
  
  /** 清空所有绑定 */
  function clearBindings(): void {
    bindings.value = [];
  }
  
  return {
    // 状态
    bindings,
    pageVariables,
    globalVariables,
    executing,
    
    // 绑定管理
    addBinding,
    updateBinding,
    removeBinding,
    getComponentBindings,
    getEventBinding,
    
    // 动作管理
    addAction,
    updateAction,
    removeAction,
    moveAction,
    createDefaultConfig,
    
    // 变量管理
    setPageVariable,
    getPageVariable,
    setGlobalVariable,
    getGlobalVariable,
    registerComponentRef,
    unregisterComponentRef,
    
    // 事件执行
    triggerEvent,
    executeActions,
    executeAction,
    
    // 事件总线
    onEvent,
    emitEvent,
    
    // 序列化
    exportBindings,
    importBindings,
    clearBindings,
  };
}

export default useEventBinding;
