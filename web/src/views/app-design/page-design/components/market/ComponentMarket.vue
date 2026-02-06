<template>
  <n-drawer
    v-model:show="visible"
    :width="900"
    placement="right"
    :mask-closable="true"
  >
    <n-drawer-content title="组件市场" closable>
      <!-- 搜索和筛选 -->
      <div class="market-header">
        <n-input
          v-model:value="searchKeyword"
          placeholder="搜索组件..."
          clearable
          @update:value="handleSearch"
        >
          <template #prefix>
            <n-icon :component="SearchOutline" />
          </template>
        </n-input>
        
        <n-select
          v-model:value="selectedCategory"
          :options="categoryOptions"
          placeholder="全部分类"
          clearable
          style="width: 150px"
          @update:value="loadComponents"
        />
        
        <n-select
          v-model:value="sortBy"
          :options="sortOptions"
          style="width: 120px"
          @update:value="loadComponents"
        />
        
        <n-checkbox v-model:checked="officialOnly" @update:checked="loadComponents">
          仅官方
        </n-checkbox>
      </div>
      
      <!-- 标签页切换 -->
      <n-tabs v-model:value="activeTab" type="line" @update:value="handleTabChange">
        <n-tab-pane name="market" tab="组件市场">
          <!-- 组件列表 -->
          <n-spin :show="loading">
            <div v-if="components.length > 0" class="component-grid">
              <n-card
                v-for="comp in components"
                :key="comp.id"
                class="component-card"
                hoverable
                @click="showDetail(comp)"
              >
                <template #cover>
                  <div class="card-cover">
                    <img
                      v-if="comp.thumbnail"
                      :src="comp.thumbnail"
                      :alt="comp.name"
                    />
                    <div v-else class="placeholder-cover">
                      <n-icon :component="CubeOutline" size="48" />
                    </div>
                    <n-tag
                      v-if="comp.is_official"
                      type="info"
                      size="small"
                      class="official-tag"
                    >
                      官方
                    </n-tag>
                  </div>
                </template>
                
                <div class="card-content">
                  <div class="card-title">{{ comp.name }}</div>
                  <div class="card-desc">{{ comp.description || '暂无描述' }}</div>
                  
                  <div class="card-tags">
                    <n-tag
                      v-for="tag in (comp.tags || []).slice(0, 3)"
                      :key="tag"
                      size="small"
                      :bordered="false"
                    >
                      {{ tag }}
                    </n-tag>
                  </div>
                  
                  <div class="card-footer">
                    <div class="card-stats">
                      <span class="stat-item">
                        <n-icon :component="DownloadOutline" />
                        {{ formatNumber(comp.downloads) }}
                      </span>
                      <span class="stat-item">
                        <n-icon :component="StarOutline" />
                        {{ comp.rating.toFixed(1) }}
                      </span>
                    </div>
                    
                    <n-button
                      v-if="comp.is_installed"
                      size="small"
                      disabled
                    >
                      已安装
                    </n-button>
                    <n-button
                      v-else
                      type="primary"
                      size="small"
                      :loading="installingId === comp.code"
                      @click.stop="installComponent(comp)"
                    >
                      安装
                    </n-button>
                  </div>
                </div>
              </n-card>
            </div>
            
            <n-empty v-else description="暂无组件" />
          </n-spin>
          
          <!-- 分页 -->
          <div v-if="total > pageSize" class="pagination-wrapper">
            <n-pagination
              v-model:page="currentPage"
              :page-count="Math.ceil(total / pageSize)"
              @update:page="loadComponents"
            />
          </div>
        </n-tab-pane>
        
        <n-tab-pane name="installed" tab="已安装">
          <n-spin :show="loadingInstalled">
            <div v-if="installedComponents.length > 0" class="installed-list">
              <div
                v-for="comp in installedComponents"
                :key="comp.id"
                class="installed-item"
              >
                <div class="installed-info">
                  <img
                    v-if="comp.thumbnail"
                    :src="comp.thumbnail"
                    class="installed-thumb"
                  />
                  <div v-else class="installed-thumb placeholder">
                    <n-icon :component="CubeOutline" />
                  </div>
                  
                  <div class="installed-detail">
                    <div class="installed-name">{{ comp.component_name }}</div>
                    <div class="installed-version">
                      v{{ comp.installed_version }}
                      <n-tag v-if="comp.has_update" type="warning" size="small">
                        有更新 v{{ comp.latest_version }}
                      </n-tag>
                    </div>
                  </div>
                </div>
                
                <div class="installed-actions">
                  <n-button
                    v-if="comp.has_update"
                    type="primary"
                    size="small"
                    :loading="upgradingId === comp.component_code"
                    @click="upgradeComponent(comp)"
                  >
                    升级
                  </n-button>
                  <n-popconfirm @positive-click="uninstallComponent(comp)">
                    <template #trigger>
                      <n-button
                        type="error"
                        size="small"
                        :loading="uninstallingId === comp.component_code"
                      >
                        卸载
                      </n-button>
                    </template>
                    确定要卸载此组件吗？
                  </n-popconfirm>
                </div>
              </div>
            </div>
            
            <n-empty v-else description="暂无已安装组件" />
          </n-spin>
        </n-tab-pane>
      </n-tabs>
      
      <!-- 组件详情抽屉 -->
      <n-drawer
        v-model:show="detailVisible"
        :width="500"
        placement="right"
      >
        <n-drawer-content v-if="selectedComponent" closable>
          <template #header>
            <div class="detail-header">
              <span>{{ selectedComponent.name }}</span>
              <n-tag v-if="selectedComponent.is_official" type="info" size="small">
                官方
              </n-tag>
            </div>
          </template>
          
          <div class="detail-content">
            <!-- 预览图 -->
            <div v-if="selectedComponent.preview_images?.length" class="detail-preview">
              <n-carousel show-arrow>
                <img
                  v-for="(img, idx) in selectedComponent.preview_images"
                  :key="idx"
                  :src="img"
                  class="preview-image"
                />
              </n-carousel>
            </div>
            
            <!-- 基本信息 -->
            <n-descriptions :column="2" label-placement="left">
              <n-descriptions-item label="版本">
                v{{ selectedComponent.version }}
              </n-descriptions-item>
              <n-descriptions-item label="分类">
                {{ getCategoryLabel(selectedComponent.category) }}
              </n-descriptions-item>
              <n-descriptions-item label="下载量">
                {{ formatNumber(selectedComponent.downloads) }}
              </n-descriptions-item>
              <n-descriptions-item label="评分">
                <n-rate
                  :value="selectedComponent.rating"
                  readonly
                  allow-half
                  size="small"
                />
                <span class="rating-count">({{ selectedComponent.rating_count }})</span>
              </n-descriptions-item>
              <n-descriptions-item label="作者" :span="2">
                {{ selectedComponent.author || '未知' }}
              </n-descriptions-item>
            </n-descriptions>
            
            <!-- 描述 -->
            <div class="detail-section">
              <div class="section-title">描述</div>
              <div class="section-content">
                {{ selectedComponent.description || '暂无描述' }}
              </div>
            </div>
            
            <!-- 标签 -->
            <div v-if="selectedComponent.tags?.length" class="detail-section">
              <div class="section-title">标签</div>
              <div class="section-content">
                <n-space>
                  <n-tag
                    v-for="tag in selectedComponent.tags"
                    :key="tag"
                    size="small"
                  >
                    {{ tag }}
                  </n-tag>
                </n-space>
              </div>
            </div>
            
            <!-- 更新日志 -->
            <div v-if="selectedComponent.changelog" class="detail-section">
              <div class="section-title">更新日志</div>
              <div class="section-content changelog">
                {{ selectedComponent.changelog }}
              </div>
            </div>
            
            <!-- 依赖 -->
            <div v-if="selectedComponent.dependencies?.length" class="detail-section">
              <div class="section-title">依赖</div>
              <div class="section-content">
                <n-tag
                  v-for="dep in selectedComponent.dependencies"
                  :key="dep"
                  size="small"
                  type="info"
                >
                  {{ dep }}
                </n-tag>
              </div>
            </div>
          </div>
          
          <template #footer>
            <n-space>
              <n-button @click="detailVisible = false">关闭</n-button>
              <n-button
                v-if="!selectedComponent.is_installed"
                type="primary"
                :loading="installingId === selectedComponent.code"
                @click="installComponent(selectedComponent)"
              >
                安装组件
              </n-button>
              <n-button v-else disabled>已安装</n-button>
            </n-space>
          </template>
        </n-drawer-content>
      </n-drawer>
    </n-drawer-content>
  </n-drawer>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useMessage } from 'naive-ui'
import {
  SearchOutline,
  CubeOutline,
  DownloadOutline,
  StarOutline,
} from '@vicons/ionicons5'
import { componentMarketApi } from '@/api/v2/component-market'

const props = defineProps({
  show: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:show', 'installed', 'uninstalled'])

const message = useMessage()

// 状态
const visible = computed({
  get: () => props.show,
  set: (val) => emit('update:show', val),
})

const activeTab = ref('market')
const loading = ref(false)
const loadingInstalled = ref(false)

// 搜索和筛选
const searchKeyword = ref('')
const selectedCategory = ref(null)
const sortBy = ref('downloads')
const officialOnly = ref(false)

// 分页
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)

// 数据
const components = ref([])
const installedComponents = ref([])
const categories = ref([])

// 详情
const detailVisible = ref(false)
const selectedComponent = ref(null)

// 操作状态
const installingId = ref(null)
const uninstallingId = ref(null)
const upgradingId = ref(null)

// 分类选项
const categoryOptions = computed(() => [
  { label: '全部分类', value: null },
  ...categories.value.map((c) => ({
    label: `${c.label} (${c.count})`,
    value: c.value,
  })),
])

// 排序选项
const sortOptions = [
  { label: '最多下载', value: 'downloads' },
  { label: '最高评分', value: 'rating' },
  { label: '最新发布', value: 'created_at' },
]

// 分类标签映射
const categoryLabels = {
  chart: '图表组件',
  form: '表单组件',
  table: '表格组件',
  media: '媒体组件',
  layout: '布局组件',
  business: '业务组件',
  basic: '基础组件',
  advanced: '高级组件',
}

// 方法
const getCategoryLabel = (category) => {
  return categoryLabels[category] || category
}

const formatNumber = (num) => {
  if (num >= 10000) {
    return (num / 10000).toFixed(1) + 'w'
  }
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num
}

let searchTimer = null
const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    currentPage.value = 1
    loadComponents()
  }, 300)
}

const loadComponents = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort_by: sortBy.value,
    }
    
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value
    }
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    if (officialOnly.value) {
      params.is_official = true
    }
    
    const res = await componentMarketApi.getList(params)
    if (res.data?.success) {
      components.value = res.data.data || []
      total.value = res.data.pagination?.total || 0
    }
  } catch (error) {
    console.error('加载组件列表失败:', error)
    message.error('加载组件列表失败')
  } finally {
    loading.value = false
  }
}

const loadCategories = async () => {
  try {
    const res = await componentMarketApi.getCategories()
    if (res.data?.success) {
      categories.value = res.data.data || []
    }
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

const loadInstalledComponents = async () => {
  loadingInstalled.value = true
  try {
    const res = await componentMarketApi.getInstalled({ page_size: 100 })
    if (res.data?.success) {
      installedComponents.value = res.data.data || []
    }
  } catch (error) {
    console.error('加载已安装组件失败:', error)
    message.error('加载已安装组件失败')
  } finally {
    loadingInstalled.value = false
  }
}

const handleTabChange = (tab) => {
  if (tab === 'installed') {
    loadInstalledComponents()
  }
}

const showDetail = async (comp) => {
  try {
    const res = await componentMarketApi.getDetail(comp.code)
    if (res.data?.success) {
      selectedComponent.value = res.data.data
      detailVisible.value = true
    }
  } catch (error) {
    console.error('加载组件详情失败:', error)
    message.error('加载组件详情失败')
  }
}

const installComponent = async (comp) => {
  installingId.value = comp.code
  try {
    const res = await componentMarketApi.install(comp.code)
    if (res.data?.success) {
      message.success('组件安装成功')
      comp.is_installed = true
      if (selectedComponent.value?.code === comp.code) {
        selectedComponent.value.is_installed = true
      }
      emit('installed', comp)
      // 刷新已安装列表
      loadInstalledComponents()
    } else {
      message.error(res.data?.message || '安装失败')
    }
  } catch (error) {
    console.error('安装组件失败:', error)
    message.error('安装组件失败')
  } finally {
    installingId.value = null
  }
}

const uninstallComponent = async (comp) => {
  uninstallingId.value = comp.component_code
  try {
    const res = await componentMarketApi.uninstall(comp.component_code)
    if (res.data?.success) {
      message.success('组件卸载成功')
      // 从列表中移除
      const idx = installedComponents.value.findIndex(
        (c) => c.component_code === comp.component_code
      )
      if (idx > -1) {
        installedComponents.value.splice(idx, 1)
      }
      // 更新市场列表中的状态
      const marketComp = components.value.find(
        (c) => c.code === comp.component_code
      )
      if (marketComp) {
        marketComp.is_installed = false
      }
      emit('uninstalled', comp)
    } else {
      message.error(res.data?.message || '卸载失败')
    }
  } catch (error) {
    console.error('卸载组件失败:', error)
    message.error('卸载组件失败')
  } finally {
    uninstallingId.value = null
  }
}

const upgradeComponent = async (comp) => {
  upgradingId.value = comp.component_code
  try {
    const res = await componentMarketApi.upgrade(comp.component_code)
    if (res.data?.success) {
      message.success('组件升级成功')
      comp.installed_version = comp.latest_version
      comp.has_update = false
    } else {
      message.error(res.data?.message || '升级失败')
    }
  } catch (error) {
    console.error('升级组件失败:', error)
    message.error('升级组件失败')
  } finally {
    upgradingId.value = null
  }
}

// 监听显示状态
watch(visible, (val) => {
  if (val) {
    loadComponents()
    loadCategories()
  }
})
</script>

<style scoped>
.market-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.market-header .n-input {
  flex: 1;
}

.component-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.component-card {
  cursor: pointer;
  transition: transform 0.2s;
}

.component-card:hover {
  transform: translateY(-2px);
}

.card-cover {
  position: relative;
  height: 120px;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.card-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.placeholder-cover {
  color: #ccc;
}

.official-tag {
  position: absolute;
  top: 8px;
  right: 8px;
}

.card-content {
  padding: 12px;
}

.card-title {
  font-weight: 600;
  font-size: 14px;
  margin-bottom: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-desc {
  font-size: 12px;
  color: #666;
  height: 36px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.card-tags {
  margin: 8px 0;
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.card-stats {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #999;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 24px;
}

/* 已安装列表 */
.installed-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.installed-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #fafafa;
  border-radius: 8px;
}

.installed-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.installed-thumb {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  object-fit: cover;
}

.installed-thumb.placeholder {
  background: #eee;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ccc;
}

.installed-name {
  font-weight: 600;
}

.installed-version {
  font-size: 12px;
  color: #666;
  display: flex;
  align-items: center;
  gap: 8px;
}

.installed-actions {
  display: flex;
  gap: 8px;
}

/* 详情 */
.detail-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.detail-content {
  padding: 16px 0;
}

.detail-preview {
  margin-bottom: 16px;
}

.preview-image {
  width: 100%;
  height: 200px;
  object-fit: contain;
  background: #f5f5f5;
}

.detail-section {
  margin-top: 16px;
}

.section-title {
  font-weight: 600;
  margin-bottom: 8px;
  color: #333;
}

.section-content {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
}

.section-content.changelog {
  white-space: pre-wrap;
  background: #f5f5f5;
  padding: 12px;
  border-radius: 4px;
  font-size: 13px;
}

.rating-count {
  margin-left: 8px;
  font-size: 12px;
  color: #999;
}
</style>
