<template>
  <div class="component-preview-renderer">
    <!-- NButton 按钮 -->
    <template v-if="componentType === 'NButton'">
      <div class="flex items-center justify-center p-2">
        <n-button
          :type="props.type || 'default'"
          :dashed="!!props.dashed"
          :round="!!props.round"
          :size="previewSize"
          :disabled="!!props.disabled"
        >
          {{ props.title || "按钮" }}
        </n-button>
      </div>
    </template>

    <!-- NText 文本 -->
    <template v-else-if="componentType === 'NText'">
      <div
        class="p-2"
        :class="{
          italic: !!props.italic,
          'text-center': true,
        }"
      >
        <n-text :depth="props.depth || 2" :tag="props.tag || 'span'">
          {{ props.content || "文本内容" }}
        </n-text>
      </div>
    </template>

    <!-- NDivider 分割线 -->
    <template v-else-if="componentType === 'NDivider'">
      <div class="p-2">
        <n-divider
          :dashed="!!props.dashed"
          :title-placement="props['title-placement'] || 'center'"
          :vertical="!!props.vertical"
        >
          {{ props.title || "" }}
        </n-divider>
      </div>
    </template>

    <!-- NImage 图片 -->
    <template v-else-if="componentType === 'NImage'">
      <div class="flex items-center justify-center p-2">
        <n-image
          :src="props.src"
          :width="props.width || 200"
          :height="props.height || 150"
          :object-fit="props['object-fit'] || 'cover'"
          :preview-disabled="!!props.previewDisabled"
        />
      </div>
    </template>

    <!-- Container 容器 -->
    <template v-else-if="componentType === 'Container'">
      <div
        class="border-2 border-gray-300 rounded-lg border-dashed bg-gray-50 p-3"
        :style="{ minHeight: props.minHeight || '100px' }"
      >
        <div class="mb-2 text-xs text-gray-400">
          {{ props.title || "容器区域" }}
        </div>
        <div class="text-center text-xs text-gray-300">可拖拽组件到此区域</div>
      </div>
    </template>

    <!-- LineChart 折线图 -->
    <template v-else-if="componentType === 'LineChart'">
      <div class="p-2">
        <div class="preview-chart-placeholder">
          <svg viewBox="0 0 200 80" class="h-full w-full">
            <polyline
              fill="none"
              stroke="#3b82f6"
              stroke-width="2"
              points="0,60 30,45 60,55 90,35 120,40 150,20 180,30 200,15"
            />
            <circle cx="0" cy="60" r="3" fill="#3b82f6" />
            <circle cx="30" cy="45" r="3" fill="#3b82f6" />
            <circle cx="60" cy="55" r="3" fill="#3b82f6" />
            <circle cx="90" cy="35" r="3" fill="#3b82f6" />
            <circle cx="120" cy="40" r="3" fill="#3b82f6" />
            <circle cx="150" cy="20" r="3" fill="#3b82f6" />
            <circle cx="180" cy="30" r="3" fill="#3b82f6" />
            <circle cx="200" cy="15" r="3" fill="#3b82f6" />
          </svg>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "折线图" }}
        </div>
      </div>
    </template>

    <!-- BarChart 柱状图 -->
    <template v-else-if="componentType === 'BarChart'">
      <div class="p-2">
        <div class="preview-chart-placeholder horizontal">
          <div class="h-full flex items-end justify-center gap-1 pb-2">
            <div class="w-4 rounded-t bg-blue-500" style="height: 60%"></div>
            <div class="w-4 rounded-t bg-blue-400" style="height: 80%"></div>
            <div class="w-4 rounded-t bg-blue-600" style="height: 45%"></div>
            <div class="w-4 rounded-t bg-blue-500" style="height: 90%"></div>
            <div class="w-4 rounded-t bg-blue-400" style="height: 65%"></div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "柱状图" }}
        </div>
      </div>
    </template>

    <!-- PieChart 饼图 -->
    <template v-else-if="componentType === 'PieChart'">
      <div class="p-2">
        <div class="preview-chart-placeholder flex items-center justify-center">
          <svg viewBox="0 0 100 100" class="h-20 w-20">
            <circle cx="50" cy="50" r="40" fill="#3b82f6" />
            <path d="M50 50 L50 10 A40 40 0 0 1 85 65 Z" fill="#93c5fd" />
            <path d="M50 50 L85 65 A40 40 0 0 1 50 90 Z" fill="#60a5fa" />
            <path d="M50 50 L50 90 A40 40 0 0 1 15 65 Z" fill="#2563eb" />
          </svg>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "饼图" }}
        </div>
      </div>
    </template>

    <!-- GaugeChart 仪表盘 -->
    <template v-else-if="componentType === 'GaugeChart'">
      <div class="p-2">
        <div class="preview-chart-placeholder flex items-center justify-center">
          <svg viewBox="0 0 100 60" class="w-20 h-12">
            <!-- 背景弧 -->
            <path d="M10 50 A40 40 0 0 1 90 50" fill="none" stroke="#e5e7eb" stroke-width="8" stroke-linecap="round"/>
            <!-- 进度弧 -->
            <path d="M10 50 A40 40 0 0 1 65 15" fill="none" stroke="#3b82f6" stroke-width="8" stroke-linecap="round"/>
            <!-- 指针 -->
            <line x1="50" y1="50" x2="60" y2="25" stroke="#333" stroke-width="2" stroke-linecap="round"/>
            <circle cx="50" cy="50" r="4" fill="#333"/>
          </svg>
        </div>
        <div class="mt-1 text-center">
          <span class="text-lg font-bold text-gray-700">{{ props.value || 75 }}{{ props.unit || '%' }}</span>
        </div>
        <div class="text-center text-xs text-gray-400">
          {{ props.title || "仪表盘" }}
        </div>
      </div>
    </template>

    <!-- ProgressBar 进度条 -->
    <template v-else-if="componentType === 'ProgressBar'">
      <div class="p-3">
        <template v-if="props.type === 'circle'">
          <div class="flex items-center justify-center">
            <svg viewBox="0 0 100 100" class="w-16 h-16">
              <circle cx="50" cy="50" r="40" fill="none" stroke="#e5e7eb" stroke-width="8"/>
              <circle cx="50" cy="50" r="40" fill="none" stroke="#3b82f6" stroke-width="8" 
                stroke-dasharray="251.2" :stroke-dashoffset="251.2 * (1 - (props.value || 75) / 100)"
                transform="rotate(-90 50 50)" stroke-linecap="round"/>
              <text x="50" y="55" text-anchor="middle" class="text-sm font-bold" fill="#333">{{ props.value || 75 }}%</text>
            </svg>
          </div>
        </template>
        <template v-else>
          <div class="mb-2 flex items-center justify-between">
            <span class="text-sm text-gray-600">{{ props.title || "进度" }}</span>
            <span class="text-sm font-medium">{{ props.value || 75 }}%</span>
          </div>
          <div class="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div class="h-full bg-blue-500 rounded-full transition-all" :style="{ width: (props.value || 75) + '%' }"></div>
          </div>
        </template>
      </div>
    </template>

    <!-- NumberFlip 数字翻牌器 -->
    <template v-else-if="componentType === 'NumberFlip'">
      <div class="p-3 flex items-center justify-center">
        <div class="flex items-center gap-1">
          <span v-if="props.prefix" class="text-lg text-gray-500">{{ props.prefix }}</span>
          <div class="flex gap-0.5">
            <div v-for="(digit, idx) in formatNumberFlipValue(props.value || 12345)" :key="idx"
              class="w-8 h-10 bg-gray-100 rounded flex items-center justify-center text-xl font-bold text-gray-700">
              {{ digit }}
            </div>
          </div>
          <span v-if="props.suffix" class="text-lg text-gray-500">{{ props.suffix }}</span>
        </div>
      </div>
      <div class="text-center text-xs text-gray-400">
        {{ props.title || "数字翻牌器" }}
      </div>
    </template>

    <!-- StatCard 统计卡片 -->
    <template v-else-if="componentType === 'StatCard' || componentType === 'stat-card'">
      <div class="stat-card-preview">
        <div class="stat-content">
          <div class="stat-icon" :class="props.iconType || 'success'">
            <n-icon :size="24">
              <StatsChartIcon />
            </n-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ formatStatValue(props.value, props.format) }}</div>
            <div class="stat-label">{{ props.label || '统计项' }}</div>
            <div
              v-if="props.trend !== null && props.trend !== undefined"
              class="stat-trend"
              :class="getTrendClass(props.trend)"
            >
              {{ getTrendIcon(props.trend) }} {{ Math.abs(props.trend) }}{{ props.format === 'percent' ? '%' : '' }} {{ props.trendLabel || '较昨日' }}
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- WelcomeCard 欢迎卡片 -->
    <template v-else-if="componentType === 'WelcomeCard' || componentType === 'welcome-card'">
      <div 
        class="welcome-card-preview"
        :style="getWelcomeCardStyle(props.gradientStart, props.gradientEnd, props.gradientAngle)"
      >
        <div class="welcome-content">
          <div class="user-info">
            <div class="avatar-container">
              <div class="user-avatar-placeholder">
                <n-icon :size="24" color="white">
                  <PersonIcon />
                </n-icon>
              </div>
              <div v-if="props.showStatus !== false" class="status-dot" :class="props.status || 'online'"></div>
            </div>
            <div class="user-details">
              <div class="welcome-title">{{ getWelcomeGreeting(props.userName) }}</div>
              <div class="welcome-subtitle">{{ props.subtitle || '欢迎回来，祝您工作愉快！' }}</div>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- ModuleCard 功能模块卡片 -->
    <template v-else-if="componentType === 'ModuleCard' || componentType === 'module-card'">
      <div class="module-card-preview">
        <div class="module-header">
          <div class="module-icon" :style="getModuleIconStyle(props.themeColor, props.themeColorEnd)">
            <n-icon :size="20">
              <AppsIcon />
            </n-icon>
          </div>
          <div v-if="props.badge" class="module-badge" :style="getModuleBadgeStyle(props.themeColor, props.themeColorEnd)">
            {{ props.badge }}
          </div>
        </div>
        <div class="module-content">
          <div class="module-title">{{ props.title || '功能模块' }}</div>
          <div class="module-description">{{ props.description || '模块描述信息' }}</div>
        </div>
        <div class="module-footer">
          <span class="module-action" :style="getModuleBadgeStyle(props.themeColor, props.themeColorEnd)">
            {{ props.actionText || '进入' }}
          </span>
        </div>
      </div>
    </template>

    <!-- FilterForm 筛选表单 -->
    <template v-else-if="componentType === 'FilterForm' || componentType === 'filter-form'">
      <div class="filter-form-preview">
        <div class="filter-form-content">
          <div class="filter-fields">
            <div v-for="(field, index) in getFilterFields(props.fields)" :key="index" class="filter-field-item">
              <span class="filter-field-label">{{ field.label || '字段' }}</span>
              <div class="filter-field-control">
                <div v-if="field.type === 'select'" class="mock-select">
                  <span>{{ field.placeholder || '请选择' }}</span>
                  <n-icon :size="12"><ChevronDownIcon /></n-icon>
                </div>
                <div v-else-if="field.type === 'date'" class="mock-input">
                  <n-icon :size="12"><CalendarIcon /></n-icon>
                  <span>{{ field.placeholder || '选择日期' }}</span>
                </div>
                <div v-else class="mock-input">
                  <span>{{ field.placeholder || '请输入' }}</span>
                </div>
              </div>
            </div>
          </div>
          <div v-if="props.showButtons !== false" class="filter-actions">
            <n-button type="primary" size="small">
              {{ props.queryText || '查询' }}
            </n-button>
            <n-button v-if="props.showReset !== false" size="small">
              {{ props.resetText || '重置' }}
            </n-button>
          </div>
        </div>
      </div>
    </template>

    <!-- ViewToggle 视图切换器 -->
    <template v-else-if="componentType === 'ViewToggle' || componentType === 'view-toggle'">
      <div class="view-toggle-preview">
        <span v-if="props.showTitle && props.title" class="view-toggle-title">{{ props.title }}</span>
        <div class="view-toggle-group" :class="{ 'view-toggle-bordered': props.bordered !== false }">
          <div
            v-for="option in getViewToggleOptions(props.preset, props.options)"
            :key="option.value"
            class="view-toggle-button"
            :class="{ 'is-active': (props.modelValue || 'card') === option.value }"
          >
            <n-icon :size="props.iconSize || 16">
              <GridViewIcon v-if="option.value === 'card'" />
              <TableRowsIcon v-else-if="option.value === 'table'" />
              <ViewListIcon v-else />
            </n-icon>
            <span v-if="props.showLabel !== false && !props.compact" class="button-label">{{ option.label }}</span>
          </div>
        </div>
      </div>
    </template>

    <!-- StatusIndicator 状态指示器 -->
    <template v-else-if="componentType === 'StatusIndicator' || componentType === 'status-indicator'">
      <div class="status-indicator-preview" :class="getStatusIndicatorWrapperClass(props)">
        <div class="status-dot" :class="getStatusDotClass(props)">
          <span v-if="props.animated !== false && isActiveStatusIndicator(props.status)" class="status-pulse"></span>
        </div>
        <span v-if="props.showLabel !== false" class="status-label" :class="getStatusLabelClass(props.status)">
          {{ getStatusLabel(props.status, props.label) }}
        </span>
        <span v-if="props.showInfo && props.info" class="status-info">
          {{ props.info }}
        </span>
      </div>
    </template>

    <!-- ProgressCard 进度卡片 -->
    <template v-else-if="componentType === 'ProgressCard'">
      <div class="p-3">
        <div class="mb-2 flex items-center justify-between">
          <span class="text-sm text-gray-600">{{ props.title || "进度" }}</span>
          <span class="text-sm font-medium">{{ props.value || 75 }}%</span>
        </div>
        <n-progress
          type="line"
          :percentage="props.value || 75"
          :show-indicator="false"
          :height="8"
          :border-radius="4"
          :fill-border-radius="4"
        />
        <div v-if="props.description" class="mt-1 text-xs text-gray-400">
          {{ props.description }}
        </div>
      </div>
    </template>

    <!-- DeviceStatus 设备状态 -->
    <template v-else-if="componentType === 'DeviceStatus'">
      <div class="p-3">
        <div class="flex items-center gap-2">
          <div
            class="h-2 w-2 rounded-full"
            :class="{
              'bg-green-500': props.status === 'online',
              'bg-red-500': props.status === 'offline',
              'bg-yellow-500': props.status === 'warning',
            }"
          ></div>
          <span class="text-sm">{{ props.deviceName || "设备名称" }}</span>
        </div>
        <div class="mt-1 text-xs text-gray-400">
          {{ props.lastUpdate || "刚刚更新" }}
        </div>
      </div>
    </template>

    <!-- AlarmCard 告警卡片 -->
    <template v-else-if="componentType === 'AlarmCard'">
      <div class="p-3">
        <div class="flex items-start gap-2">
          <div
            class="h-8 w-8 flex items-center justify-center rounded"
            :class="{
              'bg-red-100': props.level === 'error',
              'bg-yellow-100': props.level === 'warning',
              'bg-blue-100': props.level === 'info',
            }"
          >
            <n-icon
              :size="16"
              :class="{
                'text-red-500': props.level === 'error',
                'text-yellow-500': props.level === 'warning',
                'text-blue-500': props.level === 'info',
              }"
            >
              <AlertIcon />
            </n-icon>
          </div>
          <div class="flex-1">
            <div class="text-sm font-medium">
              {{ props.title || "告警标题" }}
            </div>
            <div class="text-xs text-gray-400">{{ props.time || "00:00" }}</div>
          </div>
        </div>
      </div>
    </template>

    <!-- DataTable 数据表格 -->
    <template v-else-if="componentType === 'DataTable'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden">
          <div class="bg-gray-100 px-3 py-2 text-xs font-medium text-gray-600">
            表头
          </div>
          <div class="divide-y divide-gray-100">
            <div
              v-for="i in 3"
              :key="i"
              class="px-3 py-2 flex items-center gap-2"
            >
              <div class="h-2 w-2 rounded-full bg-gray-300"></div>
              <div class="h-2 w-20 rounded bg-gray-200"></div>
              <div class="h-2 w-16 rounded bg-gray-200"></div>
            </div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "数据表格" }}
        </div>
      </div>
    </template>

    <!-- Timeline 时间线 -->
    <template v-else-if="componentType === 'Timeline'">
      <div class="p-2">
        <div class="space-y-3">
          <div v-for="i in 3" :key="i" class="flex gap-2">
            <div class="h-2 w-2 mt-1 rounded-full bg-blue-500"></div>
            <div class="flex-1">
              <div class="h-2 w-24 rounded bg-gray-200"></div>
              <div class="mt-1 h-2 w-16 rounded bg-gray-100"></div>
            </div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "时间线" }}
        </div>
      </div>
    </template>

    <!-- Empty 空状态 -->
    <template v-else-if="componentType === 'Empty'">
      <div class="flex flex-col items-center justify-center p-4 text-gray-400">
        <n-icon :size="40" class="mb-2 opacity-50"><AlertCircleIcon /></n-icon>
        <div class="text-sm">{{ props.description || "暂无数据" }}</div>
        <div v-if="props.extra" class="mt-2">
          <n-button size="small" dashed>{{ props.extra }}</n-button>
        </div>
      </div>
    </template>

    <!-- Switch 开关 -->
    <template v-else-if="componentType === 'NSwitch'">
      <div class="flex items-center justify-center p-3 gap-2">
        <span class="text-sm text-gray-600">{{ props.leftText || "关" }}</span>
        <n-switch
          :value="!!props.value"
          :disabled="!!props.disabled"
          :round="!!props.round"
        />
        <span class="text-sm text-gray-600">{{ props.rightText || "开" }}</span>
      </div>
    </template>

    <!-- Input 输入框 -->
    <template v-else-if="componentType === 'NInput'">
      <div class="p-2">
        <n-input
          :value="props.placeholder || '请输入...'"
          :disabled="!!props.disabled"
          :readonly="!!props.readonly"
          :type="props.type || 'text'"
          :size="previewSize"
        />
      </div>
    </template>

    <!-- Select 选择器 -->
    <template v-else-if="componentType === 'NSelect'">
      <div class="p-2">
        <n-select
          :value="props.placeholder || '请选择...'"
          :disabled="!!props.disabled"
          :size="previewSize"
          :multiple="!!props.multiple"
        />
      </div>
    </template>

    <!-- DatePicker 日期选择器 -->
    <template v-else-if="componentType === 'NDatePicker'">
      <div class="p-2">
        <n-date-picker
          :type="props.type || 'date'"
          :disabled="!!props.disabled"
          :size="previewSize"
          :clearable="!!props.clearable"
        />
      </div>
    </template>

    <!-- Rate 评分 -->
    <template v-else-if="componentType === 'NRate'">
      <div class="flex items-center justify-center p-3 gap-1">
        <n-rate
          :value="props.value || 3"
          :count="props.count || 5"
          :disabled="!!props.disabled"
        />
      </div>
    </template>

    <!-- Slider 滑块 -->
    <template v-else-if="componentType === 'NSlider'">
      <div class="p-3">
        <n-slider
          :value="props.value || 50"
          :min="props.min || 0"
          :max="props.max || 100"
          :disabled="!!props.disabled"
          :range="!!props.range"
        />
      </div>
    </template>

    <!-- Card 卡片 -->
    <template v-else-if="componentType === 'NCard'">
      <div class="border rounded-lg overflow-hidden">
        <div v-if="props.title" class="border-b px-3 py-2 font-medium text-sm">
          {{ props.title }}
        </div>
        <div class="p-3 text-sm text-gray-500">
          {{ props.content || "卡片内容区域" }}
        </div>
      </div>
    </template>

    <!-- Collapse 折叠面板 -->
    <template v-else-if="componentType === 'NCollapse'">
      <div class="border rounded-lg overflow-hidden">
        <div class="border-b px-3 py-2 text-sm font-medium bg-gray-50">
          {{ props.title || "可折叠面板" }}
        </div>
        <div class="p-3 text-sm text-gray-500">折叠内容区域</div>
      </div>
    </template>

    <!-- Tag 标签 -->
    <template v-else-if="componentType === 'NTag'">
      <div class="flex flex-wrap gap-1 p-2 justify-center">
        <n-tag
          :type="props.type || 'default'"
          :size="props.size || 'small'"
          :round="!!props.round"
          :bordered="props.bordered !== false"
        >
          {{ props.title || "标签" }}
        </n-tag>
        <n-tag type="success" size="small">成功</n-tag>
        <n-tag type="warning" size="small">警告</n-tag>
        <n-tag type="error" size="small">错误</n-tag>
      </div>
    </template>

    <!-- Badge 徽章 -->
    <template v-else-if="componentType === 'NBadge'">
      <div class="flex items-center justify-center p-2 gap-2">
        <span class="text-sm text-gray-600">{{ props.content || "消息" }}</span>
        <n-badge
          :value="props.value || 5"
          :type="props.type || 'error'"
          :max="props.max || 99"
        />
      </div>
    </template>

    <!-- Avatar 头像 -->
    <template v-else-if="componentType === 'NAvatar'">
      <div class="flex items-center justify-center p-2 gap-2">
        <n-avatar
          :src="props.src"
          :size="props.size || 40"
          :round="props.round !== false"
          :style="{ backgroundColor: props.color || '#3b82f6' }"
        >
          {{ props.text || "U" }}
        </n-avatar>
        <n-avatar :size="32" round style="background-color: #10b981"
          >A</n-avatar
        >
        <n-avatar :size="24" round style="background-color: #f59e0b"
          >B</n-avatar
        >
      </div>
    </template>

    <!-- Anchor 锚点链接 -->
    <template v-else-if="componentType === 'NAnchor'">
      <div class="p-2 border-l-2 border-blue-500 space-y-1">
        <div class="text-xs text-blue-600 pl-2">链接 1</div>
        <div class="text-xs text-gray-500 pl-2">链接 2</div>
        <div class="text-xs text-gray-500 pl-2">链接 3</div>
      </div>
    </template>

    <!-- Breadcrumb 面包屑 -->
    <template v-else-if="componentType === 'NBreadcrumb'">
      <div class="p-2">
        <div class="flex items-center gap-1 text-sm">
          <span class="text-blue-600">首页</span>
          <span class="text-gray-400">/</span>
          <span class="text-blue-600">页面</span>
          <span class="text-gray-400">/</span>
          <span class="text-gray-600">当前</span>
        </div>
      </div>
    </template>

    <!-- Dropdown 下拉菜单 -->
    <template v-else-if="componentType === 'NDropdown'">
      <div class="p-2 flex items-center justify-center">
        <n-button>{{ props.trigger || "点击下拉" }}</n-button>
      </div>
    </template>

    <!-- EditableTable 可编辑表格 -->
    <template v-else-if="componentType === 'EditableTable'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden">
          <div class="bg-gray-100 px-3 py-2 text-xs font-medium text-gray-600 flex items-center justify-between">
            <span>可编辑表格</span>
            <div class="flex gap-1">
              <span class="px-1.5 py-0.5 bg-blue-100 text-blue-600 rounded text-[10px]">编辑</span>
              <span class="px-1.5 py-0.5 bg-green-100 text-green-600 rounded text-[10px]">保存</span>
            </div>
          </div>
          <div class="divide-y divide-gray-100">
            <div v-for="i in 3" :key="i" class="px-3 py-2 flex items-center gap-2 hover:bg-blue-50 cursor-pointer">
              <div class="h-2 w-2 rounded-full" :class="i === 2 ? 'bg-blue-500' : 'bg-gray-300'"></div>
              <div class="h-2 w-20 rounded" :class="i === 2 ? 'bg-blue-200' : 'bg-gray-200'"></div>
              <div class="h-2 w-16 rounded bg-gray-200"></div>
              <div class="ml-auto flex gap-1">
                <div class="w-4 h-4 rounded bg-blue-100"></div>
                <div class="w-4 h-4 rounded bg-red-100"></div>
              </div>
            </div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "可编辑表格" }}
        </div>
      </div>
    </template>

    <!-- TreeTable 树形表格 -->
    <template v-else-if="componentType === 'TreeTable'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden">
          <div class="bg-gray-100 px-3 py-2 text-xs font-medium text-gray-600 flex items-center gap-1">
            <n-icon size="12"><TreeIcon /></n-icon>
            <span>树形表格</span>
          </div>
          <div class="divide-y divide-gray-100">
            <div class="px-3 py-2 flex items-center gap-2">
              <n-icon size="12" class="text-gray-400"><ChevronDownIcon /></n-icon>
              <n-icon size="12" class="text-yellow-500"><FolderIcon /></n-icon>
              <div class="h-2 w-20 rounded bg-gray-200"></div>
            </div>
            <div class="px-3 py-2 pl-8 flex items-center gap-2">
              <n-icon size="12" class="text-gray-400"><ChevronForwardIcon /></n-icon>
              <n-icon size="12" class="text-yellow-500"><FolderIcon /></n-icon>
              <div class="h-2 w-16 rounded bg-gray-200"></div>
            </div>
            <div class="px-3 py-2 pl-8 flex items-center gap-2">
              <div class="w-3"></div>
              <n-icon size="12" class="text-blue-400"><DocumentIcon /></n-icon>
              <div class="h-2 w-14 rounded bg-gray-200"></div>
            </div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "树形表格" }}
        </div>
      </div>
    </template>

    <!-- VirtualTable 虚拟滚动表格 -->
    <template v-else-if="componentType === 'VirtualTable'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden">
          <div class="bg-gray-100 px-3 py-2 text-xs font-medium text-gray-600 flex items-center justify-between">
            <div class="flex items-center gap-1">
              <n-icon size="12"><SpeedometerIcon /></n-icon>
              <span>虚拟滚动表格</span>
            </div>
            <span class="text-[10px] text-gray-400">支持 10000+ 行</span>
          </div>
          <div class="divide-y divide-gray-100 relative">
            <div v-for="i in 4" :key="i" class="px-3 py-2 flex items-center gap-2">
              <div class="h-2 w-8 rounded bg-gray-300 text-[8px] text-center leading-[8px]">{{ i }}</div>
              <div class="h-2 w-20 rounded bg-gray-200"></div>
              <div class="h-2 w-16 rounded bg-gray-200"></div>
              <div class="h-2 w-12 rounded bg-gray-200"></div>
            </div>
            <!-- 滚动条指示 -->
            <div class="absolute right-1 top-1 bottom-1 w-1.5 bg-gray-100 rounded">
              <div class="w-full h-1/3 bg-gray-300 rounded"></div>
            </div>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "虚拟滚动表格" }}
        </div>
      </div>
    </template>

    <!-- RichTextEditor 富文本编辑器 -->
    <template v-else-if="componentType === 'RichTextEditor' || componentType === 'rich-text-editor'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden">
          <div class="bg-gray-100 px-2 py-1.5 flex items-center gap-1 border-b">
            <div class="w-5 h-5 rounded bg-gray-200 flex items-center justify-center text-[10px] font-bold">B</div>
            <div class="w-5 h-5 rounded bg-gray-200 flex items-center justify-center text-[10px] italic">I</div>
            <div class="w-5 h-5 rounded bg-gray-200 flex items-center justify-center text-[10px] underline">U</div>
            <div class="w-px h-4 bg-gray-300 mx-1"></div>
            <div class="w-5 h-5 rounded bg-gray-200"></div>
            <div class="w-5 h-5 rounded bg-gray-200"></div>
          </div>
          <div class="p-2 min-h-[60px] text-xs text-gray-400">
            {{ props.placeholder || '请输入内容...' }}
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "富文本编辑器" }}
        </div>
      </div>
    </template>

    <!-- ImageViewer 图片查看器 -->
    <template v-else-if="componentType === 'ImageViewer' || componentType === 'image-viewer'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden bg-gray-50 flex items-center justify-center" style="height: 80px;">
          <div class="flex flex-col items-center text-gray-400">
            <n-icon size="32"><ImageIcon /></n-icon>
            <span class="text-xs mt-1">图片预览</span>
          </div>
        </div>
        <div class="mt-1 flex justify-center gap-1">
          <div class="w-5 h-5 rounded bg-gray-100 flex items-center justify-center">
            <n-icon size="10"><AddIcon /></n-icon>
          </div>
          <div class="w-5 h-5 rounded bg-gray-100 flex items-center justify-center">
            <n-icon size="10"><RemoveIcon /></n-icon>
          </div>
          <div class="w-5 h-5 rounded bg-gray-100 flex items-center justify-center">
            <n-icon size="10"><ExpandIcon /></n-icon>
          </div>
        </div>
      </div>
    </template>

    <!-- VideoPlayer 视频播放器 -->
    <template v-else-if="componentType === 'VideoPlayer' || componentType === 'video-player'">
      <div class="p-2">
        <div class="border rounded-lg overflow-hidden bg-gray-900 relative" style="height: 80px;">
          <div class="absolute inset-0 flex items-center justify-center">
            <div class="w-10 h-10 rounded-full bg-white/20 flex items-center justify-center">
              <n-icon size="20" color="white"><PlayIcon /></n-icon>
            </div>
          </div>
          <div class="absolute bottom-0 left-0 right-0 bg-black/50 px-2 py-1 flex items-center gap-2">
            <div class="w-3 h-3 rounded-full bg-white/60"></div>
            <div class="flex-1 h-1 bg-white/30 rounded">
              <div class="w-1/3 h-full bg-blue-500 rounded"></div>
            </div>
            <span class="text-[10px] text-white/60">0:00</span>
          </div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "视频播放器" }}
        </div>
      </div>
    </template>

    <!-- FileUpload 文件上传 -->
    <template v-else-if="componentType === 'FileUpload' || componentType === 'file-upload'">
      <div class="p-2">
        <div class="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center hover:border-blue-400 transition-colors">
          <n-icon size="24" class="text-gray-400"><CloudUploadIcon /></n-icon>
          <div class="text-xs text-gray-500 mt-1">点击或拖拽上传</div>
          <div class="text-[10px] text-gray-400 mt-0.5">{{ props.hint || '支持多种格式' }}</div>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "文件上传" }}
        </div>
      </div>
    </template>

    <!-- QRCode 二维码 -->
    <template v-else-if="componentType === 'QRCode' || componentType === 'qrcode'">
      <div class="p-2 flex flex-col items-center">
        <div class="border rounded p-2 bg-white">
          <svg viewBox="0 0 100 100" class="w-16 h-16">
            <!-- 简化的二维码图案 -->
            <rect x="0" y="0" width="28" height="28" fill="#000"/>
            <rect x="4" y="4" width="20" height="20" fill="#fff"/>
            <rect x="8" y="8" width="12" height="12" fill="#000"/>
            <rect x="72" y="0" width="28" height="28" fill="#000"/>
            <rect x="76" y="4" width="20" height="20" fill="#fff"/>
            <rect x="80" y="8" width="12" height="12" fill="#000"/>
            <rect x="0" y="72" width="28" height="28" fill="#000"/>
            <rect x="4" y="76" width="20" height="20" fill="#fff"/>
            <rect x="8" y="80" width="12" height="12" fill="#000"/>
            <!-- 数据区域 -->
            <rect x="36" y="8" width="4" height="4" fill="#000"/>
            <rect x="44" y="8" width="4" height="4" fill="#000"/>
            <rect x="52" y="8" width="4" height="4" fill="#000"/>
            <rect x="36" y="16" width="4" height="4" fill="#000"/>
            <rect x="48" y="16" width="4" height="4" fill="#000"/>
          </svg>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "二维码" }}
        </div>
      </div>
    </template>

    <!-- Barcode 条形码 -->
    <template v-else-if="componentType === 'Barcode' || componentType === 'barcode'">
      <div class="p-2 flex flex-col items-center">
        <div class="border rounded p-2 bg-white">
          <svg viewBox="0 0 120 50" class="w-24 h-10">
            <!-- 简化的条形码图案 -->
            <rect x="5" y="0" width="2" height="40" fill="#000"/>
            <rect x="9" y="0" width="1" height="40" fill="#000"/>
            <rect x="12" y="0" width="3" height="40" fill="#000"/>
            <rect x="18" y="0" width="1" height="40" fill="#000"/>
            <rect x="22" y="0" width="2" height="40" fill="#000"/>
            <rect x="27" y="0" width="1" height="40" fill="#000"/>
            <rect x="31" y="0" width="3" height="40" fill="#000"/>
            <rect x="37" y="0" width="2" height="40" fill="#000"/>
            <rect x="42" y="0" width="1" height="40" fill="#000"/>
            <rect x="46" y="0" width="2" height="40" fill="#000"/>
            <rect x="51" y="0" width="3" height="40" fill="#000"/>
            <rect x="57" y="0" width="1" height="40" fill="#000"/>
            <rect x="61" y="0" width="2" height="40" fill="#000"/>
            <rect x="66" y="0" width="1" height="40" fill="#000"/>
            <rect x="70" y="0" width="3" height="40" fill="#000"/>
            <rect x="76" y="0" width="2" height="40" fill="#000"/>
            <rect x="81" y="0" width="1" height="40" fill="#000"/>
            <rect x="85" y="0" width="2" height="40" fill="#000"/>
            <rect x="90" y="0" width="3" height="40" fill="#000"/>
            <rect x="96" y="0" width="1" height="40" fill="#000"/>
            <rect x="100" y="0" width="2" height="40" fill="#000"/>
            <rect x="105" y="0" width="1" height="40" fill="#000"/>
            <rect x="109" y="0" width="3" height="40" fill="#000"/>
            <text x="60" y="48" text-anchor="middle" font-size="6" fill="#000">123456789</text>
          </svg>
        </div>
        <div class="mt-1 text-center text-xs text-gray-400">
          {{ props.title || "条形码" }}
        </div>
      </div>
    </template>

    <!-- 未知组件 -->
    <template v-else>
      <div class="flex flex-col items-center justify-center p-4 text-gray-400">
        <n-icon :size="32" class="mb-2">
          <component :is="getComponentIcon(componentType)" />
        </n-icon>
        <span class="text-sm">{{ componentType }}</span>
        <span class="mt-1 text-xs opacity-60">预览不可用</span>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed } from "vue";
import {
  NButton,
  NText,
  NDivider,
  NImage,
  NProgress,
  NIcon,
  NSwitch,
  NInput,
  NSelect,
  NDatePicker,
  NRate,
  NSlider,
  NTag,
  NBadge,
  NAvatar,
  NCard,
} from "naive-ui";
import {
  AlertCircleOutline as AlertIcon,
  AlertCircle as AlertCircleIcon,
  StatsChartOutline as StatsChartIcon,
  PersonOutline as PersonIcon,
  AppsOutline as AppsIcon,
  ChevronDownOutline as ChevronDownIcon,
  ChevronForwardOutline as ChevronForwardIcon,
  CalendarOutline as CalendarIcon,
  GridOutline as GridViewIcon,
  ListOutline as ViewListIcon,
  ReorderFourOutline as TableRowsIcon,
  GitBranchOutline as TreeIcon,
  FolderOutline as FolderIcon,
  DocumentOutline as DocumentIcon,
  SpeedometerOutline as SpeedometerIcon,
  // 媒体组件图标
  ImageOutline as ImageIcon,
  AddOutline as AddIcon,
  RemoveOutline as RemoveIcon,
  ExpandOutline as ExpandIcon,
  PlayOutline as PlayIcon,
  CloudUploadOutline as CloudUploadIcon,
} from "@vicons/ionicons5";

// 使用 props 访问传入的属性
const props = defineProps({
  componentType: {
    type: String,
    required: true,
  },
  props: {
    type: Object,
    default: () => ({}),
  },
});

const previewSize = computed(() => {
  const sizeMap = {
    small: "small",
    medium: "medium",
    large: "large",
  };
  return sizeMap[props.props?.size || ""] || "small";
});

const iconMap = {
  StatsChartIcon,
};

const getComponentIcon = (iconName) => {
  if (iconMap[iconName]) return iconMap[iconName];
  return StatsChartIcon;
};

// NumberFlip helper function
const formatNumberFlipValue = (value) => {
  const num = typeof value === 'number' ? value : parseInt(value) || 0;
  return num.toLocaleString().split('');
};

// StatCard helper functions
const formatStatValue = (value, format) => {
  const val = typeof value === 'string' ? parseFloat(value) || 0 : (value || 0);
  
  switch (format) {
    case 'percent':
      return `${val}%`;
    case 'currency':
      return `¥${val.toLocaleString()}`;
    case 'number':
    default:
      return val.toLocaleString();
  }
};

const getTrendClass = (trend) => {
  if (trend > 0) return 'positive';
  if (trend < 0) return 'negative';
  return 'neutral';
};

const getTrendIcon = (trend) => {
  if (trend > 0) return '↗';
  if (trend < 0) return '↘';
  return '→';
};

// WelcomeCard helper functions
const getWelcomeCardStyle = (gradientStart, gradientEnd, gradientAngle) => {
  const start = gradientStart || '#667eea';
  const end = gradientEnd || '#764ba2';
  const angle = gradientAngle || 135;
  return {
    background: `linear-gradient(${angle}deg, ${start} 0%, ${end} 100%)`
  };
};

const getWelcomeGreeting = (userName) => {
  const hour = new Date().getHours();
  let greeting = '你好';
  if (hour < 6) greeting = '夜深了';
  else if (hour < 9) greeting = '早上好';
  else if (hour < 12) greeting = '上午好';
  else if (hour < 14) greeting = '中午好';
  else if (hour < 18) greeting = '下午好';
  else if (hour < 22) greeting = '晚上好';
  else greeting = '夜深了';
  return `${greeting}，${userName || '用户'} 🎉`;
};

// ModuleCard helper functions
const hexToRgba = (hex, alpha) => {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex || '#667eea');
  if (result) {
    const r = parseInt(result[1], 16);
    const g = parseInt(result[2], 16);
    const b = parseInt(result[3], 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }
  return hex;
};

const getModuleIconStyle = (themeColor, themeColorEnd) => {
  const start = themeColor || '#667eea';
  const end = themeColorEnd || '#764ba2';
  return {
    background: `linear-gradient(135deg, ${hexToRgba(start, 0.1)}, ${hexToRgba(end, 0.1)})`,
    color: start
  };
};

const getModuleBadgeStyle = (themeColor, themeColorEnd) => {
  const start = themeColor || '#667eea';
  const end = themeColorEnd || '#764ba2';
  return {
    background: `linear-gradient(135deg, ${start}, ${end})`
  };
};

// FilterForm helper functions
const getFilterFields = (fields) => {
  if (Array.isArray(fields) && fields.length > 0) {
    return fields.slice(0, 3); // Show max 3 fields in preview
  }
  // Default fields for preview
  return [
    { key: 'keyword', label: '关键词', type: 'input', placeholder: '请输入' },
    { key: 'status', label: '状态', type: 'select', placeholder: '请选择' },
    { key: 'date', label: '日期', type: 'date', placeholder: '选择日期' }
  ];
};

// ViewToggle helper functions
const viewTogglePresets = {
  'card-table': [
    { value: 'card', label: '卡片视图', icon: 'grid' },
    { value: 'table', label: '表格视图', icon: 'table' }
  ],
  'card-list': [
    { value: 'card', label: '卡片视图', icon: 'grid' },
    { value: 'list', label: '列表视图', icon: 'list' }
  ],
  'card-table-list': [
    { value: 'card', label: '卡片视图', icon: 'grid' },
    { value: 'table', label: '表格视图', icon: 'table' },
    { value: 'list', label: '列表视图', icon: 'list' }
  ]
};

const getViewToggleOptions = (preset, options) => {
  // If preset is provided, use preset options
  if (preset && viewTogglePresets[preset]) {
    return viewTogglePresets[preset];
  }
  // If custom options are provided
  if (Array.isArray(options) && options.length > 0) {
    return options.map(opt => ({
      value: opt.value || opt,
      label: opt.label || opt.value || opt,
      icon: opt.icon || 'grid'
    }));
  }
  // Default to card-table preset
  return viewTogglePresets['card-table'];
};

// StatusIndicator helper functions
const statusLabels = {
  online: '在线',
  offline: '离线',
  connecting: '连接中',
  warning: '警告',
  error: '错误',
  idle: '空闲',
  busy: '忙碌'
};

const getStatusLabel = (status, customLabel) => {
  return customLabel || statusLabels[status] || status || '离线';
};

const isActiveStatusIndicator = (status) => {
  return ['online', 'connecting', 'busy'].includes(status);
};

const getStatusIndicatorWrapperClass = (props) => {
  const size = props.size || 'medium';
  const direction = props.direction || 'horizontal';
  const align = props.align || 'left';
  return {
    [`status-indicator--${size}`]: true,
    [`status-indicator--${direction}`]: true,
    [`status-indicator--${align}`]: true,
    'status-indicator--compact': props.compact
  };
};

const getStatusDotClass = (props) => {
  const status = props.status || 'offline';
  const animated = props.animated !== false;
  return {
    [`status-dot--${status}`]: true,
    'status-dot--animated': animated && isActiveStatusIndicator(status)
  };
};

const getStatusLabelClass = (status) => {
  return {
    [`status-label--${status || 'offline'}`]: true
  };
};
</script>

<style scoped>
.preview-chart-placeholder {
  width: 100%;
  height: 80px;
  background: linear-gradient(
    180deg,
    rgba(59, 130, 246, 0.05) 0%,
    rgba(59, 130, 246, 0.1) 100%
  );
  border-radius: 8px;
  border: 1px dashed rgba(59, 130, 246, 0.2);
}

.preview-chart-placeholder.horizontal {
  height: 100px;
}

/* WelcomeCard Preview Styles */
.welcome-card-preview {
  border-radius: 12px;
  padding: 16px;
  min-height: 100px;
  color: white;
}

.welcome-card-preview .welcome-content {
  display: flex;
  align-items: center;
}

.welcome-card-preview .user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.welcome-card-preview .avatar-container {
  position: relative;
}

.welcome-card-preview .user-avatar-placeholder {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid rgba(255, 255, 255, 0.3);
}

.welcome-card-preview .status-dot {
  position: absolute;
  bottom: 2px;
  right: 2px;
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: 2px solid white;
}

.welcome-card-preview .status-dot.online {
  background: #52c41a;
}

.welcome-card-preview .status-dot.offline {
  background: #999;
}

.welcome-card-preview .status-dot.busy {
  background: #ff4d4f;
}

.welcome-card-preview .status-dot.away {
  background: #faad14;
}

.welcome-card-preview .user-details {
  flex: 1;
}

.welcome-card-preview .welcome-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 4px;
}

.welcome-card-preview .welcome-subtitle {
  font-size: 12px;
  opacity: 0.9;
}

/* ModuleCard Preview Styles */
.module-card-preview {
  border-radius: 12px;
  background: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(0, 0, 0, 0.05);
  min-height: 140px;
  display: flex;
  flex-direction: column;
}

.module-card-preview .module-header {
  padding: 12px 12px 0 12px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.module-card-preview .module-icon {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.module-card-preview .module-badge {
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 10px;
  font-weight: 600;
  color: white;
}

.module-card-preview .module-content {
  padding: 10px 12px;
  flex: 1;
}

.module-card-preview .module-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a1a;
  margin-bottom: 4px;
}

.module-card-preview .module-description {
  font-size: 11px;
  color: #666;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.module-card-preview .module-footer {
  padding: 0 12px 12px 12px;
}

.module-card-preview .module-action {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 600;
  color: white;
}

/* FilterForm Preview Styles */
.filter-form-preview {
  border-radius: 10px;
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid rgba(0, 0, 0, 0.05);
  padding: 12px;
}

.filter-form-preview .filter-form-content {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-form-preview .filter-fields {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  flex: 1;
}

.filter-form-preview .filter-field-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.filter-form-preview .filter-field-label {
  font-size: 11px;
  color: #666;
  white-space: nowrap;
}

.filter-form-preview .filter-field-control {
  min-width: 80px;
}

.filter-form-preview .mock-input,
.filter-form-preview .mock-select {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  font-size: 10px;
  color: #999;
  background: #fafafa;
}

.filter-form-preview .mock-select {
  justify-content: space-between;
}

.filter-form-preview .filter-actions {
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}

/* ViewToggle Preview Styles */
.view-toggle-preview {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
}

.view-toggle-preview .view-toggle-title {
  font-size: 12px;
  color: #666;
  white-space: nowrap;
}

.view-toggle-preview .view-toggle-group {
  display: flex;
  border-radius: 6px;
  overflow: hidden;
  background: #fff;
}

.view-toggle-preview .view-toggle-bordered {
  border: 1px solid #e0e0e6;
}

.view-toggle-preview .view-toggle-button {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 6px 12px;
  font-size: 12px;
  color: #666;
  cursor: pointer;
  transition: all 0.2s ease;
  background: transparent;
}

.view-toggle-preview .view-toggle-button:not(:last-child) {
  border-right: 1px solid #e0e0e6;
}

.view-toggle-preview .view-toggle-button.is-active {
  background: #18a058;
  color: white;
}

.view-toggle-preview .view-toggle-button .button-label {
  font-size: 11px;
}

/* StatusIndicator Preview Styles */
.status-indicator-preview {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px;
  width: 100%;
}

.status-indicator-preview.status-indicator--horizontal {
  flex-direction: row;
}

.status-indicator-preview.status-indicator--vertical {
  flex-direction: column;
  gap: 4px;
}

.status-indicator-preview.status-indicator--left {
  justify-content: flex-start;
}

.status-indicator-preview.status-indicator--center {
  justify-content: center;
}

.status-indicator-preview.status-indicator--right {
  justify-content: flex-end;
}

.status-indicator-preview.status-indicator--compact {
  gap: 4px;
}

.status-indicator-preview.status-indicator--small {
  font-size: 12px;
}

.status-indicator-preview.status-indicator--small .status-dot {
  width: 6px;
  height: 6px;
}

.status-indicator-preview.status-indicator--medium {
  font-size: 14px;
}

.status-indicator-preview.status-indicator--medium .status-dot {
  width: 8px;
  height: 8px;
}

.status-indicator-preview.status-indicator--large {
  font-size: 16px;
}

.status-indicator-preview.status-indicator--large .status-dot {
  width: 10px;
  height: 10px;
}

.status-indicator-preview .status-dot {
  position: relative;
  border-radius: 50%;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.status-indicator-preview .status-dot--online {
  background-color: #52c41a;
  box-shadow: 0 0 0 2px rgba(82, 196, 26, 0.2);
}

.status-indicator-preview .status-dot--offline {
  background-color: #d9d9d9;
  box-shadow: 0 0 0 2px rgba(217, 217, 217, 0.2);
}

.status-indicator-preview .status-dot--connecting {
  background-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.status-indicator-preview .status-dot--warning {
  background-color: #faad14;
  box-shadow: 0 0 0 2px rgba(250, 173, 20, 0.2);
}

.status-indicator-preview .status-dot--error {
  background-color: #ff4d4f;
  box-shadow: 0 0 0 2px rgba(255, 77, 79, 0.2);
}

.status-indicator-preview .status-dot--idle {
  background-color: #722ed1;
  box-shadow: 0 0 0 2px rgba(114, 46, 209, 0.2);
}

.status-indicator-preview .status-dot--busy {
  background-color: #fa8c16;
  box-shadow: 0 0 0 2px rgba(250, 140, 22, 0.2);
}

.status-indicator-preview .status-pulse {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100%;
  height: 100%;
  border-radius: 50%;
  animation: statusPulse 2s ease-in-out infinite;
}

.status-indicator-preview .status-dot--online .status-pulse {
  background-color: rgba(82, 196, 26, 0.4);
}

.status-indicator-preview .status-dot--connecting .status-pulse {
  background-color: rgba(24, 144, 255, 0.4);
  animation: statusPulse 1.5s ease-in-out infinite;
}

.status-indicator-preview .status-dot--busy .status-pulse {
  background-color: rgba(250, 140, 22, 0.4);
}

@keyframes statusPulse {
  0% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 1;
  }
  50% {
    transform: translate(-50%, -50%) scale(2);
    opacity: 0.5;
  }
  100% {
    transform: translate(-50%, -50%) scale(2.5);
    opacity: 0;
  }
}

.status-indicator-preview .status-dot--connecting.status-dot--animated {
  animation: statusBlink 1s ease-in-out infinite;
}

@keyframes statusBlink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.4;
  }
}

.status-indicator-preview .status-label {
  color: #666;
  white-space: nowrap;
  transition: color 0.3s ease;
}

.status-indicator-preview .status-label--online {
  color: #52c41a;
}

.status-indicator-preview .status-label--offline {
  color: #999;
}

.status-indicator-preview .status-label--connecting {
  color: #1890ff;
}

.status-indicator-preview .status-label--warning {
  color: #faad14;
}

.status-indicator-preview .status-label--error {
  color: #ff4d4f;
}

.status-indicator-preview .status-label--idle {
  color: #722ed1;
}

.status-indicator-preview .status-label--busy {
  color: #fa8c16;
}

.status-indicator-preview .status-info {
  color: #999;
  font-size: 0.85em;
  white-space: nowrap;
}
</style>
