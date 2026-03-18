<template>
  <div class="datasource-manager">
    <div class="datasource-container">
      <div class="datasource-sidebar">
        <n-card :bordered="false" class="sidebar-card">
          <template #header>
            <n-space align="center">
              <n-icon :component="ServerOutline" size="18" />
              <span>数据源列表</span>
            </n-space>
          </template>
          <template #header-extra>
            <n-space>
              <n-button size="small" @click="refreshDatasources">
                <template #icon><n-icon :component="RefreshOutline" /></template>
              </n-button>
              <n-button size="small" type="primary" @click="handleAddDatasource">
                <template #icon><n-icon :component="AddOutline" /></template>
              </n-button>
            </n-space>
          </template>
          <n-space vertical :size="12">
            <n-input v-model:value="searchKeyword" placeholder="搜索数据源..." clearable size="small">
              <template #prefix><n-icon :component="SearchOutline" /></template>
            </n-input>
            <n-spin :show="treeLoading">
              <div class="tree-wrapper">
                <n-tree :data="treeData" :pattern="searchKeyword" :show-irrelevant-nodes="false" block-line selectable :selected-keys="selectedKeys" :render-prefix="renderPrefix" :render-suffix="renderSuffix" @update:selected-keys="handleSelect" />
              </div>
            </n-spin>
          </n-space>
        </n-card>
      </div>
      <div class="datasource-content">
        <n-spin :show="contentLoading">
          <n-empty v-if="!selectedNode" description="请从左侧选择一个数据源查看详情" class="empty-state">
            <template #icon><n-icon :component="ServerOutline" size="60" /></template>
          </n-empty>
          <n-card v-else-if="selectedNode.type === 'datasource'" :bordered="false">
            <template #header>
              <n-space align="center">
                <n-icon :component="getDatasourceIcon(selectedNode.datasource.datasource_type)" size="24" />
                <span class="datasource-title">{{ selectedNode.datasource.name }}</span>
                <n-tag :type="getStatusType(selectedNode.datasource.status)" size="small">{{ getStatusText(selectedNode.datasource.status) }}</n-tag>
              </n-space>
            </template>
            <template #header-extra>
              <n-space>
                <n-button
                  v-if="['tdengine', 'redis'].includes(selectedNode.datasource?.datasource_type)"
                  type="warning"
                  ghost
                  size="small"
                  :loading="syncingToEnv"
                  @click="handleSyncToEnv"
                >
                  <template #icon><n-icon :component="CloudUploadOutline" /></template>
                  同步到环境变量
                </n-button>
                <n-button type="primary" ghost size="small" :loading="testingConnection" @click="handleTestConnection">
                  <template #icon><n-icon :component="FlashOutline" /></template>测试连接
                </n-button>
                <n-button type="info" ghost size="small" @click="handleEditDatasource">
                  <template #icon><n-icon :component="CreateOutline" /></template>编辑
                </n-button>
                <n-button type="error" ghost size="small" @click="handleDeleteDatasource">
                  <template #icon><n-icon :component="TrashOutline" /></template>删除
                </n-button>
              </n-space>
            </template>
            <n-tabs type="line" animated>
              <n-tab-pane name="info" tab="基本信息">
                <n-descriptions bordered :column="2">
                  <n-descriptions-item label="数据源名称">{{ selectedNode.datasource.name }}</n-descriptions-item>
                  <n-descriptions-item label="数据源编码"><n-tag :bordered="false" size="small">{{ selectedNode.datasource.datasource_code }}</n-tag></n-descriptions-item>
                  <n-descriptions-item label="数据源类型"><n-tag :type="getDatasourceTypeTag(selectedNode.datasource.datasource_type)">{{ getDatasourceTypeLabel(selectedNode.datasource.datasource_type) }}</n-tag></n-descriptions-item>
                  <n-descriptions-item label="连接状态"><n-badge :type="selectedNode.datasource.status === 'connected' ? 'success' : 'error'" :value="getStatusText(selectedNode.datasource.status)" show-zero /></n-descriptions-item>
                  <n-descriptions-item label="主机地址">{{ selectedNode.datasource.connection_config?.host || '-' }}</n-descriptions-item>
                  <n-descriptions-item label="端口">{{ selectedNode.datasource.connection_config?.port || '-' }}</n-descriptions-item>
                  <n-descriptions-item label="数据库名">{{ selectedNode.datasource.connection_config?.database || '-' }}</n-descriptions-item>
                  <n-descriptions-item label="用户名">{{ selectedNode.datasource.connection_config?.username || '-' }}</n-descriptions-item>
                  <n-descriptions-item label="描述" :span="2">{{ selectedNode.datasource.description || '暂无描述' }}</n-descriptions-item>
                </n-descriptions>
              </n-tab-pane>
              <n-tab-pane name="tables" tab="数据表">
                <n-space vertical :size="12">
                  <n-space justify="space-between">
                    <n-input v-model:value="tableSearchKeyword" placeholder="搜索表名..." clearable style="width: 250px" />
                    <n-button type="primary" size="small" @click="handleRefreshTables"><template #icon><n-icon :component="RefreshOutline" /></template>刷新</n-button>
                  </n-space>
                  <n-data-table :columns="tableColumns" :data="filteredTables" :loading="tablesLoading" :pagination="tablePagination" :row-key="(row) => row.name" size="small" striped />
                </n-space>
              </n-tab-pane>
              <n-tab-pane v-if="selectedNode.datasource.datasource_type === 'tdengine'" name="stables" tab="超级表">
                <n-space vertical :size="12">
                  <n-select v-model:value="selectedStable" placeholder="选择超级表查看详情" :options="stableOptions" :loading="stablesLoading" style="width: 300px" @update:value="handleStableChange" clearable />
                  <n-grid v-if="selectedStable" :cols="2" :x-gap="12">
                    <n-gi>
                      <n-card size="small" title="列信息" :segmented="{ content: true }">
                        <template #header-extra><n-tag type="info" size="small">{{ stableColumns.length }} 列</n-tag></template>
                        <n-data-table :columns="stableColumnDefs" :data="stableColumns" size="small" :max-height="220" striped :bordered="false" />
                      </n-card>
                    </n-gi>
                    <n-gi>
                      <n-card size="small" title="TAG信息" :segmented="{ content: true }">
                        <template #header-extra><n-tag type="warning" size="small">{{ stableTags.length }} 个</n-tag></template>
                        <n-data-table :columns="stableTagDefs" :data="stableTags" size="small" :max-height="220" striped :bordered="false" />
                      </n-card>
                    </n-gi>
                  </n-grid>
                  <n-card v-if="selectedStable" size="small" title="子表列表" :segmented="{ content: true }">
                    <template #header-extra><n-tag type="success" size="small">共 {{ subtablePagination.itemCount }} 个</n-tag></template>
                    <n-data-table :columns="subtableColumns" :data="subtables" :loading="subtablesLoading" :pagination="subtablePagination" size="small" striped @update:page="handleSubtablePageChange" @update:page-size="handleSubtablePageSizeChange" />
                  </n-card>
                  <n-empty v-if="!selectedStable" description="请选择一个超级表查看详情" style="padding: 40px 0" />
                </n-space>
              </n-tab-pane>
            </n-tabs>
          </n-card>
        </n-spin>
      </div>
    </div>
    <n-modal v-model:show="showModal" :title="modalTitle" preset="card" style="width: 600px">
      <n-form ref="formRef" :model="formData" :rules="formRules" label-placement="left" label-width="100px">
        <n-form-item label="数据源名称" path="name"><n-input v-model:value="formData.name" placeholder="请输入数据源名称" /></n-form-item>
        <n-form-item label="数据源类型" path="datasource_type"><n-select v-model:value="formData.datasource_type" placeholder="请选择数据源类型" :options="datasourceTypeOptions" :disabled="!!formData.datasource_code" /></n-form-item>
        <n-form-item label="主机地址" path="connection_config.host"><n-input v-model:value="formData.connection_config.host" placeholder="如: localhost" /></n-form-item>
        <n-form-item label="端口" path="connection_config.port"><n-input-number v-model:value="formData.connection_config.port" :min="1" :max="65535" style="width: 100%" /></n-form-item>
        <n-form-item label="数据库名" path="connection_config.database"><n-input v-model:value="formData.connection_config.database" placeholder="请输入数据库名" /></n-form-item>
        <n-form-item label="用户名" path="connection_config.username"><n-input v-model:value="formData.connection_config.username" placeholder="请输入用户名" /></n-form-item>
        <n-form-item label="密码" path="connection_config.password"><n-input v-model:value="formData.connection_config.password" type="password" show-password-on="click" placeholder="请输入密码" /></n-form-item>
        <n-form-item label="描述" path="description"><n-input v-model:value="formData.description" type="textarea" placeholder="请输入描述" :rows="2" /></n-form-item>
      </n-form>
      <template #footer><n-space justify="end"><n-button @click="showModal = false">取消</n-button><n-button type="primary" :loading="saving" @click="handleSave">保存</n-button></n-space></template>
    </n-modal>
    <n-modal v-model:show="showColumnsModal" preset="card" style="width: 850px" :title="columnsModalTitle">
      <template #header-extra><n-tag type="info" size="small">{{ tableColumnsList.length }} 个字段</n-tag></template>
      <n-spin :show="columnsLoading"><n-data-table :columns="detailColumnDefs" :data="tableColumnsList" size="small" :max-height="450" striped :bordered="false" /></n-spin>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, h } from 'vue'
import { useMessage, useDialog, NIcon, NTag, NButton } from 'naive-ui'
import { SearchOutline, AddOutline, ServerOutline, FlashOutline, CreateOutline, TrashOutline, RefreshOutline, CloudOutline, HardwareChipOutline, LayersOutline, ListOutline, EyeOutline, CheckmarkCircleOutline, CloseCircleOutline, KeyOutline, CloudUploadOutline } from '@vicons/ionicons5'
import { datasourceApi } from '@/api/v2/datasource'

defineOptions({ name: 'DatasourceManager' })
const message = useMessage()
const dialog = useDialog()
const datasourceTypeOptions = [{ label: 'PostgreSQL', value: 'postgresql' }, { label: 'MySQL', value: 'mysql' }, { label: 'TDengine', value: 'tdengine' }, { label: 'Redis', value: 'redis' }]
const treeLoading = ref(false)
const contentLoading = ref(false)
const tablesLoading = ref(false)
const columnsLoading = ref(false)
const stablesLoading = ref(false)
const subtablesLoading = ref(false)
const saving = ref(false)
const testingConnection = ref(false)
const syncingToEnv = ref(false)
const searchKeyword = ref('')
const tableSearchKeyword = ref('')
const selectedKeys = ref([])
const selectedNode = ref(null)
const showModal = ref(false)
const showColumnsModal = ref(false)
const formRef = ref(null)
const currentTableName = ref('')
const datasources = ref([])
const treeData = ref([])
const tables = ref([])
const tableColumnsList = ref([])
const selectedStable = ref(null)
const stableOptions = ref([])
const stableColumns = ref([])
const stableTags = ref([])
const subtables = ref([])
const tablePagination = reactive({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50], itemCount: 0, prefix: ({ itemCount }) => `共 ${itemCount} 条` })
const subtablePagination = reactive({ page: 1, pageSize: 10, showSizePicker: true, pageSizes: [10, 20, 50], itemCount: 0, prefix: ({ itemCount }) => `共 ${itemCount} 条` })
const formData = reactive({ datasource_code: '', name: '', datasource_type: null, description: '', connection_config: { host: '', port: null, database: '', username: '', password: '' } })
const formRules = { name: { required: true, message: '请输入数据源名称', trigger: 'blur' }, datasource_type: { required: true, message: '请选择数据源类型', trigger: 'change' }, 'connection_config.host': { required: true, message: '请输入主机地址', trigger: 'blur' }, 'connection_config.port': { required: true, type: 'number', message: '请输入端口', trigger: 'blur' } }
const modalTitle = computed(() => formData.datasource_code ? '编辑数据源' : '添加数据源')
const columnsModalTitle = computed(() => `表结构 - ${currentTableName.value}`)
const filteredTables = computed(() => { if (!tableSearchKeyword.value) return tables.value; const keyword = tableSearchKeyword.value.toLowerCase(); return tables.value.filter(t => t.name.toLowerCase().includes(keyword)) })
const getTypeColor = (type) => { const typeStr = (type || '').toLowerCase(); if (typeStr.includes('int') || typeStr.includes('bigint') || typeStr.includes('smallint')) return 'info'; if (typeStr.includes('varchar') || typeStr.includes('char') || typeStr.includes('text') || typeStr.includes('nchar')) return 'success'; if (typeStr.includes('timestamp') || typeStr.includes('datetime') || typeStr.includes('date')) return 'warning'; if (typeStr.includes('float') || typeStr.includes('double') || typeStr.includes('decimal') || typeStr.includes('numeric')) return 'error'; if (typeStr.includes('bool')) return 'default'; if (typeStr.includes('json') || typeStr.includes('jsonb')) return 'info'; return 'default' }
const tableColumns = computed(() => [{ title: '表名', key: 'name', render: (row) => h('span', { class: 'column-name' }, row.name) }, { title: '类型', key: 'type', width: 120, render: (row) => h(NTag, { type: row.type === 'STABLE' ? 'warning' : row.type === 'BASE TABLE' ? 'info' : 'default', size: 'small', bordered: false }, () => row.type || '-') }, { title: '行数', key: 'rows', width: 100, render: (row) => h('span', { class: 'row-count' }, row.rows?.toLocaleString() || '0') }, { title: '备注', key: 'comment', ellipsis: { tooltip: true }, render: (row) => row.comment || '-' }, { title: '操作', key: 'actions', width: 100, render: (row) => h(NButton, { size: 'small', type: 'primary', ghost: true, onClick: () => handleViewColumns(row) }, { icon: () => h(NIcon, { component: EyeOutline }), default: () => '查看结构' }) }])
const detailColumnDefs = computed(() => [{ title: '列名', key: 'name', width: 180, render: (row) => h('code', { class: 'column-name-code' }, row.name) }, { title: '数据类型', key: 'type', width: 150, render: (row) => h(NTag, { type: getTypeColor(row.type), size: 'small', bordered: false }, () => row.type) }, { title: '可空', key: 'nullable', width: 80, align: 'center', render: (row) => h(NIcon, { component: row.nullable ? CheckmarkCircleOutline : CloseCircleOutline, color: row.nullable ? '#18a058' : '#d03050', size: 18 }) }, { title: '默认值', key: 'default', width: 150, ellipsis: { tooltip: true }, render: (row) => row.default ? h('code', { class: 'default-value' }, row.default) : h('span', { class: 'null-value' }, 'NULL') }, { title: '备注', key: 'comment', ellipsis: { tooltip: true }, render: (row) => row.comment || '-' }])
const stableColumnDefs = computed(() => [{ title: '列名', key: 'name', render: (row) => h('code', { class: 'column-name-code' }, row.name) }, { title: '类型', key: 'type', width: 120, render: (row) => h(NTag, { type: getTypeColor(row.type), size: 'small', bordered: false }, () => row.type) }, { title: '长度', key: 'length', width: 80, render: (row) => row.length || '-' }])
const stableTagDefs = computed(() => [{ title: 'TAG名', key: 'name', render: (row) => h('span', { class: 'tag-name' }, [h(NIcon, { component: KeyOutline, size: 14, style: { marginRight: '4px', color: '#f0a020' } }), h('code', { class: 'column-name-code' }, row.name)]) }, { title: '类型', key: 'type', width: 120, render: (row) => h(NTag, { type: getTypeColor(row.type), size: 'small', bordered: false }, () => row.type) }, { title: '长度', key: 'length', width: 80, render: (row) => row.length || '-' }])
const subtableColumns = computed(() => [{ title: '子表名', key: 'name', render: (row) => h('code', { class: 'column-name-code' }, row.name) }, { title: '所属超级表', key: 'stable_name', width: 180, render: (row) => h(NTag, { type: 'warning', size: 'small', bordered: false }, () => row.stable_name) }])
const getDatasourceIcon = (type) => { const icons = { postgresql: HardwareChipOutline, mysql: HardwareChipOutline, tdengine: LayersOutline, redis: CloudOutline }; return icons[type] || ServerOutline }
const getDatasourceTypeTag = (type) => { const tags = { postgresql: 'info', mysql: 'success', tdengine: 'warning', redis: 'error' }; return tags[type] || 'default' }
const getDatasourceTypeLabel = (type) => { const labels = { postgresql: 'PostgreSQL', mysql: 'MySQL', tdengine: 'TDengine', redis: 'Redis' }; return labels[type] || type }
const getStatusType = (status) => status === 'connected' ? 'success' : status === 'error' ? 'error' : 'warning'
const getStatusText = (status) => { const texts = { connected: '已连接', error: '连接失败', disconnected: '未连接' }; return texts[status] || '未知' }
const renderPrefix = ({ option }) => { if (option.type === 'datasource') return h(NIcon, { component: getDatasourceIcon(option.datasource?.datasource_type), size: 18 }); if (option.type === 'stable') return h(NIcon, { component: LayersOutline, size: 16, color: '#f0a020' }); if (option.type === 'table' || option.type === 'schema') return h(NIcon, { component: ListOutline, size: 16 }); return null }
const renderSuffix = ({ option }) => { if (option.type === 'datasource') { const status = option.datasource?.status; return h(NTag, { type: getStatusType(status), size: 'tiny', round: true, bordered: false }, () => getStatusText(status)) } return null }
const loadDatasources = async () => { treeLoading.value = true; try { const res = await datasourceApi.getList({ page_size: 100 }); if (res.success) { datasources.value = res.data || []; treeData.value = datasources.value.map(ds => ({ key: ds.datasource_code, label: ds.name, type: 'datasource', datasource: ds, isLeaf: true })) } } catch (e) { console.error('加载数据源失败', e); message.error('加载数据源失败') } finally { treeLoading.value = false } }
const refreshDatasources = () => { selectedNode.value = null; selectedKeys.value = []; loadDatasources() }
const handleSelect = async (keys, option) => { if (!keys.length) return; selectedKeys.value = keys; const node = option[0]; if (node.type === 'datasource') { selectedNode.value = node; await loadTables(); if (node.datasource.datasource_type === 'tdengine') await loadStableOptions() } }
const loadTables = async () => { if (!selectedNode.value?.datasource) return; tablesLoading.value = true; tables.value = []; try { const res = await datasourceApi.getTables(selectedNode.value.datasource.datasource_code); if (res.success) { tables.value = res.data || []; tablePagination.itemCount = tables.value.length } } catch (e) { console.error('加载表列表失败', e) } finally { tablesLoading.value = false } }
const handleRefreshTables = () => loadTables()
const handleViewColumns = async (row) => { currentTableName.value = row.name; showColumnsModal.value = true; columnsLoading.value = true; tableColumnsList.value = []; try { const res = await datasourceApi.getTableColumns(selectedNode.value.datasource.datasource_code, row.name, { schema_name: 'public' }); if (res.success) tableColumnsList.value = res.data || [] } catch (e) { console.error('加载表结构失败', e); message.error('加载表结构失败') } finally { columnsLoading.value = false } }
const loadStableOptions = async () => { if (!selectedNode.value?.datasource) return; stablesLoading.value = true; stableOptions.value = []; selectedStable.value = null; try { const res = await datasourceApi.getTables(selectedNode.value.datasource.datasource_code); if (res.success) stableOptions.value = (res.data || []).filter(t => t.type === 'STABLE').map(t => ({ label: t.name, value: t.name })) } catch (e) { console.error('加载超级表列表失败', e) } finally { stablesLoading.value = false } }
const handleStableChange = async (value) => { if (!value) { stableColumns.value = []; stableTags.value = []; subtables.value = []; return } await loadStableSchema(value); await loadSubtables(value) }
const loadStableSchema = async (stableName) => { try { const res = await datasourceApi.getStableSchema(selectedNode.value.datasource.datasource_code, stableName); if (res.success) { stableColumns.value = res.data?.columns || []; stableTags.value = res.data?.tags || [] } } catch (e) { console.error('加载超级表结构失败', e) } }
const loadSubtables = async (stableName, page = 1, pageSize = 10) => { subtablesLoading.value = true; try { const res = await datasourceApi.getSubtables(selectedNode.value.datasource.datasource_code, stableName, { page, page_size: pageSize }); if (res.success) { subtables.value = res.data || []; subtablePagination.itemCount = res.pagination?.total || 0; subtablePagination.page = page; subtablePagination.pageSize = pageSize } } catch (e) { console.error('加载子表列表失败', e) } finally { subtablesLoading.value = false } }
const handleSubtablePageChange = (page) => { if (selectedStable.value) loadSubtables(selectedStable.value, page, subtablePagination.pageSize) }
const handleSubtablePageSizeChange = (pageSize) => { if (selectedStable.value) loadSubtables(selectedStable.value, 1, pageSize) }
const handleTestConnection = async () => { if (!selectedNode.value?.datasource) return; testingConnection.value = true; try { const res = await datasourceApi.testConnection(selectedNode.value.datasource.datasource_code); if (res.success && res.data?.success) { message.success(`连接成功 (${res.data.latency_ms}ms)`); selectedNode.value.datasource.status = 'connected' } else { message.error(res.data?.message || '连接失败'); selectedNode.value.datasource.status = 'error' } } catch (e) { message.error('测试连接失败') } finally { testingConnection.value = false } }
const handleAddDatasource = () => { Object.assign(formData, { datasource_code: '', name: '', datasource_type: null, description: '', connection_config: { host: '', port: null, database: '', username: '', password: '' } }); showModal.value = true }
const handleEditDatasource = () => { if (!selectedNode.value?.datasource) return; const ds = selectedNode.value.datasource; Object.assign(formData, { datasource_code: ds.datasource_code, name: ds.name, datasource_type: ds.datasource_type, description: ds.description || '', connection_config: { ...ds.connection_config } }); showModal.value = true }
const handleDeleteDatasource = () => { if (!selectedNode.value?.datasource) return; dialog.warning({ title: '确认删除', content: `确定要删除数据源 "${selectedNode.value.datasource.name}" 吗？`, positiveText: '删除', negativeText: '取消', onPositiveClick: async () => { try { const res = await datasourceApi.delete(selectedNode.value.datasource.datasource_code); if (res.success) { message.success('删除成功'); selectedNode.value = null; selectedKeys.value = []; loadDatasources() } else message.error(res.message || '删除失败') } catch (e) { message.error('删除失败') } } }) }
const handleSave = async () => { try { await formRef.value?.validate() } catch (e) { return } saving.value = true; try { const data = { name: formData.name, datasource_type: formData.datasource_type, description: formData.description, connection_config: formData.connection_config }; let res; if (formData.datasource_code) res = await datasourceApi.update(formData.datasource_code, data); else res = await datasourceApi.create(data); if (res.success) { message.success(formData.datasource_code ? '更新成功' : '创建成功'); showModal.value = false; loadDatasources() } else message.error(res.message || '保存失败') } catch (e) { message.error('保存失败') } finally { saving.value = false } }
const handleSyncToEnv = async () => { if (!selectedNode.value?.datasource) return; const ds = selectedNode.value.datasource; dialog.warning({ title: '同步到环境变量', content: h('div', null, [h('p', null, `确定要将数据源 "${ds.name}" 的配置同步到环境变量文件吗？`), h('p', { style: { color: '#f0a020', marginTop: '8px', fontSize: '13px' } }, '注意：同步后需要重启后端服务才能生效')]), positiveText: '同步', negativeText: '取消', onPositiveClick: async () => { syncingToEnv.value = true; try { const res = await datasourceApi.syncToEnv(ds.datasource_code); if (res.success) { message.success('配置已同步到环境变量文件，请重启后端服务'); } else { message.error(res.message || '同步失败'); } } catch (e) { message.error('同步失败: ' + e.message); } finally { syncingToEnv.value = false; } } }); }
onMounted(() => { loadDatasources() })
</script>

<style scoped>
.datasource-manager { height: 100%; padding: 16px; background: var(--n-color); }
.datasource-container { display: flex; gap: 16px; height: 100%; }
.datasource-sidebar { width: 300px; flex-shrink: 0; }
.sidebar-card { height: 100%; }
.tree-wrapper { max-height: calc(100vh - 280px); overflow-y: auto; }
.datasource-content { flex: 1; min-width: 0; }
.empty-state { height: 400px; display: flex; flex-direction: column; justify-content: center; }
.datasource-title { font-size: 18px; font-weight: 600; }
.column-name { font-family: 'Consolas', 'Monaco', monospace; font-weight: 500; }
.column-name-code { font-family: 'Consolas', 'Monaco', monospace; font-size: 13px; padding: 2px 6px; background: rgba(0, 0, 0, 0.04); border-radius: 4px; color: #18a058; }
.tag-name { display: inline-flex; align-items: center; }
.default-value { font-family: 'Consolas', 'Monaco', monospace; font-size: 12px; padding: 2px 6px; background: rgba(0, 0, 0, 0.04); border-radius: 4px; color: #666; }
.null-value { color: #999; font-style: italic; }
.row-count { font-family: 'Consolas', 'Monaco', monospace; color: #666; }
:deep(.n-card) { height: 100%; }
.dark .column-name-code { background: rgba(255, 255, 255, 0.08); }
.dark .default-value { background: rgba(255, 255, 255, 0.08); }
</style>
