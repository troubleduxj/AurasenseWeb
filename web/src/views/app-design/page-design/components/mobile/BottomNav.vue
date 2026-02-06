<template>
  <div class="mobile-bottom-nav" :style="navStyle">
    <div
      v-for="(item, index) in items"
      :key="index"
      class="nav-item"
      :class="{ active: activeIndex === index }"
      @click="handleItemClick(index, item)"
    >
      <div class="nav-icon">
        <n-icon v-if="item.icon" :component="getIcon(item.icon)" :size="iconSize" />
        <img v-else-if="item.iconUrl" :src="item.iconUrl" class="custom-icon" />
      </div>
      <div v-if="showLabel" class="nav-label">{{ item.label }}</div>
      <div v-if="item.badge" class="nav-badge" :class="{ dot: item.badge === 'dot' }">
        {{ item.badge !== 'dot' ? item.badge : '' }}
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { NIcon } from 'naive-ui'
import {
  HomeOutline,
  SearchOutline,
  AddCircleOutline,
  ChatbubbleOutline,
  PersonOutline,
  SettingsOutline,
  HeartOutline,
  CartOutline,
  NotificationsOutline,
  GridOutline
} from '@vicons/ionicons5'

interface NavItem {
  label: string
  icon?: string
  iconUrl?: string
  badge?: string | number | 'dot'
  path?: string
}

interface Props {
  items?: NavItem[]
  defaultActive?: number
  activeColor?: string
  inactiveColor?: string
  backgroundColor?: string
  showLabel?: boolean
  iconSize?: number
  fixed?: boolean
  safeAreaInsetBottom?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  items: () => [
    { label: '首页', icon: 'home' },
    { label: '分类', icon: 'grid' },
    { label: '发布', icon: 'add' },
    { label: '消息', icon: 'chat' },
    { label: '我的', icon: 'person' }
  ],
  defaultActive: 0,
  activeColor: '#18a058',
  inactiveColor: '#999',
  backgroundColor: '#fff',
  showLabel: true,
  iconSize: 24,
  fixed: true,
  safeAreaInsetBottom: true
})

const emit = defineEmits<{
  (e: 'change', index: number, item: NavItem): void
  (e: 'click', index: number, item: NavItem): void
}>()

const activeIndex = ref(props.defaultActive)

watch(() => props.defaultActive, (val) => {
  activeIndex.value = val
})

const navStyle = computed(() => ({
  '--active-color': props.activeColor,
  '--inactive-color': props.inactiveColor,
  backgroundColor: props.backgroundColor,
  position: props.fixed ? 'fixed' : 'relative',
  paddingBottom: props.safeAreaInsetBottom ? 'env(safe-area-inset-bottom)' : '0'
}))


const iconMap: Record<string, any> = {
  home: HomeOutline,
  search: SearchOutline,
  add: AddCircleOutline,
  chat: ChatbubbleOutline,
  person: PersonOutline,
  settings: SettingsOutline,
  heart: HeartOutline,
  cart: CartOutline,
  notifications: NotificationsOutline,
  grid: GridOutline
}

function getIcon(iconName: string) {
  return iconMap[iconName] || HomeOutline
}

function handleItemClick(index: number, item: NavItem) {
  activeIndex.value = index
  emit('click', index, item)
  emit('change', index, item)
}
</script>

<style scoped>
.mobile-bottom-nav {
  display: flex;
  align-items: center;
  justify-content: space-around;
  height: 50px;
  bottom: 0;
  left: 0;
  right: 0;
  border-top: 1px solid #eee;
  z-index: 100;
  box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.05);
}

.nav-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4px 0;
  cursor: pointer;
  position: relative;
  color: var(--inactive-color);
  transition: color 0.2s;
}

.nav-item.active {
  color: var(--active-color);
}

.nav-icon {
  display: flex;
  align-items: center;
  justify-content: center;
}

.custom-icon {
  width: 24px;
  height: 24px;
  object-fit: contain;
}

.nav-label {
  font-size: 10px;
  margin-top: 2px;
  white-space: nowrap;
}

.nav-badge {
  position: absolute;
  top: 0;
  right: 50%;
  transform: translateX(12px);
  min-width: 16px;
  height: 16px;
  padding: 0 4px;
  font-size: 10px;
  line-height: 16px;
  text-align: center;
  color: #fff;
  background-color: #f5222d;
  border-radius: 8px;
}

.nav-badge.dot {
  min-width: 8px;
  width: 8px;
  height: 8px;
  padding: 0;
  border-radius: 50%;
}
</style>
