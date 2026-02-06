<template>
  <aside
    class="property-panel z-10 flex flex-col flex-shrink-0 bg-white transition-all"
    :class="showPanel ? 'border-l shadow-xl' : 'border-l-0'"
    :style="{
      width: showPanel ? `${panelWidth}px` : '0px',
      minWidth: showPanel ? `${panelWidth}px` : '0px',
      overflow: 'hidden',
    }"
  >
    <!-- 面板头部 -->
    <div class="panel-header flex items-center justify-between px-3 py-2.5 border-b bg-gradient-to-r from-white to-gray-50/50">
      <div class="flex items-center gap-2">
        <div class="flex items-center justify-center w-7 h-7 rounded-lg bg-gradient-to-br from-violet-500 to-purple-600 shadow-sm">
          <n-icon size="14" color="#fff"><SettingsIcon /></n-icon>
        </div>
        <span class="text-sm font-semibold text-gray-700">属性配置</span>
      </div>
    </div>

    <!-- 搜索框 -->
    <div v-if="selectedComponent?.component" class="px-3 py-2 border-b bg-gray-50/30">
      <n-input
        v-model:value="searchQuery"
        placeholder="搜索属性..."
        size="small"
        clearable
        @clear="searchQuery = ''"
      >
        <template #prefix>
          <n-icon size="14" class="text-gray-400"><SearchIcon /></n-icon>
        </template>
      </n-input>
      <div v-if="searchQuery && searchResultCount > 0" class="text-[10px] text-gray-400 mt-1">
        找到 {{ searchResultCount }} 个匹配项
      </div>
      <div v-else-if="searchQuery && searchResultCount === 0" class="text-[10px] text-orange-500 mt-1">
        未找到匹配的属性
      </div>
    </div>

    <!-- Tab 导航 -->
    <div class="flex border-b bg-gray-50/50">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="flex-1 flex items-center justify-center gap-1.5 px-3 py-2.5 text-xs font-medium transition-all relative"
        :class="[
          activeTab === tab.key 
            ? 'text-blue-600 bg-white' 
            : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100/50',
          getTabMatchCount(tab.key) > 0 && searchQuery ? 'ring-1 ring-blue-200' : ''
        ]"
        @click="activeTab = tab.key"
      >
        <n-icon size="14"><component :is="tab.icon" /></n-icon>
        {{ tab.label }}
        <span v-if="getTabMatchCount(tab.key) > 0 && searchQuery" class="ml-1 px-1 py-0.5 text-[9px] bg-blue-100 text-blue-600 rounded">
          {{ getTabMatchCount(tab.key) }}
        </span>
        <div
          v-if="activeTab === tab.key"
          class="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-500 rounded-full"
        ></div>
      </button>
    </div>

    <!-- 内容区域 -->
    <div class="flex-1 overflow-y-auto custom-scrollbar">
      <!-- 未选中组件时的空状态 -->
      <template v-if="!selectedComponent || !selectedComponent.component">
        <div class="h-full flex flex-col items-center justify-center p-6 text-center">
          <div class="w-16 h-16 rounded-2xl bg-gray-100 flex items-center justify-center mb-4">
            <n-icon size="32" class="text-gray-300"><CursorIcon /></n-icon>
          </div>
          <div class="text-sm font-medium text-gray-500 mb-1">未选中组件</div>
          <div class="text-xs text-gray-400">点击画布中的组件进行配置</div>
        </div>
      </template>

      <!-- 属性配置 Tab -->
      <template v-else-if="activeTab === 'props'">
        <div class="p-3 space-y-4">
          <!-- 组件信息卡片 -->
          <div class="component-info-card rounded-xl border border-gray-100 bg-gradient-to-br from-gray-50 to-white p-3">
            <div class="flex items-start gap-3">
              <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center shadow-sm flex-shrink-0">
                <n-icon size="20" color="#fff">
                  <component :is="getComponentIcon(selectedComponent.component)" />
                </n-icon>
              </div>
              <div class="flex-1 min-w-0">
                <div class="text-sm font-semibold text-gray-800 truncate">
                  {{ getComponentName(selectedComponent.component) }}
                </div>
                <div class="text-[10px] text-gray-400 font-mono mt-0.5">
                  {{ selectedComponent.component }}
                </div>
              </div>
              <n-tooltip trigger="hover">
                <template #trigger>
                  <n-button quaternary circle size="tiny">
                    <n-icon size="14"><InfoIcon /></n-icon>
                  </n-button>
                </template>
                <div class="text-xs">
                  <div>位置: 第 {{ getRowIndex() + 1 }} 行</div>
                  <div>宽度: {{ selectedComponent.span }}/24 栅格</div>
                </div>
              </n-tooltip>
            </div>
          </div>

          <!-- 基础设置 -->
          <div v-if="sectionHasMatch('props', '基础设置')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('props-basic')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('props-basic') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-blue-500"></div>
              <span class="text-xs font-semibold text-gray-600">基础设置</span>
            </div>
            
            <div v-show="!isSectionCollapsed('props-basic')" class="space-y-3">
              <div v-if="matchesSearch('title', '组件标题')" class="config-item">
                <div class="flex items-center justify-between mb-1.5">
                  <label class="config-label mb-0" v-html="highlightMatch('组件标题')"></label>
                  <n-tooltip trigger="hover">
                    <template #trigger>
                      <n-button
                        quaternary
                        circle
                        size="tiny"
                        :type="hasBinding('title') ? 'primary' : 'default'"
                        @click="openExpressionEditor('title')"
                      >
                        <n-icon size="12"><BindingIcon /></n-icon>
                      </n-button>
                    </template>
                    {{ hasBinding('title') ? '编辑数据绑定' : '添加数据绑定' }}
                  </n-tooltip>
                </div>
                <div v-if="hasBinding('title')" class="binding-indicator mb-1.5">
                  <n-tag size="tiny" type="info" :bordered="false" closable @close="clearBinding('title')">
                    <template #icon><n-icon size="10"><BindingIcon /></n-icon></template>
                    {{ selectedComponent.props.title }}
                  </n-tag>
                </div>
                <n-input
                  v-else
                  v-model:value="selectedComponent.props.title"
                  placeholder="显示在组件头部"
                  size="small"
                />
              </div>

              <!-- 栅格布局模式下的宽度配置 -->
              <div v-if="layoutMode === 'grid' && matchesSearch('span', '栅格宽度')" class="config-item">
                <label class="config-label" v-html="highlightMatch('栅格宽度')"></label>
                <div class="flex items-center gap-2">
                  <n-slider
                    v-model:value="selectedComponent.span"
                    :min="1"
                    :max="24"
                    :step="1"
                    class="flex-1"
                  />
                  <n-input-number
                    v-model:value="selectedComponent.span"
                    :min="1"
                    :max="24"
                    size="tiny"
                    class="w-16"
                  />
                </div>
                <div class="text-[10px] text-gray-400 mt-1">
                  占据 {{ Math.round((selectedComponent.span / 24) * 100) }}% 宽度
                </div>
              </div>

              <!-- 自由布局模式下的位置/尺寸配置 -->
              <template v-if="layoutMode === 'free'">
                <div v-if="matchesSearch('position', '位置')" class="config-item">
                  <label class="config-label" v-html="highlightMatch('位置')"></label>
                  <div class="grid grid-cols-2 gap-2">
                    <div>
                      <label class="text-[10px] text-gray-400 mb-1 block">X</label>
                      <n-input-number
                        v-model:value="selectedComponent.position.x"
                        :min="0"
                        size="small"
                        class="w-full"
                      >
                        <template #suffix>px</template>
                      </n-input-number>
                    </div>
                    <div>
                      <label class="text-[10px] text-gray-400 mb-1 block">Y</label>
                      <n-input-number
                        v-model:value="selectedComponent.position.y"
                        :min="0"
                        size="small"
                        class="w-full"
                      >
                        <template #suffix>px</template>
                      </n-input-number>
                    </div>
                  </div>
                </div>

                <div v-if="matchesSearch('size', '尺寸')" class="config-item">
                  <label class="config-label" v-html="highlightMatch('尺寸')"></label>
                  <div class="grid grid-cols-2 gap-2">
                    <div>
                      <label class="text-[10px] text-gray-400 mb-1 block">宽度</label>
                      <n-input-number
                        v-model:value="selectedComponent.size.width"
                        :min="50"
                        size="small"
                        class="w-full"
                      >
                        <template #suffix>px</template>
                      </n-input-number>
                    </div>
                    <div>
                      <label class="text-[10px] text-gray-400 mb-1 block">高度</label>
                      <n-input-number
                        v-model:value="selectedComponent.size.height"
                        :min="30"
                        size="small"
                        class="w-full"
                      >
                        <template #suffix>px</template>
                      </n-input-number>
                    </div>
                  </div>
                </div>

                <div v-if="matchesSearch('zIndex', '层级')" class="config-item">
                  <label class="config-label" v-html="highlightMatch('层级')"></label>
                  <n-input-number
                    v-model:value="selectedComponent.zIndex"
                    :min="1"
                    :max="999"
                    size="small"
                    class="w-full"
                  />
                  <div class="text-[10px] text-gray-400 mt-1">
                    数值越大，组件越靠前显示
                  </div>
                </div>

                <div v-if="matchesSearch('locked', '锁定')" class="config-item flex items-center justify-between">
                  <label class="config-label mb-0" v-html="highlightMatch('锁定组件')"></label>
                  <n-switch v-model:value="selectedComponent.locked" size="small" />
                </div>
              </template>
            </div>
          </div>

          <!-- 组件参数 -->
          <div v-if="componentDef?.bindable_props?.length && sectionHasMatch('props', '组件参数')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('props-params')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('props-params') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-indigo-500"></div>
              <span class="text-xs font-semibold text-gray-600">组件参数</span>
            </div>
            
            <div v-show="!isSectionCollapsed('props-params')">
              <!-- FilterForm 字段配置编辑器 -->
              <div v-if="isFilterForm" class="space-y-3">
                <div class="config-item">
                  <label class="config-label">筛选字段配置</label>
                  <FieldConfigEditor
                    v-model="selectedComponent.props.fields"
                  />
                </div>
                
                <!-- FilterForm 其他参数 -->
                <template
                  v-for="prop in componentDef.bindable_props.filter(p => p.prop_name !== 'title' && p.prop_name !== 'fields' && p.prop_name !== 'modelValue')"
                  :key="prop.prop_name"
                >
                  <div v-if="matchesSearch(prop.prop_name, prop.description)" class="config-item">
                    <label class="config-label" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                    
                    <!-- Select Input -->
                    <n-select
                      v-if="prop.prop_type === 'select'"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      :options="(prop.options || []).map(o => ({ label: o, value: o }))"
                      size="small"
                    />
                    
                    <!-- String Input -->
                    <n-input
                      v-else-if="prop.prop_type === 'string' && !prop.prop_name.includes('Color')"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      :placeholder="prop.description"
                      size="small"
                    />
                    
                    <!-- Number Input -->
                    <n-input-number
                      v-else-if="prop.prop_type === 'number'"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      size="small"
                      class="w-full"
                    />
                    
                    <!-- Boolean Switch -->
                    <div v-else-if="prop.prop_type === 'boolean'" class="flex items-center justify-between">
                      <span class="text-xs text-gray-500">{{ prop.description }}</span>
                      <n-switch v-model:value="selectedComponent.props[prop.prop_name]" size="small" />
                    </div>
                    
                    <!-- Fallback -->
                    <n-input
                      v-else
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      size="small"
                    />
                  </div>
                </template>
              </div>
              
              <!-- 其他组件参数 -->
              <div v-else class="space-y-3">
                <template
                  v-for="prop in componentDef.bindable_props.filter(p => p.prop_name !== 'title')"
                  :key="prop.prop_name"
                >
                  <div v-if="matchesSearch(prop.prop_name, prop.description)" class="config-item">
                    <!-- String Input with binding support -->
                    <template v-if="prop.prop_type === 'string' && !prop.prop_name.includes('Color')">
                      <div class="flex items-center justify-between mb-1.5">
                        <label class="config-label mb-0" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                        <n-tooltip trigger="hover">
                          <template #trigger>
                            <n-button
                              quaternary
                              circle
                              size="tiny"
                              :type="hasBinding(prop.prop_name) ? 'primary' : 'default'"
                              @click="openExpressionEditor(prop.prop_name)"
                            >
                              <n-icon size="12"><BindingIcon /></n-icon>
                            </n-button>
                          </template>
                          {{ hasBinding(prop.prop_name) ? '编辑数据绑定' : '添加数据绑定' }}
                        </n-tooltip>
                      </div>
                      <div v-if="hasBinding(prop.prop_name)" class="binding-indicator">
                        <n-tag size="tiny" type="info" :bordered="false" closable @close="clearBinding(prop.prop_name)">
                          <template #icon><n-icon size="10"><BindingIcon /></n-icon></template>
                          {{ selectedComponent.props[prop.prop_name] }}
                        </n-tag>
                      </div>
                      <n-input
                        v-else
                        v-model:value="selectedComponent.props[prop.prop_name]"
                        :placeholder="prop.description"
                        size="small"
                      />
                    </template>
                    
                    <!-- Number Input with binding support -->
                    <template v-else-if="prop.prop_type === 'number'">
                      <div class="flex items-center justify-between mb-1.5">
                        <label class="config-label mb-0" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                        <n-tooltip trigger="hover">
                          <template #trigger>
                            <n-button
                              quaternary
                              circle
                              size="tiny"
                              :type="hasBinding(prop.prop_name) ? 'primary' : 'default'"
                              @click="openExpressionEditor(prop.prop_name)"
                            >
                              <n-icon size="12"><BindingIcon /></n-icon>
                            </n-button>
                          </template>
                          {{ hasBinding(prop.prop_name) ? '编辑数据绑定' : '添加数据绑定' }}
                        </n-tooltip>
                      </div>
                      <div v-if="hasBinding(prop.prop_name)" class="binding-indicator">
                        <n-tag size="tiny" type="info" :bordered="false" closable @close="clearBinding(prop.prop_name)">
                          <template #icon><n-icon size="10"><BindingIcon /></n-icon></template>
                          {{ selectedComponent.props[prop.prop_name] }}
                        </n-tag>
                      </div>
                      <n-input-number
                        v-else
                        v-model:value="selectedComponent.props[prop.prop_name]"
                        size="small"
                        class="w-full"
                      />
                    </template>
                    
                    <!-- Boolean Switch (no binding) -->
                    <template v-else-if="prop.prop_type === 'boolean'">
                      <div class="flex items-center justify-between">
                        <label class="config-label mb-0" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                        <n-switch v-model:value="selectedComponent.props[prop.prop_name]" size="small" />
                      </div>
                    </template>
                    
                    <!-- Color Picker (no binding) -->
                    <template v-else-if="prop.prop_name.includes('Color')">
                      <label class="config-label" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                      <n-color-picker
                        v-model:value="selectedComponent.props[prop.prop_name]"
                        size="small"
                        show-alpha
                      />
                    </template>
                    
                    <!-- Fallback with binding support -->
                    <template v-else>
                      <div class="flex items-center justify-between mb-1.5">
                        <label class="config-label mb-0" v-html="highlightMatch(prop.description || prop.prop_name)"></label>
                        <n-tooltip trigger="hover">
                          <template #trigger>
                            <n-button
                              quaternary
                              circle
                              size="tiny"
                              :type="hasBinding(prop.prop_name) ? 'primary' : 'default'"
                              @click="openExpressionEditor(prop.prop_name)"
                            >
                              <n-icon size="12"><BindingIcon /></n-icon>
                            </n-button>
                          </template>
                          {{ hasBinding(prop.prop_name) ? '编辑数据绑定' : '添加数据绑定' }}
                        </n-tooltip>
                      </div>
                      <div v-if="hasBinding(prop.prop_name)" class="binding-indicator">
                        <n-tag size="tiny" type="info" :bordered="false" closable @close="clearBinding(prop.prop_name)">
                          <template #icon><n-icon size="10"><BindingIcon /></n-icon></template>
                          {{ selectedComponent.props[prop.prop_name] }}
                        </n-tag>
                      </div>
                      <n-input
                        v-else
                        v-model:value="selectedComponent.props[prop.prop_name]"
                        size="small"
                      />
                    </template>
                  </div>
                </template>
              </div>
            </div>
          </div>

          <div v-else class="text-center py-4">
            <div class="text-xs text-gray-400">该组件无额外参数</div>
          </div>
        </div>
      </template>

      <!-- 样式配置 Tab -->
      <template v-else-if="activeTab === 'style'">
        <div class="p-3 space-y-4">
          <!-- 尺寸设置 -->
          <div v-if="sectionHasMatch('style', '尺寸')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('style-size')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('style-size') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-emerald-500"></div>
              <span class="text-xs font-semibold text-gray-600">尺寸</span>
            </div>
            
            <div v-show="!isSectionCollapsed('style-size')" class="grid grid-cols-2 gap-2">
              <div v-if="matchesSearch('minHeight', '最小高度')" class="config-item">
                <label class="config-label" v-html="highlightMatch('最小高度')"></label>
                <n-input-number
                  v-model:value="selectedComponent.style.minHeight"
                  size="small"
                  :min="0"
                  placeholder="auto"
                >
                  <template #suffix>px</template>
                </n-input-number>
              </div>
              <div v-if="matchesSearch('maxHeight', '最大高度')" class="config-item">
                <label class="config-label" v-html="highlightMatch('最大高度')"></label>
                <n-input-number
                  v-model:value="selectedComponent.style.maxHeight"
                  size="small"
                  :min="0"
                  placeholder="auto"
                >
                  <template #suffix>px</template>
                </n-input-number>
              </div>
            </div>
          </div>

          <!-- 间距设置 -->
          <div v-if="sectionHasMatch('style', '间距')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('style-spacing')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('style-spacing') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-amber-500"></div>
              <span class="text-xs font-semibold text-gray-600">间距</span>
            </div>
            
            <div v-show="!isSectionCollapsed('style-spacing')" class="spacing-editor">
              <div class="spacing-box">
                <div class="spacing-label">外边距</div>
                <div class="spacing-inputs">
                  <input v-model.number="selectedComponent.style.marginTop" placeholder="0" class="spacing-input top" />
                  <input v-model.number="selectedComponent.style.marginRight" placeholder="0" class="spacing-input right" />
                  <input v-model.number="selectedComponent.style.marginBottom" placeholder="0" class="spacing-input bottom" />
                  <input v-model.number="selectedComponent.style.marginLeft" placeholder="0" class="spacing-input left" />
                  <div class="spacing-inner">
                    <div class="spacing-label">内边距</div>
                    <div class="spacing-inputs-inner">
                      <input v-model.number="selectedComponent.style.paddingTop" placeholder="0" class="spacing-input-inner top" />
                      <input v-model.number="selectedComponent.style.paddingRight" placeholder="0" class="spacing-input-inner right" />
                      <input v-model.number="selectedComponent.style.paddingBottom" placeholder="0" class="spacing-input-inner bottom" />
                      <input v-model.number="selectedComponent.style.paddingLeft" placeholder="0" class="spacing-input-inner left" />
                      <div class="spacing-content"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 背景设置 -->
          <div v-if="sectionHasMatch('style', '背景')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('style-bg')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('style-bg') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-pink-500"></div>
              <span class="text-xs font-semibold text-gray-600">背景</span>
            </div>
            
            <div v-show="!isSectionCollapsed('style-bg')" class="space-y-3">
              <div v-if="matchesSearch('backgroundColor', '背景颜色')" class="config-item">
                <label class="config-label" v-html="highlightMatch('背景颜色')"></label>
                <n-color-picker
                  v-model:value="selectedComponent.style.backgroundColor"
                  size="small"
                  show-alpha
                />
              </div>
              <div v-if="matchesSearch('borderRadius', '圆角')" class="config-item">
                <label class="config-label" v-html="highlightMatch('圆角')"></label>
                <n-slider
                  v-model:value="selectedComponent.style.borderRadius"
                  :min="0"
                  :max="24"
                  :step="1"
                />
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- 数据绑定 Tab -->
      <template v-else-if="activeTab === 'data'">
        <div class="p-3 space-y-4">
          <n-alert v-if="!searchQuery" type="info" :show-icon="false" class="!text-xs">
            配置组件的数据来源，实现动态数据展示
          </n-alert>

          <div v-if="sectionHasMatch('data', '数据源')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('data-source')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('data-source') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-cyan-500"></div>
              <span class="text-xs font-semibold text-gray-600">数据源</span>
            </div>
            
            <div v-show="!isSectionCollapsed('data-source')" class="space-y-3">
              <div v-if="matchesSearch('deviceCode', '设备编码')" class="config-item">
                <label class="config-label" v-html="highlightMatch('设备编码')"></label>
                <n-input
                  v-model:value="selectedComponent.props.deviceCode"
                  placeholder="输入设备唯一编码"
                  size="small"
                />
              </div>

              <div v-if="matchesSearch('viewCode', '数据视图')" class="config-item">
                <label class="config-label" v-html="highlightMatch('数据视图')"></label>
                <n-select
                  v-model:value="selectedComponent.props.viewCode"
                  placeholder="选择数据视图"
                  :options="dataViewOptions"
                  clearable
                  filterable
                  size="small"
                />
                <div class="text-[10px] text-gray-400 mt-1">
                  定义数据的展示字段和格式
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>

      <!-- 交互配置 Tab -->
      <template v-else-if="activeTab === 'action'">
        <div class="p-3 space-y-4">
          <!-- 事件绑定面板 -->
          <EventBindingPanel
            :component-id="selectedComponent?.id"
            :component-type="getComponentEventType(selectedComponent?.component)"
            :bindings="eventBindings"
            @update:bindings="handleEventBindingsUpdate"
            @openLogicEditor="handleOpenLogicEditor"
          />

          <!-- 可见性配置 -->
          <div v-if="sectionHasMatch('action', '可见性')" class="config-section">
            <div 
              class="section-header flex items-center gap-2 mb-3 cursor-pointer hover:bg-gray-50 -mx-1 px-1 py-1 rounded"
              @click="toggleSection('action-visible')"
            >
              <n-icon size="12" class="text-gray-400 transition-transform" :class="{ 'rotate-90': !isSectionCollapsed('action-visible') }">
                <ExpandIcon />
              </n-icon>
              <div class="w-1 h-4 rounded-full bg-rose-500"></div>
              <span class="text-xs font-semibold text-gray-600">可见性</span>
            </div>
            
            <div v-show="!isSectionCollapsed('action-visible')" class="space-y-3">
              <div v-if="matchesSearch('visible', '默认显示')" class="config-item flex items-center justify-between">
                <label class="config-label mb-0" v-html="highlightMatch('默认显示')"></label>
                <n-switch v-model:value="selectedComponent.visible" size="small" />
              </div>
              <div v-if="matchesSearch('visibleCondition', '条件表达式')" class="config-item">
                <label class="config-label" v-html="highlightMatch('条件表达式')"></label>
                <n-input
                  v-model:value="selectedComponent.visibleCondition"
                  placeholder="如: {{data.status}} === 'active'"
                  size="small"
                  type="textarea"
                  :rows="2"
                />
              </div>
            </div>
          </div>
        </div>
      </template>
    </div>

    <!-- Expression Editor Modal -->
    <ExpressionEditor
      ref="expressionEditorRef"
      :property-name="currentBindingProp"
      :sample-data="{ page: { title: '示例页面' }, user: { name: '张三' }, data: { value: 100 } }"
      @confirm="handleExpressionConfirm"
      @cancel="handleExpressionCancel"
    />
  </aside>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import {
  NIcon, NInput, NInputNumber, NSelect, NSwitch, NSlider,
  NColorPicker, NButton, NTooltip, NAlert, NTag,
} from "naive-ui";
import {
  Settings as SettingsIcon,
  Brush as StyleIcon,
  Link as DataIcon,
  Flash as ActionIcon,
  InformationCircle as InfoIcon,
  Scan as CursorIcon,
  Apps as AppsIcon,
  Image as ImageIcon,
  BarChart as ChartIcon,
  CodeWorking as ButtonIcon,
  Reader as TextIcon,
  Remove as DividerIcon,
  PieChart as PieChartIcon,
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
  TimeOutline as TimeIcon,
  StatsChartOutline as StatsChartIcon,
  SpeedometerOutline as SpeedometerIcon,
  HardwareChipOutline as HardwareChipIcon,
  AlertCircleOutline as AlertCircleIcon,
  FilterOutline as FilterIcon,
  CodeSlash as BindingIcon,
  Search as SearchIcon,
  ChevronDown as CollapseIcon,
  ChevronForward as ExpandIcon,
} from "@vicons/ionicons5";
import FieldConfigEditor from "./FieldConfigEditor.vue";
import ExpressionEditor from "./ExpressionEditor.vue";
import EventBindingPanel from "./logic/EventBindingPanel.vue";

const props = defineProps({
  showPanel: { type: Boolean, default: true },
  panelWidth: { type: Number, default: 320 },
  selectedComponent: { type: Object, default: null },
  componentList: { type: Array, default: () => [] },
  dataViewOptions: { type: Array, default: () => [] },
  layout: { type: Object, default: () => ({ rows: [] }) },
  layoutMode: { type: String, default: 'grid' }, // 'grid' | 'free'
  eventBindings: { type: Array, default: () => [] }, // 事件绑定列表
});

const emit = defineEmits(["update:selectedComponent", "update:eventBindings", "openLogicEditor"]);

const activeTab = ref("props");

// Search state
const searchQuery = ref("");
const collapsedSections = ref(new Set());

// Expression editor state
const expressionEditorRef = ref(null);
const currentBindingProp = ref(null);

const tabs = [
  { key: "props", label: "属性", icon: SettingsIcon },
  { key: "style", label: "样式", icon: StyleIcon },
  { key: "data", label: "数据", icon: DataIcon },
  { key: "action", label: "交互", icon: ActionIcon },
];

const eventTypeOptions = [
  { label: "无", value: null },
  { label: "页面跳转", value: "navigate" },
  { label: "调用 API", value: "api" },
  { label: "显示弹窗", value: "modal" },
  { label: "刷新数据", value: "refresh" },
];

const iconMap = {
  AppsIcon, ImageIcon, ChartIcon, ButtonIcon, TextIcon, DividerIcon,
  PieChartIcon, ToggleIcon, CalendarIcon, StarIcon, OptionsIcon, PrismIcon,
  NotificationsIcon, PersonIcon, SquareIcon, ChevronDownIcon, NavigateIcon,
  BanIcon, TableIcon, TimeIcon, StatsChartIcon, SpeedometerIcon,
  HardwareChipIcon, AlertCircleIcon, FilterIcon,
};

// Check if selected component is a FilterForm
const isFilterForm = computed(() => {
  const code = props.selectedComponent?.component;
  return code === 'filter-form' || code === 'FilterForm';
});

const getComponentIcon = (code) => {
  const comp = props.componentList.find(c => c.component_code === code);
  if (comp?.icon && iconMap[comp.icon]) return iconMap[comp.icon];
  return AppsIcon;
};

const getComponentName = (code) => {
  const comp = props.componentList.find(c => c.component_code === code);
  return comp ? comp.component_name : code;
};

const componentDef = computed(() => {
  if (!props.selectedComponent?.component) return null;
  return props.componentList.find(c => c.component_code === props.selectedComponent.component);
});

const getRowIndex = () => {
  if (!props.selectedComponent || !props.layout?.rows) return -1;
  return props.layout.rows.findIndex(r => r.cols.includes(props.selectedComponent));
};

// Check if a property has expression binding
const hasBinding = (propName) => {
  const value = props.selectedComponent?.props?.[propName];
  return typeof value === 'string' && value.includes('{{') && value.includes('}}');
};

// Open expression editor for a property
const openExpressionEditor = (propName) => {
  currentBindingProp.value = propName;
  const currentValue = props.selectedComponent?.props?.[propName] || '';
  expressionEditorRef.value?.open(currentValue);
};

// Handle expression confirm
const handleExpressionConfirm = (expression) => {
  if (currentBindingProp.value && props.selectedComponent) {
    props.selectedComponent.props[currentBindingProp.value] = expression;
  }
  currentBindingProp.value = null;
};

// Handle expression cancel
const handleExpressionCancel = () => {
  currentBindingProp.value = null;
};

// Clear binding for a property
const clearBinding = (propName) => {
  if (props.selectedComponent?.props) {
    props.selectedComponent.props[propName] = '';
  }
};

// 获取组件的事件类型（用于事件绑定面板）
const getComponentEventType = (componentCode) => {
  if (!componentCode) return 'common';
  
  // 根据组件类型返回对应的事件类型
  const typeMap = {
    'button': 'button',
    'n-button': 'button',
    'input': 'input',
    'n-input': 'input',
    'select': 'select',
    'n-select': 'select',
    'table': 'table',
    'n-data-table': 'table',
    'line-chart': 'chart',
    'bar-chart': 'chart',
    'pie-chart': 'chart',
    'gauge-chart': 'chart',
    'form': 'form',
    'filter-form': 'form',
  };
  
  return typeMap[componentCode] || 'common';
};

// 处理事件绑定更新
const handleEventBindingsUpdate = (bindings) => {
  emit('update:eventBindings', bindings);
};

// 打开逻辑编排器
const handleOpenLogicEditor = () => {
  emit('openLogicEditor');
};

// Search and filter logic
const searchableProps = computed(() => {
  // Define all searchable properties with their tab and section
  const allProps = [
    // Props tab - 基础设置
    { tab: 'props', section: '基础设置', name: 'title', label: '组件标题' },
    { tab: 'props', section: '基础设置', name: 'span', label: '栅格宽度' },
    // Props tab - 组件参数 (dynamic from componentDef)
    ...(componentDef.value?.bindable_props || [])
      .filter(p => p.prop_name !== 'title')
      .map(p => ({
        tab: 'props',
        section: '组件参数',
        name: p.prop_name,
        label: p.description || p.prop_name
      })),
    // Style tab
    { tab: 'style', section: '尺寸', name: 'minHeight', label: '最小高度' },
    { tab: 'style', section: '尺寸', name: 'maxHeight', label: '最大高度' },
    { tab: 'style', section: '间距', name: 'margin', label: '外边距' },
    { tab: 'style', section: '间距', name: 'padding', label: '内边距' },
    { tab: 'style', section: '背景', name: 'backgroundColor', label: '背景颜色' },
    { tab: 'style', section: '背景', name: 'borderRadius', label: '圆角' },
    // Data tab
    { tab: 'data', section: '数据源', name: 'deviceCode', label: '设备编码' },
    { tab: 'data', section: '数据源', name: 'viewCode', label: '数据视图' },
    // Action tab
    { tab: 'action', section: '点击事件', name: 'onClick', label: '事件类型' },
    { tab: 'action', section: '点击事件', name: 'url', label: '跳转页面' },
    { tab: 'action', section: '点击事件', name: 'api', label: 'API 地址' },
    { tab: 'action', section: '可见性', name: 'visible', label: '默认显示' },
    { tab: 'action', section: '可见性', name: 'visibleCondition', label: '条件表达式' },
  ];
  return allProps;
});

// Check if a property matches the search query
const matchesSearch = (propName, label) => {
  if (!searchQuery.value.trim()) return true;
  const query = searchQuery.value.toLowerCase();
  return propName.toLowerCase().includes(query) || 
         (label && label.toLowerCase().includes(query));
};

// Check if a section has any matching properties
const sectionHasMatch = (tab, section) => {
  if (!searchQuery.value.trim()) return true;
  return searchableProps.value.some(p => 
    p.tab === tab && 
    p.section === section && 
    matchesSearch(p.name, p.label)
  );
};

// Get match count for a tab
const getTabMatchCount = (tab) => {
  if (!searchQuery.value.trim()) return 0;
  return searchableProps.value.filter(p => 
    p.tab === tab && matchesSearch(p.name, p.label)
  ).length;
};

// Total search result count
const searchResultCount = computed(() => {
  if (!searchQuery.value.trim()) return 0;
  return searchableProps.value.filter(p => matchesSearch(p.name, p.label)).length;
});

// Toggle section collapse
const toggleSection = (sectionKey) => {
  if (collapsedSections.value.has(sectionKey)) {
    collapsedSections.value.delete(sectionKey);
  } else {
    collapsedSections.value.add(sectionKey);
  }
};

// Check if section is collapsed
const isSectionCollapsed = (sectionKey) => {
  return collapsedSections.value.has(sectionKey);
};

// Highlight matching text
const highlightMatch = (text) => {
  if (!searchQuery.value.trim() || !text) return text;
  const query = searchQuery.value.toLowerCase();
  const index = text.toLowerCase().indexOf(query);
  if (index === -1) return text;
  return text.substring(0, index) + 
         '<mark class="bg-yellow-200 rounded px-0.5">' + 
         text.substring(index, index + query.length) + 
         '</mark>' + 
         text.substring(index + query.length);
};

// 确保 selectedComponent 有必要的属性
watch(() => props.selectedComponent, (comp) => {
  if (comp) {
    if (!comp.style) comp.style = {};
    if (!comp.events) comp.events = { onClick: null, onClickParams: {} };
    if (comp.visible === undefined) comp.visible = true;
    if (!comp.visibleCondition) comp.visibleCondition = "";
  }
}, { immediate: true, deep: true });
</script>

<style scoped>
.property-panel {
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
  box-shadow: -4px 0 20px rgba(0, 0, 0, 0.04);
}

.panel-header {
  background: linear-gradient(180deg, #ffffff 0%, #f9fafb 100%);
  border-bottom: 1px solid rgba(0, 0, 0, 0.04);
}

.config-section {
  padding: 12px;
  margin: 8px;
  background: rgba(255, 255, 255, 0.6);
  border-radius: 12px;
  border: 1px solid rgba(0, 0, 0, 0.04);
  transition: all 0.2s ease;
}

.config-section:hover {
  background: rgba(255, 255, 255, 0.9);
  border-color: rgba(0, 0, 0, 0.06);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

.section-header {
  border-radius: 6px;
  transition: background 0.15s ease;
}

.section-header:hover {
  background: rgba(99, 102, 241, 0.04);
}

.config-label {
  display: block;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  margin-bottom: 6px;
  letter-spacing: 0.01em;
}

.config-item {
  margin-bottom: 0;
}

/* 组件信息卡片 */
.component-info-card {
  background: linear-gradient(135deg, #f8fafc 0%, #ffffff 100%);
  border: 1px solid rgba(0, 0, 0, 0.04);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.02);
  transition: all 0.2s ease;
}

.component-info-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
}

/* Tab 按钮样式 */
.flex.border-b button {
  transition: all 0.2s ease;
}

.flex.border-b button:hover {
  background: rgba(99, 102, 241, 0.04);
}

/* 间距编辑器样式 - 更现代的设计 */
.spacing-editor {
  display: flex;
  justify-content: center;
  padding: 8px 0;
}

.spacing-box {
  position: relative;
  width: 200px;
  height: 140px;
  background: linear-gradient(135deg, #fef9c3 0%, #fef3c7 100%);
  border: 1px dashed #fbbf24;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.spacing-label {
  position: absolute;
  top: 6px;
  left: 10px;
  font-size: 9px;
  color: #92400e;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.spacing-inputs {
  position: relative;
  width: 100%;
  height: 100%;
}

.spacing-input {
  position: absolute;
  width: 32px;
  height: 22px;
  border: 1px solid #fbbf24;
  border-radius: 6px;
  text-align: center;
  font-size: 10px;
  font-weight: 500;
  background: white;
  outline: none;
  transition: all 0.15s ease;
}

.spacing-input:focus {
  border-color: #f59e0b;
  box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.15);
  transform: scale(1.05);
}

.spacing-input.top { top: 20px; left: 50%; transform: translateX(-50%); }
.spacing-input.right { right: 8px; top: 50%; transform: translateY(-50%); }
.spacing-input.bottom { bottom: 20px; left: 50%; transform: translateX(-50%); }
.spacing-input.left { left: 8px; top: 50%; transform: translateY(-50%); }

.spacing-inner {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100px;
  height: 60px;
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 1px dashed #60a5fa;
  border-radius: 8px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.02);
}

.spacing-inner .spacing-label {
  color: #1e40af;
}

.spacing-inputs-inner {
  position: relative;
  width: 100%;
  height: 100%;
}

.spacing-input-inner {
  position: absolute;
  width: 26px;
  height: 18px;
  border: 1px solid #93c5fd;
  border-radius: 4px;
  text-align: center;
  font-size: 9px;
  font-weight: 500;
  background: white;
  outline: none;
  transition: all 0.15s ease;
}

.spacing-input-inner:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
  transform: scale(1.05);
}

.spacing-input-inner.top { top: 2px; left: 50%; transform: translateX(-50%); }
.spacing-input-inner.right { right: 2px; top: 50%; transform: translateY(-50%); }
.spacing-input-inner.bottom { bottom: 2px; left: 50%; transform: translateX(-50%); }
.spacing-input-inner.left { left: 2px; top: 50%; transform: translateY(-50%); }

.spacing-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 30px;
  height: 20px;
  background: linear-gradient(135deg, #e5e7eb 0%, #d1d5db 100%);
  border-radius: 4px;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.05);
}

/* 滚动条美化 */
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.08);
  border-radius: 3px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.12);
}

/* Binding indicator style */
.binding-indicator {
  margin-bottom: 6px;
}

.binding-indicator :deep(.n-tag) {
  max-width: 100%;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  border: 1px solid rgba(99, 102, 241, 0.2);
}

.binding-indicator :deep(.n-tag__content) {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  font-size: 10px;
}

/* 输入框美化 */
:deep(.n-input) {
  --n-border-radius: 8px;
  transition: all 0.2s ease;
}

:deep(.n-input:hover) {
  --n-border-hover: 1px solid rgba(99, 102, 241, 0.3);
}

:deep(.n-input:focus-within) {
  --n-border-focus: 1px solid rgba(99, 102, 241, 0.5);
  --n-box-shadow-focus: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

/* 选择器美化 */
:deep(.n-select) {
  --n-border-radius: 8px;
}

/* 开关美化 */
:deep(.n-switch) {
  --n-rail-color-active: #6366f1;
}

/* 滑块美化 */
:deep(.n-slider) {
  --n-fill-color: #6366f1;
  --n-fill-color-hover: #4f46e5;
}

/* 颜色选择器美化 */
:deep(.n-color-picker-trigger) {
  border-radius: 8px;
}

/* 空状态美化 */
:deep(.n-empty) {
  padding: 32px 16px;
}

/* 警告框美化 */
:deep(.n-alert) {
  border-radius: 10px;
  background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
  border: 1px solid rgba(59, 130, 246, 0.15);
}
</style>
