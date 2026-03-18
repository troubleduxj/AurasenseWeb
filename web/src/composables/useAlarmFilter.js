/**
 * 报警过滤配置 Hook
 * 用于保存和管理用户的报警过滤偏好
 */

import { ref, watch } from 'vue'

const STORAGE_KEY = 'alarm_filter_config'

export function useAlarmFilter() {
  // 过滤配置
  const filterConfig = ref({
    deviceTypes: [],      // 设备类型过滤
    alarmLevels: [],      // 报警级别过滤
    showResolved: true,   // 是否显示已解决的报警
    autoRefresh: true,    // 是否自动刷新
    refreshInterval: 30,  // 自动刷新间隔（秒）
  })

  // 从 localStorage 加载配置
  const loadConfig = () => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY)
      if (saved) {
        const parsed = JSON.parse(saved)
        filterConfig.value = { ...filterConfig.value, ...parsed }
        console.log('✅ 加载报警过滤配置:', filterConfig.value)
      }
    } catch (error) {
      console.error('❌ 加载报警过滤配置失败:', error)
    }
  }

  // 保存配置到 localStorage
  const saveConfig = () => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(filterConfig.value))
      console.log('✅ 保存报警过滤配置:', filterConfig.value)
    } catch (error) {
      console.error('❌ 保存报警过滤配置失败:', error)
    }
  }

  // 重置配置
  const resetConfig = () => {
    filterConfig.value = {
      deviceTypes: [],
      alarmLevels: [],
      showResolved: true,
      autoRefresh: true,
      refreshInterval: 30,
    }
    saveConfig()
  }

  // 判断报警是否应该显示
  const shouldShowAlarm = (alarm) => {
    // 设备类型过滤
    if (filterConfig.value.deviceTypes.length > 0) {
      if (!filterConfig.value.deviceTypes.includes(alarm.device_type_code)) {
        return false
      }
    }

    // 报警级别过滤
    if (filterConfig.value.alarmLevels.length > 0) {
      if (!filterConfig.value.alarmLevels.includes(alarm.alarm_level)) {
        return false
      }
    }

    // 已解决报警过滤
    if (!filterConfig.value.showResolved && alarm.status === 'resolved') {
      return false
    }

    return true
  }

  // 过滤报警列表
  const filterAlarms = (alarms) => {
    if (!alarms || !Array.isArray(alarms)) {
      return []
    }
    return alarms.filter(shouldShowAlarm)
  }

  // 监听配置变化，自动保存
  watch(
    filterConfig,
    () => {
      saveConfig()
    },
    { deep: true }
  )

  // 初始化时加载配置
  loadConfig()

  return {
    filterConfig,
    loadConfig,
    saveConfig,
    resetConfig,
    shouldShowAlarm,
    filterAlarms,
  }
}

export default useAlarmFilter

