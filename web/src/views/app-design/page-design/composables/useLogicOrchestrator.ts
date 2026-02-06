/**
 * 逻辑编排器 Composable
 * 集成 workflow-design 模块，提供页面逻辑流程管理
 */
import { ref, reactive, computed } from 'vue';

/** 逻辑流程节点类型 */
export type LogicNodeType =
  | 'start'
  | 'end'
  | 'condition'
  | 'action'
  | 'loop'
  | 'parallel'
  | 'delay'
  | 'subflow';

/** 逻辑流程节点 */
export interface LogicNode {
  /** 节点ID */
  id: string;
  /** 节点类型 */
  type: LogicNodeType;
  /** 节点名称 */
  name: string;
  /** 节点位置 */
  position: { x: number; y: number };
  /** 节点配置 */
  config: Record<string, any>;
  /** 节点描述 */
  description?: string;
}

/** 逻辑流程连接 */
export interface LogicConnection {
  /** 连接ID */
  id: string;
  /** 源节点ID */
  sourceId: string;
  /** 源端口 */
  sourcePort?: string;
  /** 目标节点ID */
  targetId: string;
  /** 目标端口 */
  targetPort?: string;
  /** 连接标签 */
  label?: string;
  /** 条件表达式（用于条件分支） */
  condition?: string;
}

/** 逻辑流程 */
export interface LogicFlow {
  /** 流程ID */
  id: string;
  /** 流程名称 */
  name: string;
  /** 关联页面ID */
  pageId: string;
  /** 流程描述 */
  description?: string;
  /** 节点列表 */
  nodes: LogicNode[];
  /** 连接列表 */
  connections: LogicConnection[];
  /** 变量定义 */
  variables?: LogicVariable[];
  /** 是否激活 */
  isActive: boolean;
  /** 创建时间 */
  createdAt?: string;
  /** 更新时间 */
  updatedAt?: string;
}

/** 逻辑变量 */
export interface LogicVariable {
  /** 变量名 */
  name: string;
  /** 变量类型 */
  type: 'string' | 'number' | 'boolean' | 'object' | 'array';
  /** 默认值 */
  defaultValue?: any;
  /** 描述 */
  description?: string;
}

/** 流程执行上下文 */
export interface FlowExecutionContext {
  /** 输入参数 */
  inputs: Record<string, any>;
  /** 变量 */
  variables: Record<string, any>;
  /** 页面变量 */
  pageVariables: Record<string, any>;
  /** 全局变量 */
  globalVariables: Record<string, any>;
  /** 组件引用 */
  componentRefs: Record<string, any>;
}

/** 节点执行结果 */
export interface NodeExecutionResult {
  /** 是否成功 */
  success: boolean;
  /** 输出数据 */
  output?: any;
  /** 错误信息 */
  error?: string;
  /** 下一个节点ID（用于条件分支） */
  nextNodeId?: string;
}

/** 生成唯一ID */
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

export function useLogicOrchestrator(pageId: string) {
  // 页面逻辑流程列表
  const flows = ref<LogicFlow[]>([]);
  
  // 当前编辑的流程
  const currentFlow = ref<LogicFlow | null>(null);
  
  // 执行状态
  const executing = ref(false);
  const executionLog = ref<string[]>([]);
  
  // ==================== 流程管理 ====================
  
  /** 创建新流程 */
  function createFlow(name: string, description?: string): LogicFlow {
    const flow: LogicFlow = {
      id: generateId(),
      name,
      pageId,
      description,
      nodes: [
        {
          id: generateId(),
          type: 'start',
          name: '开始',
          position: { x: 100, y: 100 },
          config: {},
        },
        {
          id: generateId(),
          type: 'end',
          name: '结束',
          position: { x: 400, y: 100 },
          config: {},
        },
      ],
      connections: [],
      variables: [],
      isActive: true,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    
    flows.value.push(flow);
    return flow;
  }
  
  /** 更新流程 */
  function updateFlow(flowId: string, updates: Partial<LogicFlow>): void {
    const index = flows.value.findIndex(f => f.id === flowId);
    if (index !== -1) {
      flows.value[index] = {
        ...flows.value[index],
        ...updates,
        updatedAt: new Date().toISOString(),
      };
    }
  }
  
  /** 删除流程 */
  function deleteFlow(flowId: string): void {
    const index = flows.value.findIndex(f => f.id === flowId);
    if (index !== -1) {
      flows.value.splice(index, 1);
    }
  }
  
  /** 复制流程 */
  function duplicateFlow(flowId: string): LogicFlow | null {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return null;
    
    const newFlow: LogicFlow = {
      ...JSON.parse(JSON.stringify(flow)),
      id: generateId(),
      name: `${flow.name} (复制)`,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };
    
    // 重新生成节点和连接的ID
    const idMap = new Map<string, string>();
    newFlow.nodes.forEach(node => {
      const newId = generateId();
      idMap.set(node.id, newId);
      node.id = newId;
    });
    newFlow.connections.forEach(conn => {
      conn.id = generateId();
      conn.sourceId = idMap.get(conn.sourceId) || conn.sourceId;
      conn.targetId = idMap.get(conn.targetId) || conn.targetId;
    });
    
    flows.value.push(newFlow);
    return newFlow;
  }
  
  /** 获取流程 */
  function getFlow(flowId: string): LogicFlow | undefined {
    return flows.value.find(f => f.id === flowId);
  }
  
  // ==================== 节点管理 ====================
  
  /** 添加节点 */
  function addNode(flowId: string, node: Omit<LogicNode, 'id'>): LogicNode | null {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return null;
    
    const newNode: LogicNode = {
      ...node,
      id: generateId(),
    };
    
    flow.nodes.push(newNode);
    flow.updatedAt = new Date().toISOString();
    return newNode;
  }
  
  /** 更新节点 */
  function updateNode(flowId: string, nodeId: string, updates: Partial<LogicNode>): void {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return;
    
    const nodeIndex = flow.nodes.findIndex(n => n.id === nodeId);
    if (nodeIndex !== -1) {
      flow.nodes[nodeIndex] = { ...flow.nodes[nodeIndex], ...updates };
      flow.updatedAt = new Date().toISOString();
    }
  }
  
  /** 删除节点 */
  function deleteNode(flowId: string, nodeId: string): void {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return;
    
    // 不能删除开始和结束节点
    const node = flow.nodes.find(n => n.id === nodeId);
    if (node && (node.type === 'start' || node.type === 'end')) return;
    
    // 删除节点
    flow.nodes = flow.nodes.filter(n => n.id !== nodeId);
    
    // 删除相关连接
    flow.connections = flow.connections.filter(
      c => c.sourceId !== nodeId && c.targetId !== nodeId
    );
    
    flow.updatedAt = new Date().toISOString();
  }
  
  // ==================== 连接管理 ====================
  
  /** 添加连接 */
  function addConnection(
    flowId: string,
    sourceId: string,
    targetId: string,
    options?: { label?: string; condition?: string }
  ): LogicConnection | null {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return null;
    
    // 检查是否已存在相同连接
    const exists = flow.connections.some(
      c => c.sourceId === sourceId && c.targetId === targetId
    );
    if (exists) return null;
    
    const connection: LogicConnection = {
      id: generateId(),
      sourceId,
      targetId,
      ...options,
    };
    
    flow.connections.push(connection);
    flow.updatedAt = new Date().toISOString();
    return connection;
  }
  
  /** 删除连接 */
  function deleteConnection(flowId: string, connectionId: string): void {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow) return;
    
    flow.connections = flow.connections.filter(c => c.id !== connectionId);
    flow.updatedAt = new Date().toISOString();
  }
  
  // ==================== 流程执行 ====================
  
  /** 执行流程 */
  async function executeFlow(
    flowId: string,
    context: Partial<FlowExecutionContext> = {}
  ): Promise<any> {
    const flow = flows.value.find(f => f.id === flowId);
    if (!flow || !flow.isActive) {
      throw new Error(`Flow ${flowId} not found or inactive`);
    }
    
    executing.value = true;
    executionLog.value = [];
    
    const execContext: FlowExecutionContext = {
      inputs: context.inputs || {},
      variables: {},
      pageVariables: context.pageVariables || {},
      globalVariables: context.globalVariables || {},
      componentRefs: context.componentRefs || {},
    };
    
    // 初始化变量
    flow.variables?.forEach(v => {
      execContext.variables[v.name] = v.defaultValue;
    });
    
    try {
      log(`开始执行流程: ${flow.name}`);
      
      // 找到开始节点
      const startNode = flow.nodes.find(n => n.type === 'start');
      if (!startNode) {
        throw new Error('Flow has no start node');
      }
      
      // 从开始节点执行
      const result = await executeFromNode(flow, startNode.id, execContext);
      
      log(`流程执行完成`);
      return result;
    } catch (error: any) {
      log(`流程执行错误: ${error.message}`);
      throw error;
    } finally {
      executing.value = false;
    }
  }
  
  /** 从指定节点开始执行 */
  async function executeFromNode(
    flow: LogicFlow,
    nodeId: string,
    context: FlowExecutionContext
  ): Promise<any> {
    const node = flow.nodes.find(n => n.id === nodeId);
    if (!node) {
      throw new Error(`Node ${nodeId} not found`);
    }
    
    log(`执行节点: ${node.name} (${node.type})`);
    
    // 执行节点
    const result = await executeNode(node, context);
    
    if (!result.success) {
      throw new Error(result.error || 'Node execution failed');
    }
    
    // 如果是结束节点，返回结果
    if (node.type === 'end') {
      return result.output;
    }
    
    // 找到下一个节点
    let nextNodeId = result.nextNodeId;
    if (!nextNodeId) {
      const connection = flow.connections.find(c => c.sourceId === nodeId);
      nextNodeId = connection?.targetId;
    }
    
    if (nextNodeId) {
      return executeFromNode(flow, nextNodeId, context);
    }
    
    return result.output;
  }
  
  /** 执行单个节点 */
  async function executeNode(
    node: LogicNode,
    context: FlowExecutionContext
  ): Promise<NodeExecutionResult> {
    switch (node.type) {
      case 'start':
        return { success: true, output: context.inputs };
        
      case 'end':
        return { success: true, output: context.variables };
        
      case 'action':
        return executeActionNode(node, context);
        
      case 'condition':
        return executeConditionNode(node, context);
        
      case 'delay':
        return executeDelayNode(node, context);
        
      case 'loop':
        return executeLoopNode(node, context);
        
      default:
        return { success: true };
    }
  }
  
  /** 执行动作节点 */
  async function executeActionNode(
    node: LogicNode,
    context: FlowExecutionContext
  ): Promise<NodeExecutionResult> {
    const { actionType, ...config } = node.config;
    
    try {
      switch (actionType) {
        case 'setVariable':
          context.variables[config.variableName] = evaluateExpression(
            config.value,
            context
          );
          return { success: true };
          
        case 'api':
          const response = await fetch(config.url, {
            method: config.method || 'GET',
            headers: { 'Content-Type': 'application/json' },
            body: config.body ? JSON.stringify(config.body) : undefined,
          });
          const data = await response.json();
          if (config.resultVariable) {
            context.variables[config.resultVariable] = data;
          }
          return { success: true, output: data };
          
        case 'code':
          const fn = new Function(
            'context',
            'variables',
            'page',
            'global',
            config.code
          );
          const result = await fn(
            context,
            context.variables,
            context.pageVariables,
            context.globalVariables
          );
          return { success: true, output: result };
          
        default:
          return { success: true };
      }
    } catch (error: any) {
      return { success: false, error: error.message };
    }
  }
  
  /** 执行条件节点 */
  function executeConditionNode(
    node: LogicNode,
    context: FlowExecutionContext
  ): NodeExecutionResult {
    const { condition, trueNodeId, falseNodeId } = node.config;
    
    try {
      const result = evaluateExpression(condition, context);
      return {
        success: true,
        nextNodeId: result ? trueNodeId : falseNodeId,
      };
    } catch (error: any) {
      return { success: false, error: error.message };
    }
  }
  
  /** 执行延迟节点 */
  async function executeDelayNode(
    node: LogicNode,
    context: FlowExecutionContext
  ): Promise<NodeExecutionResult> {
    const { delay = 1000 } = node.config;
    await new Promise(resolve => setTimeout(resolve, delay));
    return { success: true };
  }
  
  /** 执行循环节点 */
  async function executeLoopNode(
    node: LogicNode,
    context: FlowExecutionContext
  ): Promise<NodeExecutionResult> {
    // 简化实现，实际需要更复杂的循环逻辑
    return { success: true };
  }
  
  /** 计算表达式 */
  function evaluateExpression(expression: string, context: FlowExecutionContext): any {
    if (typeof expression !== 'string') return expression;
    
    // 简单的变量替换
    const result = expression.replace(/\$\{([^}]+)\}/g, (_, path) => {
      const parts = path.split('.');
      let value: any = context;
      
      for (const part of parts) {
        if (value === undefined || value === null) return '';
        if (part === 'variables') value = context.variables;
        else if (part === 'page') value = context.pageVariables;
        else if (part === 'global') value = context.globalVariables;
        else if (part === 'inputs') value = context.inputs;
        else value = value[part];
      }
      
      return value !== undefined ? String(value) : '';
    });
    
    // 尝试解析为 JSON
    try {
      return JSON.parse(result);
    } catch {
      return result;
    }
  }
  
  /** 记录日志 */
  function log(message: string): void {
    const timestamp = new Date().toISOString();
    executionLog.value.push(`[${timestamp}] ${message}`);
    console.log(`[LogicOrchestrator] ${message}`);
  }
  
  // ==================== 序列化 ====================
  
  /** 导出流程 */
  function exportFlows(): LogicFlow[] {
    return JSON.parse(JSON.stringify(flows.value));
  }
  
  /** 导入流程 */
  function importFlows(data: LogicFlow[]): void {
    flows.value = data.filter(f => f.pageId === pageId);
  }
  
  /** 清空流程 */
  function clearFlows(): void {
    flows.value = [];
  }
  
  // ==================== 编辑器集成 ====================
  
  /** 打开流程编辑器 */
  function openFlowEditor(flowId: string): void {
    currentFlow.value = flows.value.find(f => f.id === flowId) || null;
  }
  
  /** 关闭流程编辑器 */
  function closeFlowEditor(): void {
    currentFlow.value = null;
  }
  
  /** 保存当前流程 */
  function saveCurrentFlow(): void {
    if (currentFlow.value) {
      updateFlow(currentFlow.value.id, currentFlow.value);
    }
  }
  
  return {
    // 状态
    flows,
    currentFlow,
    executing,
    executionLog,
    
    // 流程管理
    createFlow,
    updateFlow,
    deleteFlow,
    duplicateFlow,
    getFlow,
    
    // 节点管理
    addNode,
    updateNode,
    deleteNode,
    
    // 连接管理
    addConnection,
    deleteConnection,
    
    // 流程执行
    executeFlow,
    
    // 序列化
    exportFlows,
    importFlows,
    clearFlows,
    
    // 编辑器集成
    openFlowEditor,
    closeFlowEditor,
    saveCurrentFlow,
  };
}

export default useLogicOrchestrator;
