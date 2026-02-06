<template>
  <n-modal
    v-model:show="showModal"
    preset="card"
    :title="isPublished ? '更新发布' : '发布页面'"
    style="width: 600px"
    :bordered="false"
    class="publish-dialog"
  >
    <template #header-extra>
      <n-tag v-if="isPublished" type="success" size="small" :bordered="false">
        <template #icon>
          <n-icon><CheckmarkCircleIcon /></n-icon>
        </template>
        已发布
      </n-tag>
    </template>

    <n-spin :show="loading">
      <n-form
        ref="formRef"
        :model="publishConfig"
        :rules="formRules"
        label-placement="left"
        label-width="100"
        require-mark-placement="right-hanging"
      >
        <!-- 路由路径 -->
        <n-form-item label="路由路径" path="routePath">
          <div class="route-path-input-wrapper">
            <n-input-group>
              <n-input-group-label class="route-prefix">/custom/</n-input-group-label>
              <n-input
                v-model:value="publishConfig.routePath"
                placeholder="page-name"
                :status="routePathStatus"
                :loading="validatingRoutePath"
                @blur="validateRoutePathUniqueness"
                @input="onRoutePathInput"
              />
              <n-tooltip trigger="hover">
                <template #trigger>
                  <n-button
                    quaternary
                    type="primary"
                    @click="generateRoutePathFromName"
                  >
                    <template #icon>
                      <n-icon><RefreshIcon /></n-icon>
                    </template>
                  </n-button>
                </template>
                从页面名称生成路由路径
              </n-tooltip>
            </n-input-group>
          </div>
          <template #feedback>
            <div class="route-path-feedback">
              <div class="route-preview">
                <n-icon size="12" class="mr-1"><LinkIcon /></n-icon>
                <span>完整路径: </span>
                <code class="route-code">/custom/{{ publishConfig.routePath || 'page-name' }}</code>
              </div>
              <div v-if="routePathError" class="route-error">
                <n-icon size="12" class="mr-1"><WarningIcon /></n-icon>
                {{ routePathError }}
              </div>
              <div v-else-if="routePathValid" class="route-valid">
                <n-icon size="12" class="mr-1"><CheckmarkIcon /></n-icon>
                路由路径可用
              </div>
            </div>
          </template>
        </n-form-item>

        <!-- 路由路径格式说明 -->
        <n-collapse-transition :show="showRouteHelp">
          <n-alert type="info" :bordered="false" class="mb-4" closable @close="showRouteHelp = false">
            <template #header>路由路径格式说明</template>
            <ul class="text-xs space-y-1 list-disc pl-4">
              <li>只能包含小写字母、数字、连字符(-)和下划线(_)</li>
              <li>建议使用连字符分隔单词，如: <code>my-page-name</code></li>
              <li>路由路径在系统中必须唯一</li>
              <li>发布后可通过 <code>/custom/您的路径</code> 访问页面</li>
            </ul>
          </n-alert>
        </n-collapse-transition>

        <!-- 所属菜单 -->
        <n-form-item label="所属菜单" path="menuParentId">
          <n-tree-select
            v-model:value="publishConfig.menuParentId"
            :options="menuTreeOptions"
            placeholder="选择父级菜单"
            clearable
            :loading="loadingMenuTree"
            key-field="id"
            label-field="name"
            children-field="children"
            default-expand-all
            :render-label="renderMenuTreeLabel"
            filterable
            class="menu-tree-select"
          />
          <template #feedback>
            <span v-if="selectedMenuPath" class="text-xs text-gray-400">
              <n-icon size="12" class="mr-1"><FolderIcon /></n-icon>
              {{ selectedMenuPath }}
            </span>
          </template>
        </n-form-item>

        <!-- 菜单名称 -->
        <n-form-item label="菜单名称" path="menuName">
          <n-input
            v-model:value="publishConfig.menuName"
            placeholder="请输入菜单显示名称"
          />
        </n-form-item>

        <!-- 菜单图标 -->
        <n-form-item label="菜单图标" path="menuIcon">
          <IconPicker v-model:value="publishConfig.menuIcon" />
        </n-form-item>

        <!-- 菜单排序 -->
        <n-form-item label="菜单排序" path="menuOrder">
          <n-input-number
            v-model:value="publishConfig.menuOrder"
            :min="0"
            :max="999"
            placeholder="排序号"
            class="w-full"
          />
        </n-form-item>

        <!-- 访问权限 -->
        <n-form-item label="访问权限" path="roleIds">
          <div class="permission-config-wrapper">
            <!-- 权限模式选择 -->
            <n-radio-group
              v-model:value="permissionMode"
              class="permission-mode-group"
              @update:value="onPermissionModeChange"
            >
              <n-space>
                <n-radio value="all">
                  <div class="permission-radio-label">
                    <n-icon size="14" class="mr-1"><GlobeIcon /></n-icon>
                    <span>所有角色可访问</span>
                  </div>
                </n-radio>
                <n-radio value="selected">
                  <div class="permission-radio-label">
                    <n-icon size="14" class="mr-1"><LockClosedIcon /></n-icon>
                    <span>指定角色可访问</span>
                  </div>
                </n-radio>
              </n-space>
            </n-radio-group>

            <!-- 角色选择器 -->
            <n-collapse-transition :show="permissionMode === 'selected'">
              <div class="role-selector-container">
                <n-transfer
                  v-model:value="publishConfig.roleIds"
                  :options="roleTransferOptions"
                  source-title="可选角色"
                  target-title="已选角色"
                  :source-filterable="true"
                  :target-filterable="true"
                  source-filter-placeholder="搜索角色..."
                  target-filter-placeholder="搜索角色..."
                  class="role-transfer"
                />
                <!-- 快捷操作 -->
                <div class="role-quick-actions">
                  <n-button size="tiny" quaternary @click="selectAllRoles">
                    <template #icon>
                      <n-icon><CheckboxIcon /></n-icon>
                    </template>
                    全选
                  </n-button>
                  <n-button size="tiny" quaternary @click="clearAllRoles">
                    <template #icon>
                      <n-icon><CloseIcon /></n-icon>
                    </template>
                    清空
                  </n-button>
                </div>
              </div>
            </n-collapse-transition>

            <!-- 权限说明 -->
            <div class="permission-info">
              <n-icon size="12" class="mr-1"><InformationCircleIcon /></n-icon>
              <span v-if="permissionMode === 'all'" class="text-xs text-gray-400">
                所有登录用户都可以访问此页面
              </span>
              <span v-else-if="publishConfig.roleIds.length === 0" class="text-xs text-warning">
                请至少选择一个角色，否则没有用户可以访问此页面
              </span>
              <span v-else class="text-xs text-gray-400">
                已选择 {{ publishConfig.roleIds.length }} 个角色可访问此页面
              </span>
            </div>
          </div>
        </n-form-item>
      </n-form>

      <!-- 发布状态信息 -->
      <n-alert v-if="isPublished && publishStatus" type="info" :bordered="false" class="mt-4">
        <template #header>当前发布信息</template>
        <div class="text-sm space-y-1">
          <div>路由路径: {{ publishStatus.route_path }}</div>
          <div>发布版本: v{{ publishStatus.published_version }}</div>
          <div v-if="publishStatus.published_at">
            发布时间: {{ formatDateTime(publishStatus.published_at) }}
          </div>
        </div>
      </n-alert>
    </n-spin>

    <template #footer>
      <n-space justify="space-between" class="w-full">
        <div>
          <n-button
            v-if="isPublished"
            type="error"
            ghost
            :loading="unpublishing"
            @click="handleUnpublish"
          >
            取消发布
          </n-button>
        </div>
        <n-space>
          <n-button @click="handleClose">取消</n-button>
          <n-button
            type="primary"
            :loading="publishing"
            @click="handlePublish"
          >
            {{ isPublished ? '更新发布' : '发布' }}
          </n-button>
        </n-space>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup>
import { ref, reactive, computed, watch, h } from 'vue';
import {
  NModal,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NInputGroup,
  NInputGroupLabel,
  NTreeSelect,
  NButton,
  NSpace,
  NTag,
  NIcon,
  NAlert,
  NSpin,
  NTooltip,
  NCollapseTransition,
  NRadioGroup,
  NRadio,
  NTransfer,
  useMessage,
} from 'naive-ui';
import {
  CheckmarkCircle as CheckmarkCircleIcon,
  RefreshOutline as RefreshIcon,
  Link as LinkIcon,
  Warning as WarningIcon,
  Checkmark as CheckmarkIcon,
  Folder as FolderIcon,
  FolderOpen as FolderOpenIcon,
  Document as DocumentIcon,
  Globe as GlobeIcon,
  LockClosed as LockClosedIcon,
  InformationCircle as InformationCircleIcon,
  Checkbox as CheckboxIcon,
  Close as CloseIcon,
} from '@vicons/ionicons5';
import IconPicker from '@/components/icon/IconPicker.vue';
import { requestV2 } from '@/utils/http/v2-interceptors';

const props = defineProps({
  pageInfo: {
    type: Object,
    default: () => ({}),
  },
});

const emit = defineEmits(['published', 'unpublished']);

const message = useMessage();
const showModal = ref(false);
const formRef = ref(null);
const loading = ref(false);
const publishing = ref(false);
const unpublishing = ref(false);
const loadingMenuTree = ref(false);
const loadingRoles = ref(false);

// 发布状态
const publishStatus = ref(null);
const isPublished = computed(() => publishStatus.value?.is_published || false);

// 菜单树和角色选项
const menuTreeOptions = ref([]);
const roleOptions = ref([]);

// 权限模式: 'all' = 所有角色可访问, 'selected' = 指定角色可访问
const permissionMode = ref('all');

// 角色穿梭框选项
const roleTransferOptions = computed(() => {
  return roleOptions.value.map((role) => ({
    label: role.label,
    value: role.value,
    disabled: false,
  }));
});

// 路由路径验证状态
const validatingRoutePath = ref(false);
const routePathError = ref('');
const routePathValid = ref(false);
const showRouteHelp = ref(false);

// 路由路径状态计算
const routePathStatus = computed(() => {
  if (routePathError.value) return 'error';
  if (routePathValid.value) return 'success';
  return undefined;
});

// 计算选中菜单的路径
const selectedMenuPath = computed(() => {
  if (!publishConfig.menuParentId && publishConfig.menuParentId !== 0) {
    return '';
  }
  
  // 递归查找菜单路径
  const findMenuPath = (options, targetId, path = []) => {
    for (const option of options) {
      const currentPath = [...path, option.name];
      if (option.id === targetId) {
        return currentPath.join(' / ');
      }
      if (option.children && option.children.length > 0) {
        const result = findMenuPath(option.children, targetId, currentPath);
        if (result) return result;
      }
    }
    return null;
  };
  
  return findMenuPath(menuTreeOptions.value, publishConfig.menuParentId) || '';
});

// 渲染菜单树节点标签
const renderMenuTreeLabel = ({ option }) => {
  const isRoot = option.id === 0;
  const hasChildren = option.children && option.children.length > 0;
  
  // 选择合适的图标
  const iconComponent = isRoot 
    ? FolderOpenIcon 
    : (hasChildren ? FolderIcon : DocumentIcon);
  
  return h(
    'div',
    { 
      class: 'menu-tree-node',
      style: { 
        display: 'flex', 
        alignItems: 'center', 
        gap: '6px',
        padding: '2px 0'
      }
    },
    [
      h(NIcon, { size: 14, color: isRoot ? '#18a058' : '#666' }, () => h(iconComponent)),
      h('span', { style: { flex: 1 } }, option.name),
      option.path && !isRoot ? h(
        'span', 
        { 
          style: { 
            fontSize: '11px', 
            color: '#999',
            marginLeft: '8px'
          } 
        }, 
        option.path
      ) : null
    ]
  );
};

// 发布配置表单
const publishConfig = reactive({
  routePath: '',
  menuParentId: null,
  menuName: '',
  menuIcon: 'FileOutlined',
  menuOrder: 0,
  roleIds: [],
});

// 表单验证规则
const formRules = {
  routePath: [
    { required: true, message: '请输入路由路径', trigger: 'blur' },
    {
      pattern: /^[a-zA-Z0-9\-_]+$/,
      message: '只能包含字母、数字、连字符和下划线',
      trigger: 'blur',
    },
  ],
  menuParentId: [
    { required: true, type: 'number', message: '请选择父级菜单', trigger: 'change' },
  ],
  menuName: [
    { required: true, message: '请输入菜单名称', trigger: 'blur' },
    { max: 100, message: '菜单名称不能超过100个字符', trigger: 'blur' },
  ],
};

// 格式化日期时间
const formatDateTime = (dateStr) => {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  });
};

// 获取菜单树
const fetchMenuTree = async () => {
  loadingMenuTree.value = true;
  try {
    const res = await requestV2.get('/page-config/menu-tree');
    if (res.code === 200) {
      // 添加根目录选项
      menuTreeOptions.value = [
        { id: 0, name: '根目录', children: res.data || [] },
      ];
    }
  } catch (error) {
    console.error('获取菜单树失败:', error);
    message.error('获取菜单树失败');
  } finally {
    loadingMenuTree.value = false;
  }
};

// 获取角色列表
const fetchRoles = async () => {
  loadingRoles.value = true;
  try {
    const res = await requestV2.get('/page-config/roles');
    if (res.code === 200) {
      roleOptions.value = (res.data || []).map((role) => ({
        label: role.name,
        value: role.id,
        description: role.description,
      }));
    }
  } catch (error) {
    console.error('获取角色列表失败:', error);
    message.error('获取角色列表失败');
  } finally {
    loadingRoles.value = false;
  }
};

// 获取发布状态
const fetchPublishStatus = async () => {
  if (!props.pageInfo?.id) return;
  
  loading.value = true;
  try {
    const res = await requestV2.get(`/page-config/${props.pageInfo.id}/publish-status`);
    if (res.code === 200) {
      publishStatus.value = res.data;
      
      // 如果已发布，填充表单
      if (res.data.is_published) {
        const routePath = res.data.route_path || '';
        publishConfig.routePath = routePath.replace(/^\/custom\//, '');
        publishConfig.menuParentId = res.data.menu_info?.parent_id || 0;
        publishConfig.menuName = res.data.menu_info?.name || props.pageInfo.page_name;
        publishConfig.menuIcon = res.data.menu_info?.icon || 'FileOutlined';
        publishConfig.roleIds = (res.data.assigned_roles || []).map((r) => r.id);
        
        // 设置权限模式
        permissionMode.value = publishConfig.roleIds.length > 0 ? 'selected' : 'all';
      } else {
        // 未发布时使用默认值
        resetForm();
      }
    }
  } catch (error) {
    console.error('获取发布状态失败:', error);
  } finally {
    loading.value = false;
  }
};

// 重置表单
const resetForm = () => {
  const pageName = props.pageInfo?.page_name || '';
  const pageCode = props.pageInfo?.page_code || '';
  
  publishConfig.routePath = pageCode.toLowerCase().replace(/_/g, '-');
  publishConfig.menuParentId = null;
  publishConfig.menuName = pageName;
  publishConfig.menuIcon = 'FileOutlined';
  publishConfig.menuOrder = 0;
  publishConfig.roleIds = [];
  
  // 重置路由路径验证状态
  routePathError.value = '';
  routePathValid.value = false;
  
  // 重置权限模式
  permissionMode.value = 'all';
};

// 权限模式变更处理
const onPermissionModeChange = (mode) => {
  if (mode === 'all') {
    // 切换到"所有角色可访问"时，清空已选角色
    publishConfig.roleIds = [];
  }
};

// 全选角色
const selectAllRoles = () => {
  publishConfig.roleIds = roleOptions.value.map((role) => role.value);
};

// 清空角色选择
const clearAllRoles = () => {
  publishConfig.roleIds = [];
};

// 将中文转换为拼音（简化版，仅处理常见字符）
const convertToPinyin = (str) => {
  // 简单的中文到拼音映射（实际项目中可以使用 pinyin 库）
  // 这里只做简单的处理：移除中文，保留英文和数字
  return str
    .toLowerCase()
    .replace(/[\u4e00-\u9fa5]/g, '') // 移除中文字符
    .replace(/\s+/g, '-') // 空格转连字符
    .replace(/[^a-z0-9\-_]/g, '') // 移除其他特殊字符
    .replace(/-+/g, '-') // 多个连字符合并
    .replace(/^-|-$/g, ''); // 移除首尾连字符
};

// 从页面名称生成路由路径
const generateRoutePathFromName = () => {
  const pageName = props.pageInfo?.page_name || '';
  const pageCode = props.pageInfo?.page_code || '';
  
  // 优先使用 page_code，如果没有则尝试从 page_name 生成
  let routePath = '';
  if (pageCode) {
    routePath = pageCode.toLowerCase().replace(/_/g, '-');
  } else if (pageName) {
    routePath = convertToPinyin(pageName);
  }
  
  // 如果生成的路径为空，使用默认值
  if (!routePath) {
    routePath = `page-${Date.now()}`;
  }
  
  publishConfig.routePath = routePath;
  
  // 触发验证
  validateRoutePathUniqueness();
};

// 路由路径输入时的处理
const onRoutePathInput = () => {
  // 清除之前的验证状态
  routePathError.value = '';
  routePathValid.value = false;
  
  // 自动转换为小写并替换空格
  if (publishConfig.routePath) {
    publishConfig.routePath = publishConfig.routePath
      .toLowerCase()
      .replace(/\s+/g, '-')
      .replace(/[^a-z0-9\-_]/g, '');
  }
};

// 验证路由路径唯一性
const validateRoutePathUniqueness = async () => {
  const routePath = publishConfig.routePath;
  
  // 基本格式验证
  if (!routePath) {
    routePathError.value = '';
    routePathValid.value = false;
    return;
  }
  
  // 格式验证
  if (!/^[a-zA-Z0-9\-_]+$/.test(routePath)) {
    routePathError.value = '只能包含字母、数字、连字符和下划线';
    routePathValid.value = false;
    return;
  }
  
  // 长度验证
  if (routePath.length < 2) {
    routePathError.value = '路由路径至少需要2个字符';
    routePathValid.value = false;
    return;
  }
  
  if (routePath.length > 50) {
    routePathError.value = '路由路径不能超过50个字符';
    routePathValid.value = false;
    return;
  }
  
  // 检查是否与当前已发布的路径相同（更新时允许）
  if (isPublished.value && publishStatus.value?.route_path === `/custom/${routePath}`) {
    routePathValid.value = true;
    routePathError.value = '';
    return;
  }
  
  // 调用后端验证唯一性
  validatingRoutePath.value = true;
  try {
    const res = await requestV2.get('/page-config/validate-route-path', {
      params: {
        route_path: `/custom/${routePath}`,
        exclude_page_id: props.pageInfo?.id,
      },
    });
    
    if (res.code === 200) {
      if (res.data?.is_available) {
        routePathValid.value = true;
        routePathError.value = '';
      } else {
        routePathValid.value = false;
        routePathError.value = res.data?.message || '该路由路径已被使用';
      }
    }
  } catch (error) {
    // 如果验证接口不存在，只做本地验证
    console.warn('路由路径验证接口调用失败，跳过唯一性检查:', error);
    routePathValid.value = true;
    routePathError.value = '';
  } finally {
    validatingRoutePath.value = false;
  }
};

// 发布页面
const handlePublish = async () => {
  try {
    await formRef.value?.validate();
  } catch (errors) {
    return;
  }

  publishing.value = true;
  try {
    const data = {
      route_path: `/custom/${publishConfig.routePath}`,
      menu_parent_id: publishConfig.menuParentId,
      menu_name: publishConfig.menuName,
      menu_icon: publishConfig.menuIcon,
      menu_order: publishConfig.menuOrder,
      role_ids: publishConfig.roleIds,
    };

    const res = await requestV2.post(`/page-config/${props.pageInfo.id}/publish`, data);
    if (res.code === 200) {
      message.success(isPublished.value ? '更新发布成功' : '发布成功');
      emit('published', res.data);
      await fetchPublishStatus();
    } else {
      message.error(res.message || '发布失败');
    }
  } catch (error) {
    console.error('发布失败:', error);
    message.error(error.message || '发布失败');
  } finally {
    publishing.value = false;
  }
};

// 取消发布
const handleUnpublish = async () => {
  unpublishing.value = true;
  try {
    const res = await requestV2.post(`/page-config/${props.pageInfo.id}/unpublish`);
    if (res.code === 200) {
      message.success('取消发布成功');
      emit('unpublished');
      publishStatus.value = { is_published: false };
      resetForm();
    } else {
      message.error(res.message || '取消发布失败');
    }
  } catch (error) {
    console.error('取消发布失败:', error);
    message.error(error.message || '取消发布失败');
  } finally {
    unpublishing.value = false;
  }
};

// 关闭对话框
const handleClose = () => {
  showModal.value = false;
};

// 打开对话框
const open = async () => {
  showModal.value = true;
  await Promise.all([
    fetchMenuTree(),
    fetchRoles(),
    fetchPublishStatus(),
  ]);
};

// 监听 pageInfo 变化
watch(
  () => props.pageInfo,
  () => {
    if (showModal.value) {
      fetchPublishStatus();
    }
  },
  { deep: true }
);

defineExpose({ open });
</script>

<style scoped>
.publish-dialog :deep(.n-card__content) {
  padding: 20px 24px;
}

.publish-dialog :deep(.n-card-header) {
  padding: 16px 24px;
  border-bottom: 1px solid #eee;
}

.publish-dialog :deep(.n-card__footer) {
  padding: 12px 24px;
  border-top: 1px solid #eee;
}

.publish-dialog :deep(.n-form-item-feedback-wrapper) {
  min-height: 18px;
}

/* 路由路径输入样式 */
.route-path-input-wrapper {
  width: 100%;
}

.route-prefix {
  background-color: #f5f5f5;
  color: #666;
  font-family: monospace;
  font-size: 13px;
}

.route-path-feedback {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-top: 4px;
}

.route-preview {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #666;
}

.route-code {
  background-color: #f5f5f5;
  padding: 2px 6px;
  border-radius: 3px;
  font-family: monospace;
  font-size: 12px;
  color: #333;
  margin-left: 4px;
}

.route-error {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #e03e3e;
}

.route-valid {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: #18a058;
}

.mr-1 {
  margin-right: 4px;
}

.mb-4 {
  margin-bottom: 16px;
}

.mt-4 {
  margin-top: 16px;
}

.text-xs {
  font-size: 12px;
}

.space-y-1 > * + * {
  margin-top: 4px;
}

.list-disc {
  list-style-type: disc;
}

.pl-4 {
  padding-left: 16px;
}

.w-full {
  width: 100%;
}

/* 菜单树选择器样式 */
.menu-tree-select {
  width: 100%;
}

.menu-tree-select :deep(.n-tree-select-menu) {
  max-height: 300px;
}

.menu-tree-node {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 2px 0;
}

.text-gray-400 {
  color: #9ca3af;
}

/* 权限配置样式 */
.permission-config-wrapper {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.permission-mode-group {
  padding: 8px 0;
}

.permission-radio-label {
  display: flex;
  align-items: center;
  gap: 4px;
}

.role-selector-container {
  margin-top: 8px;
  padding: 12px;
  background-color: #f9fafb;
  border-radius: 6px;
  border: 1px solid #e5e7eb;
}

.role-transfer {
  width: 100%;
}

.role-transfer :deep(.n-transfer-list) {
  height: 200px;
}

.role-transfer :deep(.n-transfer-list-header) {
  font-size: 12px;
  padding: 8px 12px;
  background-color: #f3f4f6;
}

.role-transfer :deep(.n-transfer-list-body) {
  height: calc(100% - 40px);
}

.role-quick-actions {
  display: flex;
  gap: 8px;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid #e5e7eb;
}

.permission-info {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background-color: #f9fafb;
  border-radius: 4px;
  font-size: 12px;
}

.text-warning {
  color: #f59e0b;
}

.text-sm {
  font-size: 14px;
}
</style>
