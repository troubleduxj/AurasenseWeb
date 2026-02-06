<template>
  <n-drawer
    v-model:show="showDrawer"
    :width="900"
    placement="right"
    :mask-closable="false"
  >
    <n-drawer-content closable>
      <template #header>
        <div class="drawer-header">
          <span class="drawer-title">逻辑编排器</span>
          <n-tag v-if="currentFlow" type="info" size="small">
            {{ currentFlow.name }}
          </n-tag>
        </div>
      </template>

      <div class="logic-editor">
        <!-- 流程列表 -->
        <div v-if="!currentFlow" class="flow-list">
          <div class="flow-list-header">
            <span>逻辑流程</span>
            <n-button size="small" type="primary" @click="handleCreateFlow">
              <template #icon>
                <n-icon><AddOutline /></n-icon>
              </template>
              新建流程
            </n-button>
          </div>

          <div v-if="flows.length === 0" class="flow-empty">
            <n-icon size="48" color="#999">
              <GitBranchOutline />
            </n-icon>
            <p>暂无逻辑流程</p>
            <n-button type="primary" @click="handleCreateFlow">
              创建第一个流程
            </n-button>
          </div>

          <div v-else class="flow-cards">
            <div
              v-for="flow in flows"
              :key="flow.id"
              class="flow-card"
              @click="handleEditFlow(flow)"
            >
              <div class="flow-card-header">
                <n-icon size="20" color="#18a058">
                  <GitBranchOutline />
                </n-icon>
                <span class="flow-name">{{ flow.name }}</span>
                <n-switch
                  v-model:value="flow.isActive"
                  size="small"
                  @click.stop
                  @update:value="handleToggleFlow(flow)"
                />
              </div>
              <div class="flow-card-desc">
                {{ flow.description || '暂无描述' }}
              </div>
              <div class="flow-card-meta">
                <span>{{ flow.nodes.length }} 个节点</span>
                <span>{{ flow.connections.length }} 个连接</span>
              </div>
              <div class="flow-card-actions">
                <n-button text size="small" @click.stop="handleDuplicateFlow(flow)">
                  <n-icon><CopyOutline /></n-icon>
                </n-button>
                <n-button text size="small" type="error" @click.stop="handleDeleteFlow(flow)">
                  <n-icon><TrashOutline /></n-icon>
                </n-button>
              </div>
            </div>
          </div>
        </div>

        <!-- 流程编辑器 -->
        <div v-else class="flow-editor">
          <div class="editor-toolbar">
            <n-button text @click="handleBackToList">
              <template #icon>
                <n-icon><ArrowBackOutline /></n-icon>
              </template>
              返回列表
            </n-button>
            <div class="toolbar-actions">
              <n-button size="small" @click="handleTestFlow">
                <template #icon>
                  <n-icon><PlayOutline /></n-icon>
                </template>
                测试运行
              </n-button>
              <n-button size="small" type="primary" @click="handleSaveFlow">
                <template #icon>
                  <n-icon><SaveOutline /></n-icon>
                </template>
                保存
              </n-button>
            </div>
          </div>

          <!-- 节点工具箱 -->
          <div class="editor-sidebar">
            <div class="sidebar-title">节点</div>
            <div class="node-palette">
              <div
                v-for="nodeType in nodeTypes"
                :key="nodeType.type"
                class="node-item"
                draggable="true"
                @dragstart="handleNodeDragStart($event, nodeType)"
              >
                <n-icon :color="nodeType.color">
                  <component :is="nodeType.icon" />
                </n-icon>
                <span>{{ nodeType.label }}</span>
              </div>
            </div>
          </div>

          <!-- 画布区域 -->
          <div
            class="editor-canvas"
            @drop="handleCanvasDrop"
            @dragover.prevent
          >
            <!-- 简化的流程图展示 -->
            <div class="canvas-content">
              <div
                v-for="node in currentFlow.nodes"
                :key="node.id"
                class="canvas-node"
                :class="{ selected: selectedNodeId === node.id }"
                :style="{
                  left: `${node.position.x}px`,
                  top: `${node.position.y}px`,
                }"
                @click="handleSelectNode(node)"
                @mousedown="handleNodeMouseDown($event, node)"
              >
                <div class="node-icon" :style="{ backgroundColor: getNodeColor(node.type) }">
                  <n-icon color="#fff">
                    <component :is="getNodeIcon(node.type)" />
                  </n-icon>
                </div>
                <div class="node-label">{{ node.name }}</div>
              </div>

              <!-- 连接线 -->
              <svg class="canvas-connections">
                <path
                  v-for="conn in currentFlow.connections"
                  :key="conn.id"
                  :d="getConnectionPath(conn)"
                  class="connection-line"
                  :class="{ selected: selectedConnectionId === conn.id }"
                  @click="handleSelectConnection(conn)"
                />
              </svg>
            </div>
          </div>

          <!-- 属性面板 -->
          <div v-if="selectedNode" class="editor-properties">
            <div class="properties-title">节点属性</div>
            <n-form label-placement="top" size="small">
              <n-form-item label="名称">
                <n-input v-model:value="selectedNode.name" />
              </n-form-item>
              <n-form-item label="描述">
                <n-input
                  v-model:value="selectedNode.description"
                  type="textarea"
                  :rows="2"
                />
              </n-form-item>

              <!-- 动作节点配置 -->
              <template v-if="selectedNode.type === 'action'">
                <n-form-item label="动作类型">
                  <n-select
                    v-model:value="selectedNode.config.actionType"
                    :options="actionTypeOptions"
                  />
                </n-form-item>
                <!-- 根据动作类型显示不同配置 -->
              </template>

              <!-- 条件节点配置 -->
              <template v-if="selectedNode.type === 'condition'">
                <n-form-item label="条件表达式">
                  <n-input
                    v-model:value="selectedNode.config.condition"
                    type="textarea"
                    :rows="3"
                    placeholder="${variables.count} > 10"
                  />
                </n-form-item>
              </template>

              <!-- 延迟节点配置 -->
              <template v-if="selectedNode.type === 'delay'">
                <n-form-item label="延迟时间">
                  <n-input-number
                    v-model:value="selectedNode.config.delay"
                    :min="100"
                    :step="100"
                  >
                    <template #suffix>毫秒</template>
                  </n-input-number>
                </n-form-item>
              </template>
            </n-form>

            <n-button
              v-if="selectedNode.type !== 'start' && selectedNode.type !== 'end'"
              type="error"
              block
              @click="handleDeleteNode"
            >
              删除节点
            </n-button>
          </div>
        </div>
      </div>

      <template #footer>
        <n-space justify="end">
          <n-button @click="handleClose">关闭</n-button>
        </n-space>
      </template>
    </n-drawer-content>
  </n-drawer>

  <!-- 创建流程对话框 -->
  <n-modal
    v-model:show="showCreateDialog"
    preset="dialog"
    title="新建逻辑流程"
    positive-text="创建"
    negative-text="取消"
    @positive-click="handleConfirmCreate"
  >
    <n-form label-placement="left" label-width="80">
      <n-form-item label="流程名称">
        <n-input v-model:value="newFlowName" placeholder="请输入流程名称" />
      </n-form-item>
      <n-form-item label="描述">
        <n-input
          v-model:value="newFlowDesc"
          type="textarea"
          :rows="3"
          placeholder="可选"
        />
      </n-form-item>
    </n-form>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import type { Component } from 'vue';
import {
  NDrawer,
  NDrawerContent,
  NButton,
  NIcon,
  NTag,
  NSwitch,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSelect,
  NSpace,
  NModal,
  useMessage,
  useDialog,
} from 'naive-ui';
import {
  AddOutline,
  GitBranchOutline,
  CopyOutline,
  TrashOutline,
  ArrowBackOutline,
  PlayOutline,
  SaveOutline,
  // Node icons
  PlayCircleOutline,
  StopCircleOutline,
  GitCompareOutline,
  FlashOutline,
  TimeOutline,
  RepeatOutline,
  GitMergeOutline,
  DocumentOutline,
} from '@vicons/ionicons5';
import type { LogicFlow, LogicNode, LogicConnection, LogicNodeType } from '../../composables/useLogicOrchestrator';

const props = defineProps<{
  visible: boolean;
  flows: LogicFlow[];
  pageId: string;
}>();

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'update:flows', flows: LogicFlow[]): void;
  (e: 'save'): void;
}>();

const message = useMessage();
const dialog = useDialog();

const showDrawer = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value),
});

// 当前编辑的流程
const currentFlow = ref<LogicFlow | null>(null);

// 选中的节点和连接
const selectedNodeId = ref<string | null>(null);
const selectedConnectionId = ref<string | null>(null);

// 创建流程对话框
const showCreateDialog = ref(false);
const newFlowName = ref('');
const newFlowDesc = ref('');

// 拖拽状态
const draggingNodeType = ref<LogicNodeType | null>(null);

// 节点类型定义
const nodeTypes = [
  { type: 'action' as LogicNodeType, label: '动作', icon: FlashOutline, color: '#18a058' },
  { type: 'condition' as LogicNodeType, label: '条件', icon: GitCompareOutline, color: '#f0a020' },
  { type: 'delay' as LogicNodeType, label: '延迟', icon: TimeOutline, color: '#2080f0' },
  { type: 'loop' as LogicNodeType, label: '循环', icon: RepeatOutline, color: '#8a2be2' },
  { type: 'parallel' as LogicNodeType, label: '并行', icon: GitMergeOutline, color: '#e88080' },
  { type: 'subflow' as LogicNodeType, label: '子流程', icon: DocumentOutline, color: '#666' },
];

// 动作类型选项
const actionTypeOptions = [
  { label: '设置变量', value: 'setVariable' },
  { label: 'API 调用', value: 'api' },
  { label: '自定义代码', value: 'code' },
  { label: '消息提示', value: 'message' },
];

// 选中的节点
const selectedNode = computed(() => {
  if (!currentFlow.value || !selectedNodeId.value) return null;
  return currentFlow.value.nodes.find(n => n.id === selectedNodeId.value);
});

// 获取节点图标
function getNodeIcon(type: LogicNodeType): Component {
  const iconMap: Record<LogicNodeType, Component> = {
    start: PlayCircleOutline,
    end: StopCircleOutline,
    action: FlashOutline,
    condition: GitCompareOutline,
    delay: TimeOutline,
    loop: RepeatOutline,
    parallel: GitMergeOutline,
    subflow: DocumentOutline,
  };
  return iconMap[type] || FlashOutline;
}

// 获取节点颜色
function getNodeColor(type: LogicNodeType): string {
  const colorMap: Record<LogicNodeType, string> = {
    start: '#18a058',
    end: '#d03050',
    action: '#18a058',
    condition: '#f0a020',
    delay: '#2080f0',
    loop: '#8a2be2',
    parallel: '#e88080',
    subflow: '#666',
  };
  return colorMap[type] || '#666';
}

// 获取连接路径
function getConnectionPath(conn: LogicConnection): string {
  if (!currentFlow.value) return '';
  
  const sourceNode = currentFlow.value.nodes.find(n => n.id === conn.sourceId);
  const targetNode = currentFlow.value.nodes.find(n => n.id === conn.targetId);
  
  if (!sourceNode || !targetNode) return '';
  
  const sx = sourceNode.position.x + 60;
  const sy = sourceNode.position.y + 20;
  const tx = targetNode.position.x;
  const ty = targetNode.position.y + 20;
  
  const mx = (sx + tx) / 2;
  
  return `M ${sx} ${sy} C ${mx} ${sy}, ${mx} ${ty}, ${tx} ${ty}`;
}

// 生成唯一ID
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

// 创建流程
function handleCreateFlow() {
  newFlowName.value = '';
  newFlowDesc.value = '';
  showCreateDialog.value = true;
}

function handleConfirmCreate() {
  if (!newFlowName.value.trim()) {
    message.warning('请输入流程名称');
    return false;
  }
  
  const newFlow: LogicFlow = {
    id: generateId(),
    name: newFlowName.value,
    pageId: props.pageId,
    description: newFlowDesc.value,
    nodes: [
      {
        id: generateId(),
        type: 'start',
        name: '开始',
        position: { x: 100, y: 150 },
        config: {},
      },
      {
        id: generateId(),
        type: 'end',
        name: '结束',
        position: { x: 500, y: 150 },
        config: {},
      },
    ],
    connections: [],
    variables: [],
    isActive: true,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };
  
  emit('update:flows', [...props.flows, newFlow]);
  message.success('流程创建成功');
  return true;
}

// 编辑流程
function handleEditFlow(flow: LogicFlow) {
  currentFlow.value = JSON.parse(JSON.stringify(flow));
  selectedNodeId.value = null;
  selectedConnectionId.value = null;
}

// 返回列表
function handleBackToList() {
  currentFlow.value = null;
}

// 切换流程状态
function handleToggleFlow(flow: LogicFlow) {
  const newFlows = props.flows.map(f =>
    f.id === flow.id ? { ...f, isActive: flow.isActive } : f
  );
  emit('update:flows', newFlows);
}

// 复制流程
function handleDuplicateFlow(flow: LogicFlow) {
  const newFlow: LogicFlow = {
    ...JSON.parse(JSON.stringify(flow)),
    id: generateId(),
    name: `${flow.name} (复制)`,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };
  
  emit('update:flows', [...props.flows, newFlow]);
  message.success('流程复制成功');
}

// 删除流程
function handleDeleteFlow(flow: LogicFlow) {
  dialog.warning({
    title: '确认删除',
    content: `确定要删除流程 "${flow.name}" 吗？`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: () => {
      const newFlows = props.flows.filter(f => f.id !== flow.id);
      emit('update:flows', newFlows);
      message.success('流程已删除');
    },
  });
}

// 保存流程
function handleSaveFlow() {
  if (!currentFlow.value) return;
  
  const newFlows = props.flows.map(f =>
    f.id === currentFlow.value!.id
      ? { ...currentFlow.value!, updatedAt: new Date().toISOString() }
      : f
  );
  emit('update:flows', newFlows);
  emit('save');
  message.success('流程已保存');
}

// 测试流程
function handleTestFlow() {
  message.info('测试运行功能开发中...');
}

// 节点拖拽
function handleNodeDragStart(event: DragEvent, nodeType: typeof nodeTypes[0]) {
  draggingNodeType.value = nodeType.type;
  event.dataTransfer?.setData('nodeType', nodeType.type);
}

// 画布放置
function handleCanvasDrop(event: DragEvent) {
  if (!currentFlow.value || !draggingNodeType.value) return;
  
  const rect = (event.target as HTMLElement).getBoundingClientRect();
  const x = event.clientX - rect.left - 30;
  const y = event.clientY - rect.top - 20;
  
  const nodeType = nodeTypes.find(n => n.type === draggingNodeType.value);
  if (!nodeType) return;
  
  const newNode: LogicNode = {
    id: generateId(),
    type: draggingNodeType.value,
    name: nodeType.label,
    position: { x, y },
    config: {},
  };
  
  currentFlow.value.nodes.push(newNode);
  draggingNodeType.value = null;
}

// 选择节点
function handleSelectNode(node: LogicNode) {
  selectedNodeId.value = node.id;
  selectedConnectionId.value = null;
}

// 选择连接
function handleSelectConnection(conn: LogicConnection) {
  selectedConnectionId.value = conn.id;
  selectedNodeId.value = null;
}

// 节点拖动
let dragStartPos = { x: 0, y: 0 };
let dragNode: LogicNode | null = null;

function handleNodeMouseDown(event: MouseEvent, node: LogicNode) {
  if (node.type === 'start' || node.type === 'end') return;
  
  dragStartPos = { x: event.clientX, y: event.clientY };
  dragNode = node;
  
  document.addEventListener('mousemove', handleNodeMouseMove);
  document.addEventListener('mouseup', handleNodeMouseUp);
}

function handleNodeMouseMove(event: MouseEvent) {
  if (!dragNode) return;
  
  const dx = event.clientX - dragStartPos.x;
  const dy = event.clientY - dragStartPos.y;
  
  dragNode.position.x += dx;
  dragNode.position.y += dy;
  
  dragStartPos = { x: event.clientX, y: event.clientY };
}

function handleNodeMouseUp() {
  dragNode = null;
  document.removeEventListener('mousemove', handleNodeMouseMove);
  document.removeEventListener('mouseup', handleNodeMouseUp);
}

// 删除节点
function handleDeleteNode() {
  if (!currentFlow.value || !selectedNodeId.value) return;
  
  const node = currentFlow.value.nodes.find(n => n.id === selectedNodeId.value);
  if (!node || node.type === 'start' || node.type === 'end') return;
  
  currentFlow.value.nodes = currentFlow.value.nodes.filter(n => n.id !== selectedNodeId.value);
  currentFlow.value.connections = currentFlow.value.connections.filter(
    c => c.sourceId !== selectedNodeId.value && c.targetId !== selectedNodeId.value
  );
  
  selectedNodeId.value = null;
}

// 关闭
function handleClose() {
  showDrawer.value = false;
  currentFlow.value = null;
}
</script>

<style scoped>
.drawer-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.drawer-title {
  font-size: 16px;
  font-weight: 500;
}

.logic-editor {
  height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;
}

/* 流程列表 */
.flow-list {
  padding: 16px;
}

.flow-list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  font-weight: 500;
}

.flow-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: var(--n-text-color-3);
}

.flow-empty p {
  margin: 16px 0;
}

.flow-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.flow-card {
  padding: 16px;
  border: 1px solid var(--n-border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.flow-card:hover {
  border-color: var(--n-primary-color);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.flow-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.flow-name {
  flex: 1;
  font-weight: 500;
}

.flow-card-desc {
  font-size: 12px;
  color: var(--n-text-color-3);
  margin-bottom: 8px;
}

.flow-card-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--n-text-color-3);
  margin-bottom: 8px;
}

.flow-card-actions {
  display: flex;
  justify-content: flex-end;
  gap: 4px;
}

/* 流程编辑器 */
.flow-editor {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.editor-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 16px;
  border-bottom: 1px solid var(--n-divider-color);
}

.toolbar-actions {
  display: flex;
  gap: 8px;
}

.editor-sidebar {
  position: absolute;
  left: 0;
  top: 50px;
  width: 120px;
  padding: 12px;
  background: var(--n-color);
  border-right: 1px solid var(--n-divider-color);
  z-index: 10;
}

.sidebar-title {
  font-size: 12px;
  font-weight: 500;
  margin-bottom: 12px;
  color: var(--n-text-color-3);
}

.node-palette {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.node-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
  cursor: grab;
  font-size: 12px;
  transition: all 0.2s;
}

.node-item:hover {
  border-color: var(--n-primary-color);
  background: var(--n-color-embedded);
}

.editor-canvas {
  flex: 1;
  position: relative;
  margin-left: 120px;
  background: 
    linear-gradient(90deg, var(--n-border-color) 1px, transparent 1px),
    linear-gradient(var(--n-border-color) 1px, transparent 1px);
  background-size: 20px 20px;
  overflow: hidden;
}

.canvas-content {
  position: relative;
  width: 100%;
  height: 100%;
}

.canvas-node {
  position: absolute;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--n-color);
  border: 2px solid var(--n-border-color);
  border-radius: 8px;
  cursor: move;
  user-select: none;
  transition: border-color 0.2s;
}

.canvas-node:hover {
  border-color: var(--n-primary-color);
}

.canvas-node.selected {
  border-color: var(--n-primary-color);
  box-shadow: 0 0 0 2px var(--n-primary-color-hover);
}

.node-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.node-label {
  font-size: 12px;
  white-space: nowrap;
}

.canvas-connections {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.connection-line {
  fill: none;
  stroke: var(--n-border-color);
  stroke-width: 2;
  pointer-events: stroke;
  cursor: pointer;
}

.connection-line:hover,
.connection-line.selected {
  stroke: var(--n-primary-color);
}

.editor-properties {
  position: absolute;
  right: 0;
  top: 50px;
  width: 240px;
  height: calc(100% - 50px);
  padding: 16px;
  background: var(--n-color);
  border-left: 1px solid var(--n-divider-color);
  overflow-y: auto;
}

.properties-title {
  font-size: 12px;
  font-weight: 500;
  margin-bottom: 16px;
  color: var(--n-text-color-3);
}
</style>
