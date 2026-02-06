<template>
  <div ref="designerContainerRef" class="page-designer h-full flex flex-col bg-gray-50" :class="{ 'is-fullscreen': isFullscreen }">
    <!-- 顶部工具栏 -->
    <header class="designer-header z-10 flex items-center justify-between border-b bg-white px-4 py-2" style="min-height: 56px;">
      <!-- 左侧：页面信息 -->
      <div class="flex items-center gap-3 min-w-0">
        <n-icon size="26" class="text-indigo-500 flex-shrink-0"><ConstructIcon /></n-icon>
        <span class="truncate" style="font-size: 20px; font-weight: 700; color: #1f2937; max-width: 220px;" :title="pageInfo.page_name">
          {{ pageInfo.page_name || "未选择页面" }}
        </span>
        <n-tag
          v-if="pageInfo.id"
          size="medium"
          :type="hasUnsavedChanges ? 'warning' : 'success'"
          :bordered="false"
        >
          {{ hasUnsavedChanges ? "未保存" : "已保存" }}
        </n-tag>
      </div>

      <!-- 中间：操作按钮组 -->
      <div class="flex items-center gap-3">
        <!-- 撤销/重做 -->
        <n-button-group>
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button quaternary :disabled="!canUndo" @click="handleUndo">
                <template #icon><n-icon size="20"><ReturnUpBackIcon /></n-icon></template>
              </n-button>
            </template>
            撤销 (Ctrl+Z)
          </n-tooltip>
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button quaternary :disabled="!canRedo" @click="handleRedo">
                <template #icon><n-icon size="20"><ReturnUpForwardIcon /></n-icon></template>
              </n-button>
            </template>
            重做 (Ctrl+Y)
          </n-tooltip>
        </n-button-group>

        <!-- 新建/打开/保存 -->
        <n-button-group>
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button quaternary @click="showCreateModal = true">
                <template #icon><n-icon size="20"><AddIcon /></n-icon></template>
              </n-button>
            </template>
            新建页面
          </n-tooltip>
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button quaternary @click="openPageSelector">
                <template #icon><n-icon size="20"><FolderOpenIcon /></n-icon></template>
              </n-button>
            </template>
            打开页面
          </n-tooltip>
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button quaternary :disabled="!pageInfo.id" :loading="saving" @click="handleSave">
                <template #icon><n-icon size="20"><SaveIcon /></n-icon></template>
              </n-button>
            </template>
            保存 (Ctrl+S)
          </n-tooltip>
        </n-button-group>

        <n-divider vertical style="height: 24px;" />

        <!-- 缩放控制 -->
        <div class="flex items-center gap-1 bg-gray-100 rounded-md px-3 py-1">
          <n-button text size="small" @click="zoomOut" :disabled="canvasZoom <= 50">
            <n-icon size="18"><RemoveIcon /></n-icon>
          </n-button>
          <span style="font-size: 16px; font-weight: 600; color: #374151; width: 60px; text-align: center;">{{ canvasZoom }}%</span>
          <n-button text size="small" @click="zoomIn" :disabled="canvasZoom >= 150">
            <n-icon size="18"><AddIcon /></n-icon>
          </n-button>
        </div>
      </div>

      <!-- 右侧：保存时间 + 专注模式 + 全屏 + 预览/发布 + 更多 -->
      <div class="flex items-center gap-3">
        <!-- 自动保存时间 -->
        <span v-if="pageInfo.id && lastAutoSaveTime" style="font-size: 15px; color: #6b7280;">
          {{ getDraftTimeDescription(lastAutoSaveTime) }}
        </span>

        <!-- 专注模式按钮（隐藏左右面板） -->
        <n-tooltip trigger="hover">
          <template #trigger>
            <n-button quaternary @click="toggleDesignerFullscreen">
              <template #icon>
                <n-icon size="20"><component :is="isDesignerFullscreen ? ContractIcon : ExpandIcon" /></n-icon>
              </template>
            </n-button>
          </template>
          {{ isDesignerFullscreen ? '退出专注模式' : '专注模式' }}
        </n-tooltip>

        <!-- 全屏按钮（设计器页面全屏） -->
        <n-tooltip trigger="hover">
          <template #trigger>
            <n-button quaternary @click="toggleFullscreen">
              <template #icon>
                <n-icon size="20"><component :is="isFullscreen ? ExitIcon : ScanIcon" /></n-icon>
              </template>
            </n-button>
          </template>
          {{ isFullscreen ? '退出全屏' : '全屏' }}
        </n-tooltip>

        <n-divider vertical style="height: 24px;" />

        <n-button v-if="pageInfo.id" type="primary" ghost @click="handlePreview">
          <template #icon><n-icon size="18"><PreviewIcon /></n-icon></template>
          预览
        </n-button>

        <n-button v-if="pageInfo.id" type="primary" @click="handlePublish">
          <template #icon><n-icon size="18"><RocketIcon /></n-icon></template>
          发布
        </n-button>
        
        <n-dropdown trigger="click" :options="moreOptions" @select="handleMoreAction">
          <n-button quaternary>
            <template #icon><n-icon size="20"><EllipsisVerticalIcon /></n-icon></template>
          </n-button>
        </n-dropdown>
      </div>
    </header>

    <!-- 页面选择器 (如果未选择页面) -->
    <div
      v-if="!pageInfo.id && !loading"
      class="flex flex-col flex-1 items-center justify-center bg-gray-50"
    >
      <n-empty description="请选择要设计的页面" size="large">
        <template #extra>
          <n-button type="primary" @click="openPageSelector">选择页面</n-button>
        </template>
      </n-empty>
    </div>

    <!-- 主体区域 -->
    <div v-else class="relative flex flex-1 overflow-hidden">
      <div
        class="panel-edge-toggle panel-edge-toggle-left"
        :style="{ left: showLeftPanel ? `${leftPanelWidth}px` : '0px' }"
      >
        <n-button
          size="small"
          :bordered="false"
          class="edge-handle edge-handle-left"
          :title="showLeftPanel ? '收起左侧面板' : '展开左侧面板'"
          @click="showLeftPanel = !showLeftPanel"
        >
          <template #icon>
            <n-icon
              ><component
                :is="showLeftPanel ? ChevronBackIcon : ChevronForwardIcon"
            /></n-icon>
          </template>
        </n-button>
      </div>

      <div
        class="panel-edge-toggle panel-edge-toggle-right"
        :style="{ right: showRightPanel ? `${rightPanelWidth}px` : '0px' }"
      >
        <n-button
          size="small"
          :bordered="false"
          class="edge-handle edge-handle-right"
          :title="showRightPanel ? '收起右侧面板' : '展开右侧面板'"
          @click="showRightPanel = !showRightPanel"
        >
          <template #icon>
            <n-icon
              ><component
                :is="showRightPanel ? ChevronForwardIcon : ChevronBackIcon"
            /></n-icon>
          </template>
        </n-button>
      </div>

      <!-- 左侧组件库 -->
      <ComponentLibrary
        ref="componentLibraryRef"
        :show-panel="showLeftPanel"
        :panel-width="leftPanelWidth"
        :component-list="componentList"
        :layout="layout"
        :selected-component="selectedComponent"
        @toggle-panel="showLeftPanel = !showLeftPanel"
        @drag-change="onDragChangeFromLibrary"
        @select-component="selectComponent"
        @reorder-component="handleReorderComponent"
        @apply-template="handleApplyTemplate"
        @preview-template="handlePreviewTemplate"
      />

      <!-- 中间画布 -->
      <main
        class="designer-workspace relative flex-1 overflow-y-auto"
        @dragover.prevent
        @drop="onCanvasDrop"
      >
        <!-- 画布工具栏 -->
        <div class="canvas-toolbar sticky top-0 z-20 flex items-center justify-between px-4 py-2.5 bg-white/90 backdrop-blur-md border-b border-gray-100/80">
          <div class="flex items-center gap-3 text-xs text-gray-500">
            <div class="flex items-center gap-1.5 px-2.5 py-1 bg-gray-50 rounded-lg">
              <n-icon size="14" class="text-gray-400"><GridIcon /></n-icon>
              <span class="font-medium">{{ layout.rows.length }} 行</span>
            </div>
            <div class="flex items-center gap-1.5 px-2.5 py-1 bg-gray-50 rounded-lg">
              <span class="font-medium">{{ getTotalComponents() }} 组件</span>
            </div>
            <!-- 多选状态显示 -->
            <template v-if="isMultiSelect">
              <div class="flex items-center gap-2 px-2.5 py-1 bg-indigo-50 rounded-lg border border-indigo-100">
                <span class="text-indigo-600 font-semibold">
                  已选中 {{ selectionCount }} 项
                </span>
                <n-button size="tiny" text type="primary" @click="clearSelection" class="!text-indigo-500">
                  取消
                </n-button>
                <n-button size="tiny" text type="error" @click="handleBatchDelete">
                  删除
                </n-button>
              </div>
            </template>
          </div>
          <div class="flex items-center gap-2">
            <!-- 布局模式切换 -->
            <div class="flex items-center bg-gray-50 rounded-lg p-0.5">
              <n-tooltip trigger="hover">
                <template #trigger>
                  <button 
                    class="layout-mode-btn"
                    :class="{ active: layoutMode === 'grid' }"
                    @click="setLayoutMode('grid')"
                  >
                    <n-icon size="14"><GridIcon /></n-icon>
                  </button>
                </template>
                栅格布局
              </n-tooltip>
              <n-tooltip trigger="hover">
                <template #trigger>
                  <button 
                    class="layout-mode-btn"
                    :class="{ active: layoutMode === 'free' }"
                    @click="setLayoutMode('free')"
                  >
                    <n-icon size="14"><MoveIcon /></n-icon>
                  </button>
                </template>
                自由布局
              </n-tooltip>
            </div>
            <div class="w-px h-5 bg-gray-200"></div>
            <n-tooltip trigger="hover">
              <template #trigger>
                <button 
                  class="canvas-tool-btn"
                  :class="{ active: showGridLines }"
                  @click="showGridLines = !showGridLines"
                >
                  <n-icon size="14"><GridIcon /></n-icon>
                </button>
              </template>
              {{ showGridLines ? '隐藏' : '显示' }}栅格线
            </n-tooltip>
            <n-tooltip trigger="hover">
              <template #trigger>
                <button 
                  class="canvas-tool-btn"
                  :class="{ active: showAlignmentGuides }"
                  @click="showAlignmentGuides = !showAlignmentGuides"
                >
                  <n-icon size="14"><AlignIcon /></n-icon>
                </button>
              </template>
              {{ showAlignmentGuides ? '隐藏' : '显示' }}对齐辅助线
            </n-tooltip>
          </div>
        </div>

        <div class="canvas-scroll-area p-6">
          <!-- 自由布局画布 -->
          <FreeCanvas
            v-if="layoutMode === 'free'"
            :components="freeLayoutState.components"
            :selected-ids="freeLayoutSelectedIds"
            :alignment-lines="freeLayoutAlignmentLines"
            :show-grid="freeLayoutState.showGrid"
            :grid-size="freeLayoutState.gridSize"
            :zoom="canvasZoom"
            :canvas-width="freeLayoutState.canvasSize.width"
            :canvas-height="freeLayoutState.canvasSize.height"
            :background-color="freeLayoutState.backgroundColor"
            @select="handleFreeLayoutSelect"
            @clear-selection="handleFreeLayoutClearSelection"
            @box-select="handleFreeLayoutBoxSelect"
            @drag-start="handleFreeLayoutDragStart"
            @drag="handleFreeLayoutDrag"
            @drag-end="handleFreeLayoutDragEnd"
            @resize-start="handleFreeLayoutResizeStart"
            @resize="handleFreeLayoutResize"
            @resize-end="handleFreeLayoutResizeEnd"
            @contextmenu="handleFreeLayoutContextMenu"
            @dblclick="handleFreeLayoutDblClick"
            @drop="handleFreeLayoutDrop"
          />

          <!-- 栅格布局画布 -->
          <div
            v-else
            class="canvas-container mx-auto w-full min-h-full border border-gray-200 rounded-2xl bg-white shadow-xl transition-all relative"
            :class="{ 'show-grid-lines': showGridLines }"
          >
            <!-- 栅格辅助线 -->
            <div v-if="showGridLines" class="grid-overlay absolute inset-0 pointer-events-none rounded-2xl overflow-hidden">
              <div class="grid grid-cols-24 h-full">
                <div v-for="i in 24" :key="i" class="border-r border-blue-100/50 last:border-r-0"></div>
              </div>
            </div>

            <!-- 对齐辅助线 -->
            <AlignmentGuides
              ref="alignmentGuidesRef"
              :dragging-rect="draggingRect"
              :other-rects="otherRects"
              :container-offset="{ left: 0, top: 0 }"
              :snap-threshold="5"
              :enabled="showAlignmentGuides && alignmentEnabled"
              @snap="handleSnap"
            />

            <n-empty v-if="layout.rows.length === 0" class="pt-24 relative z-10">
              <template #icon>
                <div class="empty-state-icon">
                  <div class="empty-icon-bg">
                    <div class="empty-icon-inner">
                      <n-icon :size="36" class="text-indigo-500"><ConstructIcon /></n-icon>
                    </div>
                  </div>
                  <div class="empty-icon-ring"></div>
                  <div class="empty-icon-ring delay-1"></div>
                </div>
              </template>
              <template #default>
                <div class="text-lg text-gray-600 font-semibold mt-4">开始设计你的页面</div>
                <div class="text-sm text-gray-400 mt-2 max-w-xs mx-auto">从左侧组件库拖拽组件到画布，或选择一个模板快速开始</div>
              </template>
              <template #extra>
                <div class="mt-8 flex flex-col items-center space-y-4">
                  <div class="flex items-center gap-3">
                    <n-button type="primary" size="large" class="px-6" @click="addRow">
                      <template #icon><n-icon><AddIcon /></n-icon></template>
                      添加第一行
                    </n-button>
                    <n-button size="large" secondary @click="componentLibraryRef?.switchTab('templates')">
                      <template #icon><n-icon><CopyIcon /></n-icon></template>
                      使用模板
                    </n-button>
                  </div>
                  <div class="empty-tips mt-6">
                    <div class="flex items-center gap-6 text-xs text-gray-400">
                      <div class="flex items-center gap-1.5">
                        <kbd class="kbd">⌘</kbd>
                        <span>+</span>
                        <kbd class="kbd">K</kbd>
                        <span class="ml-1">搜索组件</span>
                      </div>
                      <div class="flex items-center gap-1.5">
                        <kbd class="kbd">⌘</kbd>
                        <span>+</span>
                        <kbd class="kbd">S</kbd>
                        <span class="ml-1">保存</span>
                      </div>
                      <div class="flex items-center gap-1.5">
                        <kbd class="kbd">⌘</kbd>
                        <span>+</span>
                        <kbd class="kbd">Z</kbd>
                        <span class="ml-1">撤销</span>
                      </div>
                    </div>
                  </div>
                </div>
              </template>
            </n-empty>

            <div class="canvas-content p-4 relative z-10">
              <div
                v-for="(row, rowIndex) in layout.rows"
                :key="rowIndex"
                class="layout-row group relative mb-4 border border-gray-200 rounded-xl bg-white transition-all hover:border-blue-300 hover:shadow-md"
                :class="{ 
                  'bg-blue-50/30 border-blue-400': dragOverRow === rowIndex,
                  'ring-2 ring-blue-200': selectedRow === rowIndex
                }"
              >
                <!-- 行号标识 -->
                <div class="absolute -left-8 top-1/2 -translate-y-1/2 w-6 h-6 rounded-full bg-gray-100 flex items-center justify-center text-xs text-gray-400 font-medium opacity-0 group-hover:opacity-100 transition-opacity">
                  {{ rowIndex + 1 }}
                </div>

                <!-- 行操作栏 -->
                <div class="row-actions absolute z-20 hidden border rounded-lg bg-white px-1 py-0.5 shadow-lg -right-2 -top-3 group-hover:flex items-center gap-0.5">
                  <n-tooltip trigger="hover">
                    <template #trigger>
                      <n-button text size="tiny" @click="addColumnToRow(rowIndex)">
                        <n-icon size="14"><AddIcon /></n-icon>
                      </n-button>
                    </template>
                    添加列
                  </n-tooltip>
                  <n-tooltip trigger="hover">
                    <template #trigger>
                      <n-button text size="tiny" @click="duplicateRow(rowIndex)">
                        <n-icon size="14"><CopyIcon /></n-icon>
                      </n-button>
                    </template>
                    复制行
                  </n-tooltip>
                  <n-tooltip trigger="hover">
                    <template #trigger>
                      <n-button text size="tiny" type="error" @click="deleteRow(rowIndex)">
                        <n-icon size="14"><DeleteIcon /></n-icon>
                      </n-button>
                    </template>
                    删除行
                  </n-tooltip>
                </div>

                <n-grid x-gap="12" :cols="24" class="p-3">
              <n-gi
                v-for="(col, colIndex) in row.cols"
                :key="colIndex"
                :span="col.span"
                class="relative transition-all duration-300"
              >
                <!-- 列/组件容器 -->
                <div
                  class="component-wrapper relative min-h-[140px] flex flex-col cursor-pointer border rounded-lg bg-white transition-all duration-200"
                  :class="{
                    'border-blue-500 ring-2 ring-blue-100 shadow-md z-10':
                      selectedComponent === col && !isColSelected(col),
                    'border-indigo-500 ring-2 ring-indigo-100 shadow-md z-10':
                      isColSelected(col),
                    'border-gray-200 hover:border-blue-300 hover:shadow-sm':
                      !col.component && dragOverCol !== col && selectedComponent !== col && !isColSelected(col),
                    'border-transparent shadow-sm hover:shadow-md hover:border-blue-200':
                      col.component && selectedComponent !== col && !isColSelected(col),
                    'drag-over bg-blue-50 border-blue-400 border-dashed':
                      dragOverCol === col && !col.component,
                    'drag-over-filled bg-blue-50 border-blue-400':
                      dragOverCol === col && col.component,
                  }"
                  :draggable="!!col.component"
                  @click.stop="handleComponentClick($event, col, row, rowIndex, colIndex)"
                  @contextmenu.prevent="showContextMenu($event, col, row, rowIndex, colIndex)"
                  @dragstart="onCanvasDragStart($event, row, col, rowIndex, colIndex)"
                  @dragover.prevent="onDragOver($event, col)"
                  @dragleave="onDragLeave($event, col)"
                  @drop="onDrop($event, col)"
                >
                  <!-- 多选序号指示器 -->
                  <div
                    v-if="isColSelected(col)"
                    class="absolute -top-2 -left-2 z-20 w-5 h-5 rounded-full bg-indigo-500 text-white text-xs flex items-center justify-center font-medium shadow-md"
                  >
                    {{ selectedItems.findIndex(item => item.col === col) + 1 }}
                  </div>
                  <!-- 拖拽放置指示器 -->
                  <div
                    v-if="dragOverCol === col && !col.component"
                    class="pointer-events-none absolute inset-0 z-10 flex items-center justify-center border-2 border-blue-500 rounded-lg border-dashed bg-blue-50/90 backdrop-blur-[1px]"
                  >
                    <div class="flex flex-col items-center text-blue-600">
                      <n-icon :size="32" class="mb-1"><AddIcon /></n-icon>
                      <span class="text-sm font-bold">放置组件</span>
                    </div>
                  </div>

                  <template v-if="col.component">
                    <!-- 组件标题栏 -->
                    <div
                      class="flex items-center justify-between border-b border-gray-100 bg-gray-50/50 px-3 py-2 text-sm transition-colors group-hover:bg-gray-100/50"
                      :class="{ 'bg-blue-50/50 border-blue-100': selectedComponent === col }"
                    >
                      <div class="flex items-center truncate font-medium text-gray-700">
                        <n-icon class="mr-1.5 text-gray-500"
                          ><component :is="getComponentIcon(col.component)"
                        /></n-icon>
                        {{
                          col.props?.title || getComponentName(col.component)
                        }}
                      </div>
                      <n-tag
                        size="tiny"
                        :bordered="false"
                        class="ml-2 opacity-50 font-mono text-[10px]"
                        >{{ getComponentName(col.component) }}</n-tag
                      >
                    </div>

                    <!-- 组件内容占位 -->
                    <div
                      class="flex flex-1 items-center justify-center overflow-hidden p-4 bg-white rounded-b-lg"
                    >
                      <div class="w-full">
                        <!-- 使用增强的组件预览渲染器 -->
                        <ComponentPreviewRenderer
                          :component-type="col.component"
                          :props="col.props"
                        />
                      </div>
                    </div>

                    <!-- 选中状态下的操作 -->
                    <div
                      v-if="selectedComponent === col"
                      class="absolute -right-2 -top-2 z-20"
                    >
                      <n-button
                        circle
                        size="small"
                        type="error"
                        class="shadow-md !h-6 !w-6"
                        @click.stop="removeComponent(row, colIndex)"
                      >
                        <template #icon>
                          <n-icon :size="14"><CloseIcon /></n-icon>
                        </template>
                      </n-button>
                    </div>
                  </template>

                  <!-- 空状态 -->
                  <template v-else>
                    <div
                      class="flex flex-col flex-1 items-center justify-center text-gray-300 transition-colors hover:text-blue-400 group"
                    >
                      <div class="h-10 w-10 rounded-full bg-gray-50 flex items-center justify-center mb-2 group-hover:bg-blue-50 transition-colors">
                        <n-icon size="20"><AddIcon /></n-icon>
                      </div>
                      <span class="text-xs">拖拽组件到此处</span>
                    </div>
                  </template>
                </div>
              </n-gi>
            </n-grid>
              </div>

              <div v-if="layout.rows.length > 0" class="mt-6 text-center pb-4">
                <n-button dashed size="small" class="px-8" @click="addRow">
                  <template #icon><n-icon><AddIcon /></n-icon></template>
                  添加新行
                </n-button>
              </div>
            </div>
          </div>
        </div>
      </main>

      <!-- 右侧属性面板 -->
      <PropertyPanel
        :show-panel="showRightPanel"
        :panel-width="rightPanelWidth"
        :selected-component="selectedComponent"
        :component-list="componentList"
        :data-view-options="dataViewOptions"
        :layout="layout"
        :layout-mode="layoutMode"
      />
    </div>

    <!-- 页面选择模态框 -->
    <n-modal
      v-model:show="showPageSelector"
      preset="card"
      title="打开页面"
      style="width: 800px"
    >
      <div class="mb-4 flex items-center justify-between">
        <n-input
          v-model:value="searchKeyword"
          placeholder="搜索页面名称或编码"
          class="w-64"
          @keyup.enter="fetchPageList"
        >
          <template #prefix>
            <n-icon><SearchIcon /></n-icon>
          </template>
        </n-input>
        <n-button type="primary" @click="fetchPageList">搜索</n-button>
      </div>
      <n-data-table
        :columns="pageColumns"
        :data="pageList"
        :loading="loadingPages"
        :pagination="pagination"
        @update:page="handlePageChange"
      />
    </n-modal>

    <!-- 新建页面模态框 -->
    <n-modal
      v-model:show="showCreateModal"
      preset="card"
      title="新建页面"
      style="width: 500px"
    >
      <n-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-placement="left"
        label-width="100"
      >
        <n-form-item label="页面编码" path="page_code">
          <n-input
            v-model:value="createForm.page_code"
            placeholder="请输入页面编码（唯一）"
          />
        </n-form-item>
        <n-form-item label="页面名称" path="page_name">
          <n-input
            v-model:value="createForm.page_name"
            placeholder="请输入页面名称"
          />
        </n-form-item>
        <n-form-item label="页面描述" path="description">
          <n-input
            v-model:value="createForm.description"
            type="textarea"
            placeholder="请输入页面描述"
          />
        </n-form-item>
        <n-form-item label="布局类型" path="layout_type">
          <n-select
            v-model:value="createForm.layout_type"
            :options="layoutOptions"
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showCreateModal = false">取消</n-button>
          <n-button
            type="primary"
            :loading="creating"
            @click="handleCreateSubmit"
            >确定</n-button
          >
        </n-space>
      </template>
    </n-modal>

    <!-- 草稿恢复弹窗 -->
    <DraftRecoveryModal ref="draftRecoveryModalRef" />

    <!-- 页面预览弹窗 -->
    <PagePreviewModal ref="pagePreviewModalRef" :page-info="pageInfo" :layout="layout" />

    <!-- 发布对话框 -->
    <PublishDialog
      ref="publishDialogRef"
      :page-info="pageInfo"
      @published="onPagePublished"
      @unpublished="onPageUnpublished"
    />

    <!-- 右键上下文菜单 -->
    <ContextMenu
      ref="contextMenuRef"
      :component="contextMenuTarget.col"
      :can-paste="!!clipboardData"
      :is-first="contextMenuTarget.colIndex === 0"
      :is-last="contextMenuTarget.row && contextMenuTarget.colIndex === contextMenuTarget.row.cols.length - 1"
      @copy="handleContextCopy"
      @cut="handleContextCut"
      @paste="handleContextPaste"
      @delete="handleContextDelete"
      @duplicate="handleContextDuplicate"
      @move-up="handleContextMoveUp"
      @move-down="handleContextMoveDown"
      @lock="handleContextLock"
      @unlock="handleContextUnlock"
      @hide="handleContextHide"
      @show="handleContextShow"
      @edit-style="handleContextEditStyle"
    />

    <!-- 主题配置面板 -->
    <ThemeConfigPanel
      ref="themeConfigPanelRef"
      :page-theme="pageTheme"
      @apply="handleThemeApply"
    />

    <!-- 历史记录面板 -->
    <HistoryPanel
      ref="historyPanelRef"
      :history="enhancedHistoryList"
      :current-index="enhancedHistoryIndex"
      :can-undo="enhancedCanUndo"
      :can-redo="enhancedCanRedo"
      @undo="handleHistoryUndo"
      @redo="handleHistoryRedo"
      @jump="handleHistoryJump"
      @clear="handleHistoryClear"
    />

    <!-- 导入导出对话框 -->
    <ImportExportDialog
      ref="importExportDialogRef"
      :page-info="pageInfo"
      :layout="layout"
      :theme="pageTheme"
      @import="handleImportData"
    />

    <!-- 组件市场 -->
    <ComponentMarket
      v-model:show="showComponentMarket"
      @installed="handleComponentInstalled"
      @uninstalled="handleComponentUninstalled"
    />
  </div>
</template>

<script setup>
import {
  ref,
  reactive,
  computed,
  watch,
  onMounted,
  onUnmounted,
  h,
  defineAsyncComponent,
} from "vue";
import { useRoute, useRouter } from "vue-router";
import ComponentPreviewRenderer from "./components/ComponentPreviewRenderer.vue";
import {
  useMessage,
  NButton,
  NIcon,
  NTag,
  NEmpty,
  NGrid,
  NGi,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSwitch,
  NSlider,
  NDivider,
  NSelect,
  NColorPicker,
  NTooltip,
  NCollapse,
  NCollapseItem,
  NTabs,
  NTabPane,
  NAlert,
  NModal,
  NDataTable,
  NButtonGroup,
  NSpace,
  NDropdown,
} from "naive-ui";
import {
  Save as SaveIcon,
  Eye as PreviewIcon,
  Apps as AppsIcon,
  Add as AddIcon,
  Trash as DeleteIcon,
  Close as CloseIcon,
  Settings as SettingsIcon,
  Image as ImageIcon,
  BarChart as ChartIcon,
  List as ListIcon,
  HelpCircle as HelpCircleIcon,
  FolderOpen as FolderOpenIcon,
  Search as SearchIcon,
  Construct as ConstructIcon,
  ChevronBack as ChevronBackIcon,
  ChevronForward as ChevronForwardIcon,
  ReturnUpBack as ReturnUpBackIcon,
  ReturnUpForward as ReturnUpForwardIcon,
  CodeWorking as ButtonIcon,
  Reader as TextIcon,
  Remove as RemoveIcon,
  PieChart as PieChartIcon,
  CloudOutline as CloudUploadIcon,
  CheckmarkCircle as CheckmarkCircleIcon,
  ToggleOutline as ToggleIcon,
  CalendarOutline as CalendarIcon,
  StarOutline as StarIcon,
  OptionsOutline as OptionsIcon,
  PrismOutline as PrismIcon,
  NotificationsOutline as NotificationsIcon,
  PersonOutline as PersonIcon,
  SquareOutline as SquareIcon,
  ChevronDownOutline as ChevronDownIcon,
  NavigateOutline as NavigateIcon,
  BanOutline as BanIcon,
  Grid as TableIcon,
  GridOutline as GridIcon,
  MoveOutline as MoveIcon,
  GitCompareOutline as AlignIcon,
  TimeOutline as TimeIcon,
  StatsChartOutline as StatsChartIcon,
  SpeedometerOutline as SpeedometerIcon,
  HardwareChipOutline as HardwareChipIcon,
  AlertCircleOutline as AlertCircleIcon,
  EllipsisVertical as EllipsisVerticalIcon,
  Contract as ContractIcon,
  Expand as ExpandIcon,
  Scan as ScanIcon,
  Exit as ExitIcon,
  Copy as CopyIcon,
  Download as DownloadIcon,
  Trash as TrashIcon,
  Help as HelpIcon,
  RocketOutline as RocketIcon,
  ColorPaletteOutline as ColorPaletteIcon,
  GitBranchOutline as TreeIcon,
} from "@vicons/ionicons5";
import {
  getPageConfigByCode,
  updatePageConfig,
  getPageConfigList,
  createPageConfig,
} from "@/api/v2/page-config";
import { uiComponentApi } from "@/api/v2/ui-component";
import { dataViewApi } from "@/api/v2/data-view";
import ComponentLibrary from "./components/ComponentLibrary.vue";
import PropertyPanel from "./components/PropertyPanel.vue";
import DraftRecoveryModal from "./components/DraftRecoveryModal.vue";
import PagePreviewModal from "./components/PagePreviewModal.vue";
import PublishDialog from "./components/PublishDialog.vue";
import ContextMenu from "./components/ContextMenu.vue";
import AlignmentGuides from "./components/AlignmentGuides.vue";
import ThemeConfigPanel from "./components/ThemeConfigPanel.vue";
import HistoryPanel from "./components/HistoryPanel.vue";
import ImportExportDialog from "./components/ImportExportDialog.vue";
import FreeCanvas from "./components/layout/FreeCanvas.vue";
import { ComponentMarket } from "./components/market";
import { useShortcuts } from "./composables/useShortcuts";
import { useHistory } from "./composables/useHistory";
import { useClipboard } from "./composables/useClipboard";
import { useSelection } from "./composables/useSelection";
import { useAlignmentGuides } from "./composables/useAlignmentGuides";
import { useFreeLayout } from "./composables/useFreeLayout";
import { useComponentMarketSingleton } from "./composables/useComponentMarket";
import { 
  convertGridToFree, 
  convertFreeToGrid,
  DEFAULT_GRID_TO_FREE_OPTIONS,
  DEFAULT_FREE_TO_GRID_OPTIONS,
} from "./utils/layoutConverter";

const route = useRoute();
const router = useRouter();
const message = useMessage();

// State
const loading = ref(false);
const saving = ref(false);
const creating = ref(false);
const hasUnsavedChanges = ref(false);
const pageInfo = ref({});
const layout = reactive({ rows: [] });
const selectedComponent = ref(null);
const dragOverCol = ref(null);
const dragOverRow = ref(null);
// 拖拽状态信息
const dragInfo = reactive({
  isDragging: false,
  currentCode: null,
});
const showPageSelector = ref(false);
const showCreateModal = ref(false);
const searchKeyword = ref("");
const showLeftPanel = ref(true);
const showRightPanel = ref(true);

// 画布缩放状态
const canvasZoom = ref(100);

// 设计器专注模式状态（隐藏左右面板）
const isDesignerFullscreen = ref(false);

// 保存进入专注模式前的面板状态
const panelStateBeforeFullscreen = reactive({
  leftPanel: true,
  rightPanel: true,
});

// 切换设计器专注模式
const toggleDesignerFullscreen = () => {
  if (!isDesignerFullscreen.value) {
    // 进入专注模式：保存当前面板状态，然后隐藏面板
    panelStateBeforeFullscreen.leftPanel = showLeftPanel.value;
    panelStateBeforeFullscreen.rightPanel = showRightPanel.value;
    showLeftPanel.value = false;
    showRightPanel.value = false;
    isDesignerFullscreen.value = true;
  } else {
    // 退出专注模式：恢复面板状态
    showLeftPanel.value = panelStateBeforeFullscreen.leftPanel;
    showRightPanel.value = panelStateBeforeFullscreen.rightPanel;
    isDesignerFullscreen.value = false;
  }
};

// 设计器容器引用
const designerContainerRef = ref(null);

// 全屏状态（设计器页面全屏，不包括系统菜单和header）
const isFullscreen = ref(false);

// 切换全屏模式
const toggleFullscreen = () => {
  if (!designerContainerRef.value) return;
  
  if (!document.fullscreenElement) {
    designerContainerRef.value.requestFullscreen().then(() => {
      isFullscreen.value = true;
    }).catch((err) => {
      console.error('无法进入全屏模式:', err);
    });
  } else {
    document.exitFullscreen().then(() => {
      isFullscreen.value = false;
    }).catch((err) => {
      console.error('无法退出全屏模式:', err);
    });
  }
};

// 监听全屏状态变化
onMounted(() => {
  document.addEventListener('fullscreenchange', () => {
    isFullscreen.value = !!document.fullscreenElement;
  });
});

// 缩放函数
const zoomIn = () => {
  if (canvasZoom.value < 150) {
    canvasZoom.value = Math.min(150, canvasZoom.value + 10);
  }
};

const zoomOut = () => {
  if (canvasZoom.value > 50) {
    canvasZoom.value = Math.max(50, canvasZoom.value - 10);
  }
};

const resetZoom = () => {
  canvasZoom.value = 100;
};
const showGridLines = ref(false);
const showAlignmentGuides = ref(true);
const layoutMode = ref('grid'); // 'grid' | 'free'
const selectedRow = ref(null);
const leftPanelWidth = 280;
const rightPanelWidth = 320;

// 自由布局状态
const freeLayoutState = reactive({
  components: [],
  groups: [],
  canvasSize: { width: 1200, height: 800 },
  gridSize: 10,
  showGrid: true,
  snapToGrid: true,
  snapToComponent: true,
  backgroundColor: '#ffffff',
});

// 自由布局 composable
const {
  state: freeLayoutComposableState,
  alignmentLines: freeLayoutAlignmentLinesRef,
  selectedComponents: freeLayoutSelectedComponents,
  selectComponent: freeLayoutSelectComponent,
  clearSelection: freeLayoutClearSelection,
  selectByRect: freeLayoutSelectByRect,
  moveComponent: freeLayoutMoveComponent,
  resizeComponent: freeLayoutResizeComponent,
  addComponent: freeLayoutAddComponent,
  removeComponent: freeLayoutRemoveComponent,
  startDrag: freeLayoutStartDrag,
  updateDrag: freeLayoutUpdateDrag,
  endDrag: freeLayoutEndDrag,
  startResize: freeLayoutStartResize,
  updateResize: freeLayoutUpdateResize,
  endResize: freeLayoutEndResize,
  loadComponents: freeLayoutLoadComponents,
} = useFreeLayout({
  onChange: (components) => {
    freeLayoutState.components = components;
    hasUnsavedChanges.value = true;
  },
});

// 自由布局选中的组件 ID 列表
const freeLayoutSelectedIds = computed(() => freeLayoutComposableState.selectedIds);

// 自由布局对齐辅助线
const freeLayoutAlignmentLines = computed(() => freeLayoutAlignmentLinesRef.value);

// 同步 freeLayoutState 到 composable
watch(() => freeLayoutState.components, (newComponents) => {
  // 当 freeLayoutState.components 变化时，同步到 composable
  if (newComponents && newComponents.length > 0) {
    // 检查是否需要同步（避免循环更新）
    const composableIds = freeLayoutComposableState.components.map(c => c.id).sort().join(',');
    const stateIds = newComponents.map(c => c.id).sort().join(',');
    if (composableIds !== stateIds) {
      freeLayoutLoadComponents(newComponents);
    }
  }
}, { immediate: true, deep: true });

// 多选管理
const {
  selectedItems,
  hasSelection: hasMultiSelection,
  isMultiSelect,
  selectionCount,
  isSelected: isItemSelected,
  isColSelected,
  handleClick: handleSelectionClick,
  selectAll: selectAllItems,
  clearSelection,
  deleteSelected,
  updateSelectedProps,
  getSelectedComponents,
  selectionBox,
  startBoxSelection,
  updateBoxSelection,
  endBoxSelection,
  cancelBoxSelection,
  getBoxSelectionStyle
} = useSelection(layout);

// Auto Save State
const isAutoSaving = ref(false);
const lastAutoSaveTime = ref(null);

// 对齐辅助线
const alignmentGuidesRef = ref(null);
const {
  enabled: alignmentEnabled,
  draggingRect,
  otherRects,
  startDrag: startAlignmentDrag,
  updateDragRect,
  endDrag: endAlignmentDrag,
  handleSnap,
  toggleEnabled: toggleAlignmentGuides,
} = useAlignmentGuides({ enabled: true });
const hasDraft = ref(false);

// Modal Refs
const draftRecoveryModalRef = ref(null);
const pagePreviewModalRef = ref(null);
const publishDialogRef = ref(null);
const componentLibraryRef = ref(null);
const contextMenuRef = ref(null);
const themeConfigPanelRef = ref(null);
const historyPanelRef = ref(null);
const importExportDialogRef = ref(null);

// 组件市场状态
const showComponentMarket = ref(false);

// 组件市场事件处理
const handleComponentInstalled = (component) => {
  console.log('组件已安装:', component);
  // 刷新组件列表
  fetchComponents();
};

const handleComponentUninstalled = (component) => {
  console.log('组件已卸载:', component);
  // 刷新组件列表
  fetchComponents();
};

// Page Theme
const pageTheme = ref({});

// 增强历史记录管理
const layoutStateRef = ref({ rows: [] });
const {
  history: enhancedHistoryList,
  currentIndex: enhancedHistoryIndex,
  canUndo: enhancedCanUndo,
  canRedo: enhancedCanRedo,
  pushHistory: enhancedPushHistory,
  undo: enhancedUndo,
  redo: enhancedRedo,
  jumpTo: enhancedJumpTo,
  clearHistory: enhancedClearHistory,
  initialize: enhancedHistoryInit,
} = useHistory(layoutStateRef, { maxHistory: 50 });

// Context Menu State
const contextMenuTarget = reactive({
  col: null,
  row: null,
  rowIndex: -1,
  colIndex: -1
});
const clipboardData = ref(null);

// Data Sources
const componentList = ref([]);
const dataViewOptions = ref([]);

// Page Selector State
const pageList = ref([]);
const loadingPages = ref(false);
const pagination = reactive({
  page: 1,
  pageSize: 10,
  itemCount: 0,
});

const pageColumns = [
  { title: "页面名称", key: "page_name" },
  { title: "编码", key: "page_code" },
  {
    title: "操作",
    key: "actions",
    render(row) {
      return h(
        NButton,
        {
          size: "small",
          type: "primary",
          onClick: () => selectPage(row),
        },
        { default: () => "设计" }
      );
    },
  },
];

// Create Form
const createFormRef = ref(null);
const createForm = reactive({
  page_code: "",
  page_name: "",
  description: "",
  layout_type: "grid",
});

const layoutOptions = [
  { label: "栅格布局 (Grid)", value: "grid" },
  { label: "自由布局 (Free)", value: "free" },
];

// More Options Dropdown
const moreOptions = computed(() => [
  {
    label: '发布页面',
    key: 'publish',
    icon: () => h(NIcon, null, { default: () => h(RocketIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    type: 'divider',
    key: 'd1',
  },
  {
    label: '组件市场',
    key: 'market',
    icon: () => h(NIcon, null, { default: () => h(AppsIcon) }),
  },
  {
    label: '操作历史',
    key: 'history',
    icon: () => h(NIcon, null, { default: () => h(TimeIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    label: '主题配置',
    key: 'theme',
    icon: () => h(NIcon, null, { default: () => h(ColorPaletteIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    label: '导出配置',
    key: 'export',
    icon: () => h(NIcon, null, { default: () => h(DownloadIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    label: '导入配置',
    key: 'import',
    icon: () => h(NIcon, null, { default: () => h(CloudUploadIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    label: '复制页面',
    key: 'duplicate',
    icon: () => h(NIcon, null, { default: () => h(CopyIcon) }),
    disabled: !pageInfo.value.id,
  },
  {
    type: 'divider',
    key: 'd2',
  },
  {
    label: '删除页面',
    key: 'delete',
    icon: () => h(NIcon, null, { default: () => h(TrashIcon) }),
    disabled: !pageInfo.value.id,
    props: {
      style: { color: '#e03e3e' },
    },
  },
  {
    type: 'divider',
    key: 'd3',
  },
  {
    label: '帮助',
    key: 'help',
    icon: () => h(NIcon, null, { default: () => h(HelpIcon) }),
  },
]);

const handleMoreAction = (key) => {
  switch (key) {
    case 'publish':
      handlePublish();
      break;
    case 'market':
      handleOpenMarket();
      break;
    case 'history':
      handleOpenHistory();
      break;
    case 'theme':
      handleThemeConfig();
      break;
    case 'export':
      handleExport();
      break;
    case 'import':
      handleImport();
      break;
    case 'duplicate':
      handleDuplicate();
      break;
    case 'delete':
      handleDelete();
      break;
    case 'help':
      handleHelp();
      break;
  }
};

const handleOpenHistory = () => {
  if (!pageInfo.value.id) {
    message.warning('请先选择或创建页面');
    return;
  }
  historyPanelRef.value?.open();
};

const handleHistoryUndo = () => {
  if (enhancedUndo()) {
    layout.rows = [...layoutStateRef.value.rows];
    message.info('已撤销');
  }
};

const handleHistoryRedo = () => {
  if (enhancedRedo()) {
    layout.rows = [...layoutStateRef.value.rows];
    message.info('已重做');
  }
};

const handleHistoryJump = (index) => {
  if (enhancedJumpTo(index)) {
    layout.rows = [...layoutStateRef.value.rows];
    message.info(`已跳转到第 ${index + 1} 步`);
  }
};

const handleHistoryClear = () => {
  enhancedClearHistory();
  message.success('历史记录已清空');
};

// 记录布局变更到历史
const recordLayoutChange = (type, description, details) => {
  layoutStateRef.value = { rows: [...layout.rows] };
  enhancedPushHistory(type, description, details);
};

const handleThemeConfig = () => {
  if (!pageInfo.value.id) {
    message.warning('请先选择或创建页面');
    return;
  }
  themeConfigPanelRef.value?.open(pageTheme.value);
};

const handleThemeApply = (theme) => {
  pageTheme.value = theme;
  // 将主题配置保存到布局配置中
  layout.theme = theme;
  hasUnsavedChanges.value = true;
  message.success('主题配置已应用');
};

// 布局模式切换
const setLayoutMode = async (mode) => {
  if (layoutMode.value === mode) return;
  
  const previousMode = layoutMode.value;
  
  try {
    if (mode === 'free' && layout.rows.length > 0) {
      // 从栅格布局转换到自由布局
      const result = convertGridToFree(layout.rows, DEFAULT_GRID_TO_FREE_OPTIONS);
      
      if (!result.success) {
        message.error(result.error || '布局转换失败');
        return;
      }
      
      // 保存转换后的自由布局配置
      if (result.data?.freeConfig) {
        freeLayoutState.components = result.data.freeConfig.components;
        freeLayoutState.groups = result.data.freeConfig.groups || [];
        freeLayoutState.canvasSize = result.data.freeConfig.canvasSize;
      }
      
      // 显示转换警告
      if (result.warnings && result.warnings.length > 0) {
        message.warning(`转换完成，但有 ${result.warnings.length} 条警告`);
        console.log('布局转换警告:', result.warnings);
      } else {
        message.success('已切换到自由布局模式');
      }
    } else if (mode === 'grid' && freeLayoutState.components.length > 0) {
      // 从自由布局转换到栅格布局
      const result = convertFreeToGrid(freeLayoutState.components, DEFAULT_FREE_TO_GRID_OPTIONS);
      
      if (!result.success) {
        message.error(result.error || '布局转换失败');
        return;
      }
      
      // 保存转换后的栅格布局配置
      if (result.data?.gridConfig) {
        layout.rows = result.data.gridConfig.rows;
      }
      
      // 显示转换警告
      if (result.warnings && result.warnings.length > 0) {
        message.warning(`转换完成，但有 ${result.warnings.length} 条警告。自由布局的精确位置信息可能丢失。`);
        console.log('布局转换警告:', result.warnings);
      } else {
        message.success('已切换到栅格布局模式');
      }
    } else if (mode === 'free') {
      message.info('切换到自由布局模式');
    } else {
      message.info('切换到栅格布局模式');
    }
    
    layoutMode.value = mode;
    hasUnsavedChanges.value = true;
    
    // 记录到历史
    recordLayoutChange('layout', `切换到${mode === 'free' ? '自由' : '栅格'}布局`);
  } catch (error) {
    console.error('布局模式切换失败:', error);
    message.error('布局模式切换失败');
    layoutMode.value = previousMode;
  }
};

// ==================== 自由布局事件处理 ====================

/** 选择组件 */
const handleFreeLayoutSelect = (id, addToSelection) => {
  freeLayoutSelectComponent(id, addToSelection);
  // 同步选中状态到属性面板
  const component = freeLayoutState.components.find(c => c.id === id);
  if (component) {
    selectedComponent.value = {
      id: component.id,
      component: component.type,
      props: component.props,
      position: component.position,
      size: component.size,
    };
  }
};

/** 清除选择 */
const handleFreeLayoutClearSelection = () => {
  freeLayoutClearSelection();
  selectedComponent.value = null;
};

/** 框选 */
const handleFreeLayoutBoxSelect = (rect) => {
  freeLayoutSelectByRect(rect);
};

/** 开始拖拽 */
const handleFreeLayoutDragStart = (id, position) => {
  freeLayoutStartDrag(id, position);
};

/** 拖拽中 */
const handleFreeLayoutDrag = (id, position) => {
  freeLayoutUpdateDrag(position);
};

/** 结束拖拽 */
const handleFreeLayoutDragEnd = (id) => {
  freeLayoutEndDrag();
  hasUnsavedChanges.value = true;
  recordLayoutChange('move', '移动组件');
};

/** 开始调整大小 */
const handleFreeLayoutResizeStart = (id, direction, position) => {
  freeLayoutStartResize(id, direction, position);
};

/** 调整大小中 */
const handleFreeLayoutResize = (id, position) => {
  freeLayoutUpdateResize(position);
};

/** 结束调整大小 */
const handleFreeLayoutResizeEnd = (id) => {
  freeLayoutEndResize();
  hasUnsavedChanges.value = true;
  recordLayoutChange('resize', '调整组件大小');
};

/** 右键菜单 */
const handleFreeLayoutContextMenu = (event, component) => {
  if (component) {
    // 显示组件右键菜单
    contextMenuTarget.col = {
      id: component.id,
      component: component.type,
      props: component.props,
    };
    contextMenuRef.value?.show(event);
  }
};

/** 双击组件 */
const handleFreeLayoutDblClick = (component) => {
  // 双击进入编辑模式或打开属性面板
  selectedComponent.value = {
    id: component.id,
    component: component.type,
    props: component.props,
    position: component.position,
    size: component.size,
  };
  showRightPanel.value = true;
};

/** 拖放组件到画布 */
const handleFreeLayoutDrop = (type, position, data) => {
  console.log('handleFreeLayoutDrop:', type, position, data);
  
  // 从组件库拖放新组件
  const defaultSize = { width: 200, height: 150 };
  
  // 生成唯一 ID
  const componentId = `comp_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  
  // 计算新的 zIndex
  const maxZIndex = freeLayoutState.components.length > 0 
    ? Math.max(...freeLayoutState.components.map(c => c.zIndex || 0)) + 1 
    : 1;
  
  // 创建新组件
  const newComponent = {
    id: componentId,
    type: type,
    position: {
      x: Math.round(position.x / freeLayoutState.gridSize) * freeLayoutState.gridSize,
      y: Math.round(position.y / freeLayoutState.gridSize) * freeLayoutState.gridSize,
    },
    size: defaultSize,
    zIndex: maxZIndex,
    locked: false,
    hidden: false,
    props: data?.props || { title: getComponentName(type) },
  };
  
  // 添加到 freeLayoutState
  freeLayoutState.components = [...freeLayoutState.components, newComponent];
  
  // 同步到 composable
  freeLayoutLoadComponents(freeLayoutState.components);
  
  // 选中新组件
  freeLayoutSelectComponent(componentId, false);
  selectedComponent.value = {
    id: newComponent.id,
    component: newComponent.type,
    props: newComponent.props,
    position: newComponent.position,
    size: newComponent.size,
  };
  
  hasUnsavedChanges.value = true;
  recordLayoutChange('add', `添加组件: ${type}`);
  message.success(`已添加组件: ${getComponentName(type)}`);
};

const handlePublish = () => {
  if (!pageInfo.value.id) {
    message.warning('请先选择或创建页面');
    return;
  }
  publishDialogRef.value?.open();
};

const handleExport = () => {
  if (!pageInfo.value.id) {
    message.warning('请先选择或创建页面');
    return;
  }
  importExportDialogRef.value?.open('export');
};

const handleImport = () => {
  if (!pageInfo.value.id) {
    message.warning('请先选择或创建页面');
    return;
  }
  importExportDialogRef.value?.open('import');
};

const handleImportData = (importData) => {
  if (importData.layout) {
    layout.rows = importData.layout.rows || [];
    hasUnsavedChanges.value = true;
  }
  if (importData.theme) {
    pageTheme.value = importData.theme;
  }
  // 记录到历史
  recordLayoutChange('layout', '导入配置');
};

const handleDuplicate = () => {
  message.info('复制页面功能开发中');
};

const handleDelete = () => {
  message.info('删除页面功能开发中');
};

const handleHelp = () => {
  message.info('帮助文档开发中');
};

// 大纲树重排序处理
const handleReorderComponent = (data) => {
  const { sourceRowIndex, sourceColIndex, targetRowIndex, targetColIndex, dropPosition } = data;
  
  // 简单实现：交换组件位置
  if (sourceRowIndex !== undefined && sourceColIndex !== undefined &&
      targetRowIndex !== undefined && targetColIndex !== undefined) {
    const sourceRow = layout.rows[sourceRowIndex];
    const targetRow = layout.rows[targetRowIndex];
    
    if (sourceRow && targetRow) {
      const sourceCol = sourceRow.cols[sourceColIndex];
      const targetCol = targetRow.cols[targetColIndex];
      
      if (sourceCol && targetCol) {
        // 交换组件
        const tempComponent = sourceCol.component;
        const tempProps = sourceCol.props;
        
        sourceCol.component = targetCol.component;
        sourceCol.props = targetCol.props;
        
        targetCol.component = tempComponent;
        targetCol.props = tempProps;
        
        pushHistory('重排序组件');
        message.success('组件位置已调整');
      }
    }
  }
};

// 模板应用处理
const handleApplyTemplate = (template) => {
  if (!template?.config?.rows) {
    message.warning('模板配置无效');
    return;
  }
  
  // 将模板的行添加到当前布局
  const templateRows = JSON.parse(JSON.stringify(template.config.rows));
  templateRows.forEach(row => {
    layout.rows.push(row);
  });
  
  pushHistory(`应用模板: ${template.name}`);
  message.success(`已添加模板"${template.name}"到画布`);
};

// 模板预览处理
const handlePreviewTemplate = (template) => {
  // 预览在 TemplatePanel 内部处理，这里可以添加额外逻辑
  console.log('预览模板:', template.name);
};

// ==================== 右键上下文菜单处理 ====================

// 显示右键菜单
const showContextMenu = (event, col, row, rowIndex, colIndex) => {
  // 先选中组件
  selectComponent(col);
  
  // 保存目标信息
  contextMenuTarget.col = col;
  contextMenuTarget.row = row;
  contextMenuTarget.rowIndex = rowIndex;
  contextMenuTarget.colIndex = colIndex;
  
  // 显示菜单
  contextMenuRef.value?.show(event.clientX, event.clientY);
};

// 复制组件
const handleContextCopy = () => {
  if (!contextMenuTarget.col?.component) return;
  
  clipboardData.value = {
    component: contextMenuTarget.col.component,
    props: JSON.parse(JSON.stringify(contextMenuTarget.col.props || {})),
    span: contextMenuTarget.col.span
  };
  message.success('已复制组件');
};

// 剪切组件
const handleContextCut = () => {
  if (!contextMenuTarget.col?.component) return;
  
  // 先复制
  handleContextCopy();
  
  // 再删除
  contextMenuTarget.col.component = null;
  contextMenuTarget.col.props = {};
  
  pushHistory('剪切组件');
  message.success('已剪切组件');
};

// 粘贴组件
const handleContextPaste = () => {
  if (!clipboardData.value) {
    message.warning('剪贴板为空');
    return;
  }
  
  // 如果目标位置已有组件，提示确认
  if (contextMenuTarget.col?.component) {
    contextMenuTarget.col.component = clipboardData.value.component;
    contextMenuTarget.col.props = JSON.parse(JSON.stringify(clipboardData.value.props));
  } else {
    contextMenuTarget.col.component = clipboardData.value.component;
    contextMenuTarget.col.props = JSON.parse(JSON.stringify(clipboardData.value.props));
  }
  
  pushHistory('粘贴组件');
  message.success('已粘贴组件');
};

// 删除组件
const handleContextDelete = () => {
  if (!contextMenuTarget.col) return;
  
  contextMenuTarget.col.component = null;
  contextMenuTarget.col.props = {};
  selectedComponent.value = null;
  
  pushHistory('删除组件');
  message.success('已删除组件');
};

// 批量删除选中的组件
const handleBatchDelete = () => {
  if (!isMultiSelect.value) return;
  
  const count = selectionCount.value;
  deleteSelected();
  selectedComponent.value = null;
  
  pushHistory(`批量删除 ${count} 个组件`);
  message.success(`已删除 ${count} 个组件`);
};

// 复制组件（在同一行创建副本）
const handleContextDuplicate = () => {
  if (!contextMenuTarget.col?.component || !contextMenuTarget.row) return;
  
  const newCol = {
    span: contextMenuTarget.col.span,
    component: contextMenuTarget.col.component,
    props: JSON.parse(JSON.stringify(contextMenuTarget.col.props || {}))
  };
  
  // 在当前列后面插入
  contextMenuTarget.row.cols.splice(contextMenuTarget.colIndex + 1, 0, newCol);
  
  pushHistory('复制组件');
  message.success('已复制组件');
};

// 上移组件
const handleContextMoveUp = () => {
  if (!contextMenuTarget.row || contextMenuTarget.colIndex <= 0) return;
  
  const cols = contextMenuTarget.row.cols;
  const currentIndex = contextMenuTarget.colIndex;
  
  // 交换位置
  [cols[currentIndex], cols[currentIndex - 1]] = [cols[currentIndex - 1], cols[currentIndex]];
  
  pushHistory('上移组件');
  message.success('已上移组件');
};

// 下移组件
const handleContextMoveDown = () => {
  if (!contextMenuTarget.row) return;
  
  const cols = contextMenuTarget.row.cols;
  const currentIndex = contextMenuTarget.colIndex;
  
  if (currentIndex >= cols.length - 1) return;
  
  // 交换位置
  [cols[currentIndex], cols[currentIndex + 1]] = [cols[currentIndex + 1], cols[currentIndex]];
  
  pushHistory('下移组件');
  message.success('已下移组件');
};

// 锁定组件
const handleContextLock = () => {
  if (!contextMenuTarget.col) return;
  
  contextMenuTarget.col.locked = true;
  pushHistory('锁定组件');
  message.success('已锁定组件');
};

// 解锁组件
const handleContextUnlock = () => {
  if (!contextMenuTarget.col) return;
  
  contextMenuTarget.col.locked = false;
  pushHistory('解锁组件');
  message.success('已解锁组件');
};

// 隐藏组件
const handleContextHide = () => {
  if (!contextMenuTarget.col) return;
  
  contextMenuTarget.col.hidden = true;
  pushHistory('隐藏组件');
  message.success('已隐藏组件');
};

// 显示组件
const handleContextShow = () => {
  if (!contextMenuTarget.col) return;
  
  contextMenuTarget.col.hidden = false;
  pushHistory('显示组件');
  message.success('已显示组件');
};

// 编辑样式（打开属性面板）
const handleContextEditStyle = () => {
  if (!contextMenuTarget.col) return;
  
  // 确保右侧面板显示
  showRightPanel.value = true;
  // 选中组件
  selectComponent(contextMenuTarget.col);
  message.info('请在右侧属性面板编辑样式');
};

// ==================== 右键上下文菜单处理结束 ====================

// Publish event handlers
const onPagePublished = async (data) => {
  message.success(`页面已发布，路由: ${data.route_path}`);
  // Refresh page info to get updated publish status
  await fetchPageConfig(pageInfo.value.page_code);
  
  // Refresh dynamic routes to include the newly published page
  try {
    const { dynamicPageRouteManager } = await import('@/router/dynamic-page-routes');
    await dynamicPageRouteManager.refreshAllRoutes();
    console.log('Dynamic page routes refreshed after publish');
  } catch (error) {
    console.error('Failed to refresh dynamic routes:', error);
  }
};

const onPageUnpublished = async () => {
  message.success('页面已取消发布');
  // Refresh page info to get updated publish status
  await fetchPageConfig(pageInfo.value.page_code);
  
  // Refresh dynamic routes to remove the unpublished page
  try {
    const { dynamicPageRouteManager } = await import('@/router/dynamic-page-routes');
    dynamicPageRouteManager.removePageRoute(pageInfo.value.id);
    console.log('Dynamic page route removed after unpublish');
  } catch (error) {
    console.error('Failed to remove dynamic route:', error);
  }
};

// History State for Undo/Redo
const canUndo = ref(false);
const canRedo = ref(false);
const historyStacks = ref([]);
const historyIndex = ref(-1);
const maxHistorySize = 50;

// History Functions
const initHistory = () => {
  historyStacks.value = [JSON.parse(JSON.stringify(layout))];
  historyIndex.value = 0;
  updateHistoryState();
};

const updateHistoryState = () => {
  canUndo.value = historyIndex.value > 0;
  canRedo.value = historyIndex.value < historyStacks.value.length - 1;
};

const pushHistory = (description) => {
  // 移除当前位置之后的历史
  if (historyIndex.value < historyStacks.value.length - 1) {
    historyStacks.value = historyStacks.value.slice(0, historyIndex.value + 1);
  }

  // 保存当前状态
  const snapshot = JSON.parse(JSON.stringify(layout));
  historyStacks.value.push(snapshot);

  // 限制历史数量
  if (historyStacks.value.length > maxHistorySize) {
    historyStacks.value.shift();
  } else {
    historyIndex.value++;
  }

  updateHistoryState();
  hasUnsavedChanges.value = true;
};

const handleUndo = () => {
  if (historyIndex.value > 0) {
    historyIndex.value--;
    const previousLayout = JSON.parse(
      JSON.stringify(historyStacks.value[historyIndex.value])
    );
    layout.rows = previousLayout.rows || [];
    selectedComponent.value = null;
    updateHistoryState();
    hasUnsavedChanges.value = true;
  }
};

const handleRedo = () => {
  if (historyIndex.value < historyStacks.value.length - 1) {
    historyIndex.value++;
    const nextLayout = JSON.parse(
      JSON.stringify(historyStacks.value[historyIndex.value])
    );
    layout.rows = nextLayout.rows || [];
    selectedComponent.value = null;
    updateHistoryState();
    hasUnsavedChanges.value = true;
  }
};

// Auto Save Functions
const getDraftKey = (code) => `page_designer_auto_save_${code}`;

const saveDraft = () => {
  if (!pageInfo.value.page_code) return;

  try {
    const draft = {
      pageCode: pageInfo.value.page_code,
      pageName: pageInfo.value.page_name,
      layout: JSON.parse(JSON.stringify(layout)),
      savedAt: new Date().toISOString(),
    };
    localStorage.setItem(
      getDraftKey(pageInfo.value.page_code),
      JSON.stringify(draft)
    );
    lastAutoSaveTime.value = new Date();
  } catch (error) {
    console.error("自动保存失败:", error);
  }
};

const loadDraft = () => {
  if (!pageInfo.value.page_code) return null;

  try {
    const draftStr = localStorage.getItem(
      getDraftKey(pageInfo.value.page_code)
    );
    if (draftStr) {
      const draft = JSON.parse(draftStr);
      hasDraft.value = true;
      lastAutoSaveTime.value = new Date(draft.savedAt);
      return draft;
    }
  } catch (error) {
    console.error("加载草稿失败:", error);
  }
  return null;
};

const getDraftTimeDescription = (date) => {
  if (!date) return "";
  const savedDate = new Date(date);
  const now = new Date();
  const diff = now.getTime() - savedDate.getTime();

  if (diff < 60000) {
    return "刚刚";
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)} 分钟前`;
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)} 小时前`;
  } else {
    return `${Math.floor(diff / 86400000)} 天前`;
  }
};

const deleteDraft = () => {
  if (!pageInfo.value.page_code) return;
  localStorage.removeItem(getDraftKey(pageInfo.value.page_code));
  hasDraft.value = false;
};

// Keyboard Shortcuts - 使用 useShortcuts composable
const { clipboard } = useClipboard();

// 获取当前选中组件的位置信息
const getSelectedComponentPosition = () => {
  if (!selectedComponent.value) return null;
  
  for (let rowIndex = 0; rowIndex < layout.rows.length; rowIndex++) {
    const row = layout.rows[rowIndex];
    const colIndex = row.cols.indexOf(selectedComponent.value);
    if (colIndex !== -1) {
      return { row, rowIndex, colIndex, col: selectedComponent.value };
    }
  }
  return null;
};

// 导航到指定位置的组件
const navigateToComponent = (rowIndex, colIndex) => {
  if (rowIndex >= 0 && rowIndex < layout.rows.length) {
    const row = layout.rows[rowIndex];
    if (colIndex >= 0 && colIndex < row.cols.length) {
      selectComponent(row.cols[colIndex]);
    }
  }
};

// 调整组件宽度
const adjustComponentSpan = (delta) => {
  const pos = getSelectedComponentPosition();
  if (!pos || !pos.col) return;
  
  const newSpan = Math.max(1, Math.min(24, (pos.col.span || 6) + delta));
  pos.col.span = newSpan;
  pushHistory('调整组件宽度');
};

// 初始化快捷键
const { shortcuts } = useShortcuts({
  onSave: () => handleSave(),
  onUndo: () => canUndo.value && handleUndo(),
  onRedo: () => canRedo.value && handleRedo(),
  onDelete: () => {
    const pos = getSelectedComponentPosition();
    if (pos) {
      removeComponent(pos.row, pos.colIndex);
    }
  },
  onEscape: () => {
    selectedComponent.value = null;
    contextMenuRef.value?.hide();
  },
  onCopy: () => {
    if (selectedComponent.value?.component) {
      clipboard.copyComponent(
        selectedComponent.value.component,
        selectedComponent.value.props || {},
        selectedComponent.value.span
      );
      message.success('已复制组件');
    }
  },
  onCut: () => {
    if (selectedComponent.value?.component) {
      clipboard.copyComponent(
        selectedComponent.value.component,
        selectedComponent.value.props || {},
        selectedComponent.value.span
      );
      const pos = getSelectedComponentPosition();
      if (pos) {
        pos.col.component = null;
        pos.col.props = {};
        pushHistory('剪切组件');
        message.success('已剪切组件');
      }
    }
  },
  onPaste: () => {
    const data = clipboard.getComponentData();
    if (!data) {
      message.warning('剪贴板为空');
      return;
    }
    if (selectedComponent.value) {
      selectedComponent.value.component = data.component;
      selectedComponent.value.props = JSON.parse(JSON.stringify(data.props));
      pushHistory('粘贴组件');
      message.success('已粘贴组件');
    }
  },
  onDuplicate: () => {
    const pos = getSelectedComponentPosition();
    if (!pos || !pos.col?.component) return;
    
    const newCol = {
      span: pos.col.span,
      component: pos.col.component,
      props: JSON.parse(JSON.stringify(pos.col.props || {}))
    };
    pos.row.cols.splice(pos.colIndex + 1, 0, newCol);
    pushHistory('复制组件');
    message.success('已复制组件');
  },
  onSelectAll: () => {
    // 全选功能
    selectAllItems();
    if (selectionCount.value > 0) {
      message.success(`已选中 ${selectionCount.value} 个组件`);
    } else {
      message.info('没有可选中的组件');
    }
  },
  onNavigateUp: () => {
    const pos = getSelectedComponentPosition();
    if (!pos) {
      // 没有选中，选中第一个
      if (layout.rows.length > 0 && layout.rows[0].cols.length > 0) {
        selectComponent(layout.rows[0].cols[0]);
      }
      return;
    }
    // 移动到上一行同位置
    navigateToComponent(pos.rowIndex - 1, pos.colIndex);
  },
  onNavigateDown: () => {
    const pos = getSelectedComponentPosition();
    if (!pos) {
      if (layout.rows.length > 0 && layout.rows[0].cols.length > 0) {
        selectComponent(layout.rows[0].cols[0]);
      }
      return;
    }
    navigateToComponent(pos.rowIndex + 1, pos.colIndex);
  },
  onNavigateLeft: () => {
    const pos = getSelectedComponentPosition();
    if (!pos) return;
    navigateToComponent(pos.rowIndex, pos.colIndex - 1);
  },
  onNavigateRight: () => {
    const pos = getSelectedComponentPosition();
    if (!pos) return;
    navigateToComponent(pos.rowIndex, pos.colIndex + 1);
  },
  onResizeLeft: () => adjustComponentSpan(-1),
  onResizeRight: () => adjustComponentSpan(1),
  onResizeUp: () => {
    // 可以用于调整其他属性，暂时不实现
  },
  onResizeDown: () => {
    // 可以用于调整其他属性，暂时不实现
  },
  onMoveUp: () => {
    const pos = getSelectedComponentPosition();
    if (!pos || pos.colIndex <= 0) return;
    const cols = pos.row.cols;
    [cols[pos.colIndex], cols[pos.colIndex - 1]] = [cols[pos.colIndex - 1], cols[pos.colIndex]];
    pushHistory('上移组件');
  },
  onMoveDown: () => {
    const pos = getSelectedComponentPosition();
    if (!pos || pos.colIndex >= pos.row.cols.length - 1) return;
    const cols = pos.row.cols;
    [cols[pos.colIndex], cols[pos.colIndex + 1]] = [cols[pos.colIndex + 1], cols[pos.colIndex]];
    pushHistory('下移组件');
  },
  onToggleLeftPanel: () => {
    showLeftPanel.value = !showLeftPanel.value;
  },
  onToggleRightPanel: () => {
    showRightPanel.value = !showRightPanel.value;
  },
  onZoomIn: () => zoomIn(),
  onZoomOut: () => zoomOut(),
  onResetZoom: () => resetZoom(),
  onSearch: () => {
    // 切换到组件库标签页
    componentLibraryRef.value?.switchTab('components');
  },
});

// Auto-save interval
let autoSaveInterval = null;

const startAutoSave = () => {
  if (autoSaveInterval) {
    clearInterval(autoSaveInterval);
  }
  autoSaveInterval = setInterval(() => {
    if (pageInfo.value.id && hasUnsavedChanges.value) {
      isAutoSaving.value = true;
      saveDraft();
      setTimeout(() => {
        isAutoSaving.value = false;
      }, 500);
    }
  }, 5000);
};

const stopAutoSave = () => {
  if (autoSaveInterval) {
    clearInterval(autoSaveInterval);
    autoSaveInterval = null;
  }
};

const systemComponents = [
  // Basic Components
  {
    component_code: "Container",
    component_name: "容器 (Container)",
    icon: "AppsIcon",
    description: "基础布局容器",
    category: "basic",
  },
  {
    component_code: "NButton",
    component_name: "按钮 (Button)",
    icon: "ButtonIcon",
    description: "触发操作",
    category: "basic",
    bindable_props: [
      {
        prop_name: "type",
        prop_type: "string",
        description: "类型 (primary, info, success, warning, error)",
      },
      { prop_name: "dashed", prop_type: "boolean", description: "虚线边框" },
      { prop_name: "round", prop_type: "boolean", description: "圆角" },
    ],
  },
  {
    component_code: "NText",
    component_name: "文本 (Text)",
    icon: "TextIcon",
    description: "展示文本内容",
    category: "basic",
    bindable_props: [
      { prop_name: "content", prop_type: "string", description: "文本内容" },
      { prop_name: "depth", prop_type: "number", description: "深度 (1-3)" },
      { prop_name: "italic", prop_type: "boolean", description: "斜体" },
    ],
  },
  {
    component_code: "NDivider",
    component_name: "分割线 (Divider)",
    icon: "DividerIcon",
    description: "内容分隔",
    category: "basic",
    bindable_props: [
      {
        prop_name: "title-placement",
        prop_type: "string",
        description: "标题位置 (left, center, right)",
      },
      { prop_name: "dashed", prop_type: "boolean", description: "虚线" },
    ],
  },
  {
    component_code: "NImage",
    component_name: "图片 (Image)",
    icon: "ImageIcon",
    description: "展示图片",
    category: "basic",
    bindable_props: [
      { prop_name: "src", prop_type: "string", description: "图片地址" },
      { prop_name: "width", prop_type: "number", description: "宽度" },
      { prop_name: "height", prop_type: "number", description: "高度" },
    ],
  },
  // Chart Components
  {
    component_code: "LineChart",
    component_name: "折线图 (Line Chart)",
    icon: "ChartIcon",
    description: "趋势分析，支持多系列、面积图",
    category: "chart",
    bindable_props: [
      { prop_name: "data", prop_type: "array", description: "图表数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "xField", prop_type: "string", description: "X轴字段" },
      { prop_name: "yField", prop_type: "string", description: "Y轴字段" },
      { prop_name: "title", prop_type: "string", description: "图表标题" },
      { prop_name: "smooth", prop_type: "boolean", description: "平滑曲线" },
      { prop_name: "areaStyle", prop_type: "boolean", description: "面积图模式" },
    ],
  },
  {
    component_code: "BarChart",
    component_name: "柱状图 (Bar Chart)",
    icon: "ChartIcon",
    description: "数据对比，支持堆叠、分组",
    category: "chart",
    bindable_props: [
      { prop_name: "data", prop_type: "array", description: "图表数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "xField", prop_type: "string", description: "X轴字段" },
      { prop_name: "yField", prop_type: "string", description: "Y轴字段" },
      { prop_name: "title", prop_type: "string", description: "图表标题" },
      { prop_name: "direction", prop_type: "string", description: "方向 (vertical/horizontal)" },
      { prop_name: "stacked", prop_type: "boolean", description: "堆叠模式" },
    ],
  },
  {
    component_code: "PieChart",
    component_name: "饼图 (Pie Chart)",
    icon: "PieChartIcon",
    description: "占比分析，支持环形图、玫瑰图",
    category: "chart",
    bindable_props: [
      { prop_name: "data", prop_type: "array", description: "图表数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "nameField", prop_type: "string", description: "名称字段" },
      { prop_name: "valueField", prop_type: "string", description: "值字段" },
      { prop_name: "title", prop_type: "string", description: "图表标题" },
      { prop_name: "chartType", prop_type: "string", description: "类型 (pie/doughnut/rose)" },
    ],
  },
  {
    component_code: "GaugeChart",
    component_name: "仪表盘 (Gauge)",
    icon: "SpeedometerIcon",
    description: "指标展示，支持刻度、颜色分段",
    category: "chart",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "当前值" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "min", prop_type: "number", description: "最小值" },
      { prop_name: "max", prop_type: "number", description: "最大值" },
      { prop_name: "title", prop_type: "string", description: "标题" },
      { prop_name: "unit", prop_type: "string", description: "单位" },
    ],
  },
  {
    component_code: "ProgressBar",
    component_name: "进度条 (Progress)",
    icon: "StatsChartIcon",
    description: "进度展示，支持线性、环形",
    category: "chart",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "当前值" },
      { prop_name: "max", prop_type: "number", description: "最大值" },
      { prop_name: "type", prop_type: "string", description: "类型 (line/circle/dashboard)" },
      { prop_name: "title", prop_type: "string", description: "标题" },
      { prop_name: "color", prop_type: "string", description: "颜色" },
    ],
  },
  {
    component_code: "NumberFlip",
    component_name: "数字翻牌器 (Number Flip)",
    icon: "StatsChartIcon",
    description: "数字动画展示，支持千分位",
    category: "chart",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "数值" },
      { prop_name: "decimals", prop_type: "number", description: "小数位数" },
      { prop_name: "prefix", prop_type: "string", description: "前缀" },
      { prop_name: "suffix", prop_type: "string", description: "后缀" },
      { prop_name: "thousandsSeparator", prop_type: "boolean", description: "千分位分隔" },
    ],
  },
  // Form Components
  {
    component_code: "NSwitch",
    component_name: "开关 (Switch)",
    icon: "ToggleIcon",
    description: "开关切换",
    category: "basic",
    bindable_props: [
      { prop_name: "value", prop_type: "boolean", description: "是否开启" },
      { prop_name: "disabled", prop_type: "boolean", description: "禁用" },
    ],
  },
  {
    component_code: "NInput",
    component_name: "输入框 (Input)",
    icon: "TextIcon",
    description: "文本输入",
    category: "basic",
    bindable_props: [
      {
        prop_name: "placeholder",
        prop_type: "string",
        description: "占位文本",
      },
      { prop_name: "type", prop_type: "string", description: "输入类型" },
      { prop_name: "disabled", prop_type: "boolean", description: "禁用" },
    ],
  },
  {
    component_code: "NSelect",
    component_name: "选择器 (Select)",
    icon: "ListIcon",
    description: "下拉选择",
    category: "basic",
    bindable_props: [
      {
        prop_name: "placeholder",
        prop_type: "string",
        description: "占位文本",
      },
      { prop_name: "multiple", prop_type: "boolean", description: "多选" },
      { prop_name: "disabled", prop_type: "boolean", description: "禁用" },
    ],
  },
  {
    component_code: "NDatePicker",
    component_name: "日期选择 (Date Picker)",
    icon: "CalendarIcon",
    description: "日期选择",
    category: "basic",
    bindable_props: [
      { prop_name: "type", prop_type: "string", description: "日期类型" },
      { prop_name: "clearable", prop_type: "boolean", description: "可清除" },
    ],
  },
  {
    component_code: "NRate",
    component_name: "评分 (Rate)",
    icon: "StarIcon",
    description: "星级评分",
    category: "basic",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "评分值" },
      { prop_name: "count", prop_type: "number", description: "星星数量" },
    ],
  },
  {
    component_code: "NSlider",
    component_name: "滑块 (Slider)",
    icon: "OptionsIcon",
    description: "数值滑块",
    category: "basic",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "当前值" },
      { prop_name: "min", prop_type: "number", description: "最小值" },
      { prop_name: "max", prop_type: "number", description: "最大值" },
    ],
  },
  {
    component_code: "NTag",
    component_name: "标签 (Tag)",
    icon: "PrismIcon",
    description: "标签标记",
    category: "basic",
    bindable_props: [
      { prop_name: "type", prop_type: "string", description: "类型" },
      { prop_name: "size", prop_type: "string", description: "大小" },
    ],
  },
  {
    component_code: "NBadge",
    component_name: "徽章 (Badge)",
    icon: "NotificationsIcon",
    description: "消息徽章",
    category: "basic",
    bindable_props: [
      { prop_name: "value", prop_type: "number", description: "徽章值" },
      { prop_name: "type", prop_type: "string", description: "类型" },
      { prop_name: "max", prop_type: "number", description: "最大值" },
    ],
  },
  {
    component_code: "NAvatar",
    component_name: "头像 (Avatar)",
    icon: "PersonIcon",
    description: "用户头像",
    category: "basic",
    bindable_props: [
      { prop_name: "src", prop_type: "string", description: "头像地址" },
      { prop_name: "size", prop_type: "number", description: "尺寸" },
      { prop_name: "round", prop_type: "boolean", description: "圆角" },
    ],
  },
  {
    component_code: "NCard",
    component_name: "卡片 (Card)",
    icon: "SquareIcon",
    description: "卡片容器",
    category: "basic",
    bindable_props: [
      { prop_name: "title", prop_type: "string", description: "卡片标题" },
      { prop_name: "content", prop_type: "string", description: "卡片内容" },
    ],
  },
  {
    component_code: "NCollapse",
    component_name: "折叠面板 (Collapse)",
    icon: "ChevronDownIcon",
    description: "可折叠内容",
    category: "basic",
    bindable_props: [
      { prop_name: "title", prop_type: "string", description: "面板标题" },
    ],
  },
  {
    component_code: "NBreadcrumb",
    component_name: "面包屑 (Breadcrumb)",
    icon: "NavigateIcon",
    description: "导航路径",
    category: "basic",
    bindable_props: [
      { prop_name: "items", prop_type: "string", description: "导航项" },
    ],
  },
  {
    component_code: "NEmpty",
    component_name: "空状态 (Empty)",
    icon: "BanIcon",
    description: "空状态提示",
    category: "basic",
    bindable_props: [
      {
        prop_name: "description",
        prop_type: "string",
        description: "描述文字",
      },
    ],
  },
  // Business Components
  {
    component_code: "DataTable",
    component_name: "数据表格 (Data Table)",
    icon: "TableIcon",
    description: "数据列表展示",
    category: "business",
    bindable_props: [
      { prop_name: "columns", prop_type: "string", description: "列配置" },
      { prop_name: "data", prop_type: "string", description: "数据源" },
    ],
  },
  {
    component_code: "Timeline",
    component_name: "时间线 (Timeline)",
    icon: "TimeIcon",
    description: "时间轴展示",
    category: "business",
    bindable_props: [
      { prop_name: "items", prop_type: "string", description: "时间线项" },
    ],
  },
  {
    component_code: "StatCard",
    component_name: "统计卡片 (Stat Card)",
    icon: "StatsChartIcon",
    description: "统计数据展示",
    category: "business",
    bindable_props: [
      { prop_name: "title", prop_type: "string", description: "标题" },
      { prop_name: "value", prop_type: "string", description: "数值" },
      { prop_name: "subtitle", prop_type: "string", description: "副标题" },
      { prop_name: "trend", prop_type: "number", description: "变化趋势" },
    ],
  },
  {
    component_code: "ProgressCard",
    component_name: "进度卡片 (Progress Card)",
    icon: "SpeedometerIcon",
    description: "进度展示",
    category: "business",
    bindable_props: [
      { prop_name: "title", prop_type: "string", description: "标题" },
      { prop_name: "value", prop_type: "number", description: "进度值" },
      { prop_name: "description", prop_type: "string", description: "描述" },
    ],
  },
  {
    component_code: "DeviceStatus",
    component_name: "设备状态 (Device Status)",
    icon: "HardwareChipIcon",
    description: "设备在线状态",
    category: "business",
    bindable_props: [
      { prop_name: "deviceName", prop_type: "string", description: "设备名称" },
      { prop_name: "status", prop_type: "string", description: "状态" },
      { prop_name: "lastUpdate", prop_type: "string", description: "最后更新" },
    ],
  },
  {
    component_code: "AlarmCard",
    component_name: "告警卡片 (Alarm Card)",
    icon: "AlertCircleIcon",
    description: "告警信息展示",
    category: "business",
    bindable_props: [
      { prop_name: "title", prop_type: "string", description: "告警标题" },
      { prop_name: "level", prop_type: "string", description: "告警级别" },
      { prop_name: "time", prop_type: "string", description: "告警时间" },
    ],
  },
  // Advanced Table Components
  {
    component_code: "EditableTable",
    component_name: "可编辑表格 (Editable Table)",
    icon: "TableIcon",
    description: "支持行内编辑、单元格编辑的表格",
    category: "advanced",
    bindable_props: [
      { prop_name: "columns", prop_type: "array", description: "列配置" },
      { prop_name: "data", prop_type: "array", description: "表格数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "editMode", prop_type: "string", description: "编辑模式 (row/cell)" },
      { prop_name: "rowKey", prop_type: "string", description: "行唯一标识字段" },
      { prop_name: "bordered", prop_type: "boolean", description: "显示边框" },
      { prop_name: "striped", prop_type: "boolean", description: "斑马纹" },
      { prop_name: "pagination", prop_type: "boolean", description: "显示分页" },
      { prop_name: "editable", prop_type: "boolean", description: "允许编辑" },
      { prop_name: "deletable", prop_type: "boolean", description: "允许删除" },
    ],
  },
  {
    component_code: "TreeTable",
    component_name: "树形表格 (Tree Table)",
    icon: "TreeIcon",
    description: "支持树形数据展示、展开折叠的表格",
    category: "advanced",
    bindable_props: [
      { prop_name: "columns", prop_type: "array", description: "列配置" },
      { prop_name: "data", prop_type: "array", description: "树形数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "rowKey", prop_type: "string", description: "行唯一标识字段" },
      { prop_name: "childrenKey", prop_type: "string", description: "子节点字段名" },
      { prop_name: "indent", prop_type: "number", description: "缩进宽度" },
      { prop_name: "defaultExpandAll", prop_type: "boolean", description: "默认展开所有" },
      { prop_name: "lazyLoad", prop_type: "boolean", description: "懒加载子节点" },
      { prop_name: "showIcon", prop_type: "boolean", description: "显示图标" },
    ],
  },
  {
    component_code: "VirtualTable",
    component_name: "虚拟滚动表格 (Virtual Table)",
    icon: "SpeedometerIcon",
    description: "支持大数据量虚拟滚动的高性能表格",
    category: "advanced",
    bindable_props: [
      { prop_name: "columns", prop_type: "array", description: "列配置" },
      { prop_name: "data", prop_type: "array", description: "表格数据" },
      { prop_name: "dataSource", prop_type: "string", description: "DataView ID" },
      { prop_name: "rowKey", prop_type: "string", description: "行唯一标识字段" },
      { prop_name: "maxHeight", prop_type: "number", description: "最大高度" },
      { prop_name: "virtualScroll", prop_type: "boolean", description: "启用虚拟滚动" },
      { prop_name: "showExport", prop_type: "boolean", description: "显示导出按钮" },
      { prop_name: "showSummary", prop_type: "boolean", description: "显示汇总行" },
      { prop_name: "summaryColumns", prop_type: "array", description: "汇总列" },
    ],
  },
  // Form Designer Component
  {
    component_code: "FormDesigner",
    component_name: "表单设计器 (Form Designer)",
    icon: "FormIcon",
    description: "可视化表单设计器，支持字段拖拽、验证规则、联动配置",
    category: "advanced",
    bindable_props: [
      { prop_name: "schema", prop_type: "object", description: "表单Schema配置" },
      { prop_name: "layout", prop_type: "string", description: "布局方式 (horizontal/vertical/inline)" },
      { prop_name: "labelWidth", prop_type: "number", description: "标签宽度" },
      { prop_name: "labelPlacement", prop_type: "string", description: "标签位置 (left/top)" },
      { prop_name: "cols", prop_type: "number", description: "栅格列数" },
      { prop_name: "showRequireMark", prop_type: "boolean", description: "显示必填标记" },
      { prop_name: "readonly", prop_type: "boolean", description: "只读模式" },
    ],
  },
];

// Fetch Data
const fetchComponents = async () => {
  try {
    const res = await uiComponentApi.getList({
      is_active: true,
      page_size: 100,
    });
    let apiComponents = [];
    if (res.code === 200) {
      apiComponents = res.data.items || [];
    }
    // Merge API components with System components
    // Avoid duplicates if API returns same code
    const apiCodes = new Set(apiComponents.map((c) => c.component_code));
    const newSystemComps = systemComponents.filter(
      (c) => !apiCodes.has(c.component_code)
    );

    componentList.value = [...newSystemComps, ...apiComponents];
  } catch (error) {
    console.error("Fetch components failed:", error);
    message.warning("加载组件列表失败，仅显示内置组件");
    componentList.value = [...systemComponents];
  }
};

const fetchDataViews = async () => {
  try {
    const res = await dataViewApi.getViews({ is_active: true, page_size: 100 });
    if (res.code === 200) {
      dataViewOptions.value = (res.data.items || []).map((view) => ({
        label: `${view.view_name} (${view.view_code})`,
        value: view.view_code,
        device_type: view.device_type_code,
      }));
    }
  } catch (error) {
    console.error("Fetch data views failed:", error);
  }
};

// Layout Management
const getTotalComponents = () => {
  return layout.rows.reduce((total, row) => {
    return total + row.cols.filter(col => col.component).length;
  }, 0);
};

const addRow = () => {
  layout.rows.push({
    cols: [
      { span: 12, component: null, props: {} },
      { span: 12, component: null, props: {} },
    ],
  });
  pushHistory("添加行");
};

const addColumnToRow = (rowIndex) => {
  const row = layout.rows[rowIndex];
  if (row.cols.length < 4) {
    // 重新分配栅格
    const newSpan = Math.floor(24 / (row.cols.length + 1));
    row.cols.forEach(col => col.span = newSpan);
    row.cols.push({ span: newSpan, component: null, props: {} });
    pushHistory("添加列");
  }
};

const duplicateRow = (rowIndex) => {
  const row = layout.rows[rowIndex];
  const newRow = JSON.parse(JSON.stringify(row));
  layout.rows.splice(rowIndex + 1, 0, newRow);
  pushHistory("复制行");
};

const deleteRow = (index) => {
  layout.rows.splice(index, 1);
  pushHistory("删除行");
  selectedComponent.value = null;
};

const removeComponent = (row, colIndex) => {
  const componentName = row.cols[colIndex].component || "未知组件";
  row.cols[colIndex].component = null;
  row.cols[colIndex].props = {};
  pushHistory(`移除组件: ${componentName}`);
  selectedComponent.value = null;
};

const selectComponent = (col) => {
  selectedComponent.value = col;
  if (!col.props) col.props = {};
};

// 处理组件点击（支持多选）
const handleComponentClick = (event, col, row, rowIndex, colIndex) => {
  if (event.ctrlKey || event.metaKey || event.shiftKey) {
    // 多选模式
    handleSelectionClick(rowIndex, colIndex, col, event);
    // 同时更新单选状态为最后点击的
    selectedComponent.value = col;
  } else {
    // 单选模式 - 清除多选
    clearSelection();
    selectComponent(col);
  }
};

// Drag and Drop
const onDragStart = (event, comp) => {
  event.dataTransfer.effectAllowed = "copy";
  event.dataTransfer.setData("component_code", comp.component_code);
  event.dataTransfer.setData("text/plain", comp.component_code);
  dragInfo.isDragging = true;
  dragInfo.currentCode = comp.component_code;
};

const onDragEnd = () => {
  dragInfo.isDragging = false;
  dragInfo.currentCode = null;
  dragOverCol.value = null;
};

const onDragChangeFromLibrary = (data) => {
  dragInfo.isDragging = data.isDragging;
  dragInfo.currentCode = data.currentCode;
};

const getComponentName = (code) => {
  const comp = componentList.value.find((c) => c.component_code === code);
  return comp ? comp.component_name : code;
};

const getComponentIcon = (code) => {
  const iconMapping = {
    // Basic
    Container: AppsIcon,
    NButton: ButtonIcon,
    NText: TextIcon,
    NDivider: RemoveIcon,
    NImage: ImageIcon,
    NSwitch: ToggleIcon,
    NInput: TextIcon,
    NSelect: ListIcon,
    NDatePicker: CalendarIcon,
    NRate: StarIcon,
    NSlider: OptionsIcon,
    NTag: PrismIcon,
    NBadge: NotificationsIcon,
    NAvatar: PersonIcon,
    NCard: SquareIcon,
    NCollapse: ChevronDownIcon,
    NBreadcrumb: NavigateIcon,
    NEmpty: BanIcon,
    NDropdown: ChevronDownIcon,
    // Chart
    LineChart: ChartIcon,
    BarChart: ChartIcon,
    PieChart: PieChartIcon,
    GaugeChart: SpeedometerIcon,
    ProgressBar: StatsChartIcon,
    NumberFlip: StatsChartIcon,
    // Business
    DataTable: TableIcon,
    Timeline: TimeIcon,
    StatCard: StatsChartIcon,
    ProgressCard: SpeedometerIcon,
    DeviceStatus: HardwareChipIcon,
    AlarmCard: AlertCircleIcon,
    // Advanced
    EditableTable: TableIcon,
    TreeTable: TreeIcon,
    VirtualTable: SpeedometerIcon,
    FormDesigner: ConstructIcon,
  };
  return iconMapping[code] || AppsIcon;
};

const getComponentDef = (code) => {
  return componentList.value.find((c) => c.component_code === code);
};

const onDragOver = (event, col) => {
  event.preventDefault();
  dragOverCol.value = col;
};

const onDragLeave = (event, col) => {
  if (dragOverCol.value === col) {
    dragOverCol.value = null;
  }
};

const onCanvasDragStart = (event, row, col, rowIndex, colIndex) => {
  if (!col.component) {
    event.preventDefault();
    return;
  }
  event.dataTransfer.effectAllowed = "move";
  event.dataTransfer.setData("component_code", col.component);
  event.dataTransfer.setData(
    "source_coords",
    JSON.stringify({ rowIndex, colIndex })
  );
  dragInfo.isDragging = true;
  dragInfo.currentCode = col.component;
};

const onDrop = (event, col) => {
  event.preventDefault();
  dragOverCol.value = null;
  const componentCode = event.dataTransfer.getData("component_code");
  const sourceCoordsStr = event.dataTransfer.getData("source_coords");

  if (sourceCoordsStr) {
    // 移动/交换组件逻辑
    try {
      const sourceCoords = JSON.parse(sourceCoordsStr);
      const sourceRow = layout.rows[sourceCoords.rowIndex];
      const sourceCol = sourceRow.cols[sourceCoords.colIndex];

      // 如果是同一个位置，不做处理
      if (sourceCol === col) return;

      // 暂存目标位置的数据（可能是空，也可能是已有组件）
      const targetComponent = col.component;
      const targetProps = JSON.parse(JSON.stringify(col.props || {}));

      // 将源组件移动到目标位置
      col.component = sourceCol.component;
      col.props = JSON.parse(JSON.stringify(sourceCol.props || {}));

      // 处理源位置：如果目标位置原来有组件，则交换过去；否则清空源位置
      sourceCol.component = targetComponent;
      sourceCol.props = targetProps;

      // 选中移动后的组件
      selectComponent(col);
      
      const actionName = targetComponent 
        ? `交换组件: ${getComponentName(componentCode)} <-> ${getComponentName(targetComponent)}`
        : `移动组件: ${getComponentName(componentCode)}`;
      pushHistory(actionName);
    } catch (e) {
      console.error("Move component failed", e);
    }
  } else if (componentCode) {
    console.log("onDrop received:", componentCode);
    const componentName = getComponentName(componentCode);
    col.component = componentCode;
    col.props = { title: componentName };
    selectComponent(col);
    pushHistory(`添加组件: ${componentName}`);
  }
  
  // 重置拖拽状态
  dragInfo.isDragging = false;
  dragInfo.currentCode = null;
};

const onCanvasDrop = (event) => {
  const componentCode = event.dataTransfer?.getData("component_code");
  if (componentCode) {
    console.log("Canvas drop:", componentCode);
  }
};

// Data Fetching & Saving
const fetchPageConfig = async (code) => {
  const pageCode = code || route.query.code || route.params.pageCode;
  if (!pageCode) {
    return;
  }

  loading.value = true;
  try {
    const res = await getPageConfigByCode(pageCode);
    if (res.code === 200) {
      pageInfo.value = res.data;

      // 加载布局模式
      console.log('加载页面配置:', res.data.page_code, '布局模式:', res.data.layout_mode);
      layoutMode.value = res.data.layout_mode || 'grid';
      console.log('设置 layoutMode:', layoutMode.value);

      // 检查草稿
      const draft = loadDraft();
      if (
        draft &&
        draft.pageCode === pageCode &&
        draft.layout?.rows?.length > 0
      ) {
        draftRecoveryModalRef.value?.open(
          draft,
          (d) => {
            layout.rows = d.layout.rows || [];
            // 恢复自由布局配置
            if (d.freeLayoutState) {
              Object.assign(freeLayoutState, d.freeLayoutState);
            }
            initHistory();
            hasUnsavedChanges.value = true;
            message.success("已恢复草稿");
          },
          () => {
            if (res.data.layout_config && res.data.layout_config.rows) {
              layout.rows = JSON.parse(
                JSON.stringify(res.data.layout_config.rows)
              );
            } else {
              layout.rows = [];
            }
            // 加载自由布局配置
            if (res.data.free_layout_config && Object.keys(res.data.free_layout_config).length > 0) {
              Object.assign(freeLayoutState, res.data.free_layout_config);
            }
            initHistory();
            message.info("已放弃草稿，加载服务器版本");
          }
        );
      } else {
        if (res.data.layout_config && res.data.layout_config.rows) {
          layout.rows = JSON.parse(JSON.stringify(res.data.layout_config.rows));
        } else {
          layout.rows = [];
        }
        // 加载自由布局配置
        if (res.data.free_layout_config && Object.keys(res.data.free_layout_config).length > 0) {
          console.log('加载自由布局配置:', res.data.free_layout_config);
          Object.assign(freeLayoutState, res.data.free_layout_config);
          // 确保 components 数组存在
          if (res.data.free_layout_config.components) {
            freeLayoutState.components = [...res.data.free_layout_config.components];
          }
        }
        initHistory();
      }

      if (!route.query.code) {
        router.replace({ query: { ...route.query, code: pageCode } });
      }
    }
  } catch (error) {
    message.error("加载页面配置失败");
  } finally {
    loading.value = false;
  }
};

const fetchPageList = async () => {
  loadingPages.value = true;
  try {
    const params = {
      page: pagination.page,
      page_size: pagination.pageSize,
    };
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value;
    }
    const res = await getPageConfigList(params);
    if (res.code === 200) {
      // Backend returns data as list directly in res.data, total in res.total
      pageList.value = res.data || [];
      pagination.itemCount = res.total;
    }
  } catch (error) {
    message.error("加载页面列表失败");
  } finally {
    loadingPages.value = false;
  }
};

const openPageSelector = () => {
  searchKeyword.value = "";
  pagination.page = 1;
  pagination.itemCount = 0;
  pageList.value = [];
  showPageSelector.value = true;
  fetchPageList();
};

const handlePageChange = (page) => {
  pagination.page = page;
  fetchPageList();
};

const selectPage = (row) => {
  showPageSelector.value = false;
  // Navigate to design page with code
  router.push(`/app-design/page-design?code=${row.page_code}`);
  // Trigger fetch manually as route change watcher might not trigger immediately or component is same
  fetchPageConfig(row.page_code);
};

const handleCreateSubmit = () => {
  createFormRef.value?.validate(async (errors) => {
    if (!errors) {
      creating.value = true;
      try {
        const payload = {
          ...createForm,
          is_active: true,
          layout_config: { rows: [] },
        };
        const res = await createPageConfig(payload);
        if (res.code === 200) {
          message.success("创建成功");
          showCreateModal.value = false;

          // Select the newly created page
          const newPageCode = createForm.page_code;
          router.replace({ query: { ...route.query, code: newPageCode } });
          fetchPageConfig(newPageCode);

          // Reset form
          createForm.page_code = "";
          createForm.page_name = "";
          createForm.description = "";
        }
      } catch (error) {
        message.error("创建失败");
      } finally {
        creating.value = false;
      }
    }
  });
};

const handleSave = async () => {
  if (!pageInfo.value.id) return;

  saving.value = true;
  try {
    const updateData = {
      layout_mode: layoutMode.value,
      layout_config: { rows: layout.rows },
      free_layout_config: layoutMode.value === 'free' ? {
        components: freeLayoutState.components,
        groups: freeLayoutState.groups,
        canvasSize: freeLayoutState.canvasSize,
        gridSize: freeLayoutState.gridSize,
        showGrid: freeLayoutState.showGrid,
        snapToGrid: freeLayoutState.snapToGrid,
        snapToComponent: freeLayoutState.snapToComponent,
        backgroundColor: freeLayoutState.backgroundColor,
      } : {},
    };
    await updatePageConfig(pageInfo.value.id, updateData);
    message.success("保存成功");
    hasUnsavedChanges.value = false;
  } catch (error) {
    message.error("保存失败");
  } finally {
    saving.value = false;
  }
};

const handlePreview = () => {
  // 传递当前编辑的布局数据，实现实时预览
  pagePreviewModalRef.value?.open(layout);
};

onMounted(() => {
  fetchComponents();
  fetchDataViews();
  fetchPageConfig();

  // 快捷键由 useShortcuts 自动管理

  // 启动自动保存
  startAutoSave();
});

// 清理
onUnmounted(() => {
  // 快捷键由 useShortcuts 自动清理
  stopAutoSave();
});
</script>

<style scoped>
.page-designer {
  /* Prevent full page scroll, handle inner scrolls */
  height: 100vh;
  overflow: hidden;
  --primary-color: #4f46e5;
  --primary-light: #818cf8;
  --primary-bg: rgba(79, 70, 229, 0.05);
  --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
}

/* 全屏模式样式 */
.page-designer.is-fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  height: 100vh;
  width: 100vw;
}

/* 顶部工具栏 - 现代化设计 */
.designer-header {
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 1px 2px rgba(0, 0, 0, 0.02);
}

.designer-header::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(79, 70, 229, 0.1), transparent);
}

/* 工作区背景 - 更精致的网格 */
.designer-workspace {
  background: 
    radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.03) 0%, transparent 50%),
    linear-gradient(90deg, rgba(99, 102, 241, 0.02) 1px, transparent 1px),
    linear-gradient(rgba(99, 102, 241, 0.02) 1px, transparent 1px),
    linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
  background-size: 100% 100%, 24px 24px, 24px 24px, 100% 100%;
}

/* 画布工具栏 */
.canvas-toolbar {
  background: linear-gradient(180deg, rgba(255,255,255,0.98) 0%, rgba(249,250,251,0.98) 100%);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
}

.canvas-scroll-area {
  min-height: calc(100% - 45px);
  padding: 24px;
}

/* 画布容器 - 更精致的卡片效果 */
.canvas-container {
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 16px;
  box-shadow: 
    0 0 0 1px rgba(0, 0, 0, 0.02),
    0 4px 6px -1px rgba(0, 0, 0, 0.05),
    0 10px 15px -3px rgba(0, 0, 0, 0.03);
  transition: box-shadow 0.3s ease;
}

.canvas-container:hover {
  box-shadow: 
    0 0 0 1px rgba(0, 0, 0, 0.02),
    0 10px 15px -3px rgba(0, 0, 0, 0.08),
    0 20px 25px -5px rgba(0, 0, 0, 0.05);
}

.canvas-container.show-grid-lines {
  background: 
    linear-gradient(90deg, rgba(99, 102, 241, 0.03) 1px, transparent 1px),
    #ffffff;
  background-size: calc(100% / 24) 100%, 100% 100%;
}

.grid-overlay {
  opacity: 0.4;
}

/* 行操作按钮 */
.row-actions {
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: var(--shadow-lg);
}

/* 面板样式 */
.designer-panel {
  box-shadow: var(--shadow-xl);
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
}

.designer-panel-header {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
}

/* 面板折叠按钮 */
.panel-edge-toggle {
  position: absolute;
  top: 50%;
  z-index: 30;
  pointer-events: none;
}

.panel-edge-toggle :deep(.n-button) {
  pointer-events: auto;
}

.panel-edge-toggle-left {
  transform: translate(-50%, -50%);
}

.panel-edge-toggle-right {
  transform: translate(50%, -50%);
}

.edge-handle {
  width: 24px;
  height: 48px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: var(--shadow-md);
  color: #6b7280;
  transition: all 0.2s ease;
}

.edge-handle:hover {
  background: linear-gradient(180deg, #ffffff 0%, #f3f4f6 100%);
  color: var(--primary-color);
  box-shadow: var(--shadow-lg);
}

.edge-handle-left {
  border-top-left-radius: 0;
  border-bottom-left-radius: 0;
  border-top-right-radius: 12px;
  border-bottom-right-radius: 12px;
  border-left: none;
}

.edge-handle-right {
  border-top-right-radius: 0;
  border-bottom-right-radius: 0;
  border-top-left-radius: 12px;
  border-bottom-left-radius: 12px;
  border-right: none;
}

/* 组件项样式 */
.component-item {
  border-color: rgba(0, 0, 0, 0.06);
  box-shadow: var(--shadow-sm);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.component-item:hover {
  border-color: rgba(99, 102, 241, 0.3);
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}

/* 拖拽组件样式 */
.draggable-component {
  cursor: grab;
}

.draggable-component:active {
  cursor: grabbing;
}

/* 拖拽时的样式 */
.draggable-component.opacity-50 {
  opacity: 0.5;
}

.draggable-component.scale-105 {
  transform: scale(1.05);
  z-index: 100;
}

/* 组件容器 - 精致的卡片效果 */
.component-wrapper {
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 12px;
  overflow: hidden;
}

.component-wrapper:hover {
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

/* 拖拽状态样式 */
.component-wrapper.drag-over {
  transform: scale(1.01);
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.3), var(--shadow-lg);
}

.component-wrapper.drag-over-empty {
  border-style: dashed;
  border-color: var(--primary-color);
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.03) 0%, rgba(99, 102, 241, 0.08) 100%);
}

/* 拖拽放置指示器动画 */
.drag-over-indicator {
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.8;
    transform: scale(1);
  }
  50% {
    opacity: 1;
    transform: scale(1.02);
  }
}

/* 布局行样式 */
.layout-row {
  border-radius: 12px;
  transition: all 0.2s ease;
}

.layout-row:hover {
  border-color: rgba(99, 102, 241, 0.2);
}

/* CSS for text truncation fix */
.component-item span {
  display: block;
  width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  padding: 0 4px;
}

/* 组件预览卡片 - 现代化设计 */
.component-preview {
  position: relative;
  height: 52px;
  border-radius: 10px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  background: linear-gradient(135deg, #ffffff 0%, #f9fafb 100%);
  overflow: hidden;
  transition: all 0.2s ease;
}

.component-preview::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 50%;
  background: linear-gradient(180deg, rgba(99, 102, 241, 0.04) 0%, transparent 100%);
  pointer-events: none;
}

.component-preview-icon {
  position: absolute;
  top: 6px;
  left: 8px;
  z-index: 2;
}

.preview-generic {
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: 8px;
  height: 10px;
  border-radius: 6px;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.06) 0%, rgba(0, 0, 0, 0.03) 100%);
}

.preview-container {
  position: absolute;
  left: 10px;
  right: 10px;
  top: 10px;
  bottom: 10px;
  border-radius: 8px;
  border: 1px dashed rgba(99, 102, 241, 0.3);
  background: rgba(99, 102, 241, 0.03);
  padding: 8px 8px 6px 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.preview-container-title {
  height: 6px;
  width: 58%;
  border-radius: 4px;
  background: rgba(99, 102, 241, 0.15);
}

.preview-container-body {
  flex: 1;
  display: flex;
  gap: 6px;
  align-items: stretch;
}

.preview-container-block {
  flex: 1;
  border-radius: 6px;
  border: 1px solid rgba(99, 102, 241, 0.12);
  background: rgba(255, 255, 255, 0.8);
}

.preview-button {
  position: absolute;
  left: 10px;
  bottom: 10px;
  width: 60%;
  height: 16px;
  border-radius: 6px;
  background: linear-gradient(135deg, rgba(99, 102, 241, 0.12) 0%, rgba(99, 102, 241, 0.08) 100%);
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.preview-text {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.preview-line {
  height: 6px;
  border-radius: 4px;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.06) 0%, rgba(0, 0, 0, 0.02) 100%);
}

.preview-divider {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 14px;
  height: 1px;
  background: linear-gradient(90deg, rgba(0, 0, 0, 0.08) 0%, transparent 100%);
}

.preview-image {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 8px;
  height: 22px;
  border-radius: 6px;
  background: linear-gradient(135deg, #e5e7eb 0%, #f3f4f6 100%);
  border: 1px solid rgba(0, 0, 0, 0.04);
}

.preview-chart {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 8px;
  height: 22px;
  display: flex;
  align-items: flex-end;
  gap: 4px;
}

.preview-bar {
  width: 10px;
  border-radius: 3px;
  background: linear-gradient(180deg, rgba(99, 102, 241, 0.3) 0%, rgba(99, 102, 241, 0.15) 100%);
}

.preview-image-canvas {
  width: min(340px, 100%);
  height: 160px;
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  overflow: hidden;
  background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
}

.preview-image-canvas-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  font-size: 14px;
}

.preview-chart-canvas {
  width: min(420px, 100%);
  height: 140px;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
}

/* Ensure header buttons don't wrap weirdly */
.n-button-group {
  flex-shrink: 0;
}

/* Canvas styling improvement */
.canvas-container {
  min-height: 800px;
  margin-bottom: 40px;
}

/* Fix tabs content height */
:deep(.n-tabs-pane-wrapper) {
  flex: 1;
  overflow: hidden;
}

/* 空状态美化 */
:deep(.n-empty) {
  padding: 48px 24px;
}

:deep(.n-empty__icon) {
  margin-bottom: 16px;
}

/* 按钮组美化 */
:deep(.n-button-group .n-button) {
  transition: all 0.2s ease;
}

:deep(.n-button-group .n-button:hover) {
  z-index: 1;
}

/* 标签美化 */
:deep(.n-tag) {
  transition: all 0.2s ease;
}

/* 工具提示美化 */
:deep(.n-tooltip) {
  --n-box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

/* 滚动条美化 */
.designer-workspace::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.designer-workspace::-webkit-scrollbar-track {
  background: transparent;
}

.designer-workspace::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}

.designer-workspace::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.15);
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(8px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.canvas-content > * {
  animation: fadeIn 0.3s ease-out;
}

/* 选中状态高亮 */
.component-wrapper.selected {
  box-shadow: 0 0 0 2px var(--primary-color), var(--shadow-lg);
}

/* 缩放控制器美化 */
.zoom-control {
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(249, 250, 251, 0.95) 100%);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-radius: 10px;
  padding: 6px 12px;
  border: 1px solid rgba(0, 0, 0, 0.06);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.zoom-control:hover {
  border-color: rgba(99, 102, 241, 0.2);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

/* 空状态图标动画 */
.empty-state-icon {
  position: relative;
  width: 100px;
  height: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto;
}

.empty-icon-bg {
  position: relative;
  z-index: 2;
  width: 80px;
  height: 80px;
  border-radius: 24px;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
}

.empty-icon-inner {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f5f7ff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.empty-icon-ring {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 100px;
  height: 100px;
  border: 2px solid rgba(99, 102, 241, 0.1);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  animation: ringPulse 3s ease-out infinite;
}

.empty-icon-ring.delay-1 {
  animation-delay: 1.5s;
}

@keyframes ringPulse {
  0% {
    width: 80px;
    height: 80px;
    opacity: 0.6;
  }
  100% {
    width: 140px;
    height: 140px;
    opacity: 0;
  }
}

/* 快捷键提示样式 */
.kbd {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  background: linear-gradient(180deg, #ffffff 0%, #f3f4f6 100%);
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 4px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05), inset 0 -1px 0 rgba(0, 0, 0, 0.05);
}

.empty-tips {
  padding: 12px 20px;
  background: rgba(249, 250, 251, 0.8);
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.04);
}

/* 布局模式切换按钮 */
.layout-mode-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  color: #6b7280;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.15s ease;
}

.layout-mode-btn:hover {
  color: #4f46e5;
  background: rgba(79, 70, 229, 0.08);
}

.layout-mode-btn.active {
  color: #ffffff;
  background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
  box-shadow: 0 2px 4px rgba(79, 70, 229, 0.3);
}

/* 画布工具按钮 */
.canvas-tool-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  color: #6b7280;
  background: rgba(249, 250, 251, 0.8);
  border: 1px solid rgba(0, 0, 0, 0.04);
  cursor: pointer;
  transition: all 0.15s ease;
}

.canvas-tool-btn:hover {
  color: #4f46e5;
  background: rgba(79, 70, 229, 0.08);
  border-color: rgba(79, 70, 229, 0.2);
}

.canvas-tool-btn.active {
  color: #4f46e5;
  background: rgba(79, 70, 229, 0.1);
  border-color: rgba(79, 70, 229, 0.3);
}
</style>
