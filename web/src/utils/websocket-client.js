/**
 * WebSocket 客户端
 *
 * 用于连接数据视图实时推送服务，支持订阅设备数据更新。
 *
 * 功能：
 * - 连接/断开 WebSocket 服务器
 * - 订阅/取消订阅数据视图更新
 * - 自动重连机制
 * - 心跳保活机制
 *
 * Requirements:
 * - 6.1: 接受订阅请求
 * - 6.2: 推送数据更新
 *
 * @example
 * import { websocketClient } from '@/utils/websocket-client'
 *
 * // 连接服务器
 * await websocketClient.connect()
 *
 * // 订阅数据更新
 * websocketClient.subscribe('view_code', 'device_code', (data) => {
 *   console.log('收到数据更新:', data)
 * })
 *
 * // 取消订阅
 * websocketClient.unsubscribe('view_code', 'device_code')
 *
 * // 断开连接
 * websocketClient.disconnect()
 */

/**
 * WebSocket 连接状态枚举
 */
export const ConnectionState = {
  DISCONNECTED: 'disconnected',
  CONNECTING: 'connecting',
  CONNECTED: 'connected',
  RECONNECTING: 'reconnecting',
}

/**
 * WebSocket 客户端类
 */
export class WebSocketClient {
  /**
   * 创建 WebSocket 客户端实例
   * @param {Object} options - 配置选项
   * @param {string} [options.url] - WebSocket 服务器 URL
   * @param {number} [options.reconnectInterval=3000] - 重连间隔（毫秒）
   * @param {number} [options.maxReconnectAttempts=5] - 最大重连次数
   * @param {number} [options.heartbeatInterval=30000] - 心跳间隔（毫秒）
   * @param {number} [options.heartbeatTimeout=10000] - 心跳超时时间（毫秒）
   */
  constructor(options = {}) {
    // 配置选项
    this._url = options.url || this._getDefaultUrl()
    this._reconnectInterval = options.reconnectInterval || 3000
    this._maxReconnectAttempts = options.maxReconnectAttempts || 5
    this._heartbeatInterval = options.heartbeatInterval || 30000
    this._heartbeatTimeout = options.heartbeatTimeout || 10000

    // 内部状态
    this._ws = null
    this._state = ConnectionState.DISCONNECTED
    this._reconnectAttempts = 0
    this._reconnectTimer = null
    this._heartbeatTimer = null
    this._heartbeatTimeoutTimer = null

    // 订阅管理
    // 格式: { 'view_code:device_code': [callback1, callback2, ...] }
    this._subscriptions = new Map()

    // 事件回调
    this._onMessageCallbacks = []
    this._onStateChangeCallbacks = []
    this._onErrorCallbacks = []

    // 待发送消息队列（连接建立前的消息）
    this._pendingMessages = []
  }

  /**
   * 获取默认 WebSocket URL
   * @returns {string} WebSocket URL
   * @private
   */
  _getDefaultUrl() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    return `${protocol}//${host}/api/v2/data-views/ws`
  }

  /**
   * 生成订阅键
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @returns {string} 订阅键
   * @private
   */
  _makeSubscriptionKey(viewCode, deviceCode) {
    return `${viewCode}:${deviceCode}`
  }

  /**
   * 获取当前连接状态
   * @returns {string} 连接状态
   */
  get state() {
    return this._state
  }

  /**
   * 检查是否已连接
   * @returns {boolean} 是否已连接
   */
  get isConnected() {
    return this._state === ConnectionState.CONNECTED
  }

  /**
   * 设置连接状态并触发回调
   * @param {string} newState - 新状态
   * @private
   */
  _setState(newState) {
    const oldState = this._state
    this._state = newState
    this._onStateChangeCallbacks.forEach((callback) => {
      try {
        callback(newState, oldState)
      } catch (error) {
        console.error('[WebSocket] 状态变更回调执行失败:', error)
      }
    })
  }

  /**
   * 连接到 WebSocket 服务器
   * @returns {Promise<void>} 连接成功时 resolve
   */
  connect() {
    return new Promise((resolve, reject) => {
      // 如果已连接，直接返回
      if (this._state === ConnectionState.CONNECTED) {
        resolve()
        return
      }

      // 如果正在连接，等待连接完成
      if (this._state === ConnectionState.CONNECTING) {
        const checkConnection = () => {
          if (this._state === ConnectionState.CONNECTED) {
            resolve()
          } else if (this._state === ConnectionState.DISCONNECTED) {
            reject(new Error('连接失败'))
          } else {
            setTimeout(checkConnection, 100)
          }
        }
        checkConnection()
        return
      }

      this._setState(ConnectionState.CONNECTING)
      console.log('[WebSocket] 正在连接:', this._url)

      try {
        this._ws = new WebSocket(this._url)

        this._ws.onopen = () => {
          console.log('[WebSocket] 连接成功')
          this._setState(ConnectionState.CONNECTED)
          this._reconnectAttempts = 0
          this._startHeartbeat()
          this._flushPendingMessages()
          this._resubscribeAll()
          resolve()
        }

        this._ws.onclose = (event) => {
          console.log('[WebSocket] 连接关闭:', event.code, event.reason)
          this._stopHeartbeat()
          this._setState(ConnectionState.DISCONNECTED)
          this._handleReconnect()
        }

        this._ws.onerror = (error) => {
          console.error('[WebSocket] 连接错误:', error)
          this._onErrorCallbacks.forEach((callback) => {
            try {
              callback(error)
            } catch (e) {
              console.error('[WebSocket] 错误回调执行失败:', e)
            }
          })
          if (this._state === ConnectionState.CONNECTING) {
            reject(error)
          }
        }

        this._ws.onmessage = (event) => {
          this._handleMessage(event.data)
        }
      } catch (error) {
        console.error('[WebSocket] 创建连接失败:', error)
        this._setState(ConnectionState.DISCONNECTED)
        reject(error)
      }
    })
  }

  /**
   * 断开 WebSocket 连接
   */
  disconnect() {
    console.log('[WebSocket] 断开连接')

    // 停止重连
    this._clearReconnectTimer()

    // 停止心跳
    this._stopHeartbeat()

    // 关闭连接
    if (this._ws) {
      this._ws.onclose = null // 防止触发重连
      this._ws.close()
      this._ws = null
    }

    this._setState(ConnectionState.DISCONNECTED)
    this._reconnectAttempts = 0
  }

  /**
   * 订阅数据更新
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @param {Function} callback - 数据更新回调函数
   * @returns {Function} 取消订阅函数
   */
  subscribe(viewCode, deviceCode, callback) {
    if (!viewCode || !deviceCode) {
      console.error('[WebSocket] 订阅失败: viewCode 和 deviceCode 不能为空')
      return () => {}
    }

    const key = this._makeSubscriptionKey(viewCode, deviceCode)

    // 添加回调到订阅列表
    if (!this._subscriptions.has(key)) {
      this._subscriptions.set(key, [])
    }
    this._subscriptions.get(key).push(callback)

    // 发送订阅消息
    this._sendSubscribe(viewCode, deviceCode)

    console.log('[WebSocket] 订阅:', viewCode, deviceCode)

    // 返回取消订阅函数
    return () => {
      this.unsubscribe(viewCode, deviceCode, callback)
    }
  }

  /**
   * 取消订阅数据更新
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @param {Function} [callback] - 要移除的回调函数，不传则移除所有回调
   */
  unsubscribe(viewCode, deviceCode, callback = null) {
    const key = this._makeSubscriptionKey(viewCode, deviceCode)

    if (!this._subscriptions.has(key)) {
      return
    }

    if (callback) {
      // 移除特定回调
      const callbacks = this._subscriptions.get(key)
      const index = callbacks.indexOf(callback)
      if (index > -1) {
        callbacks.splice(index, 1)
      }

      // 如果没有回调了，发送取消订阅消息
      if (callbacks.length === 0) {
        this._subscriptions.delete(key)
        this._sendUnsubscribe(viewCode, deviceCode)
      }
    } else {
      // 移除所有回调
      this._subscriptions.delete(key)
      this._sendUnsubscribe(viewCode, deviceCode)
    }

    console.log('[WebSocket] 取消订阅:', viewCode, deviceCode)
  }

  /**
   * 注册消息处理回调
   * @param {Function} callback - 消息处理回调函数
   * @returns {Function} 取消注册函数
   */
  onMessage(callback) {
    this._onMessageCallbacks.push(callback)
    return () => {
      const index = this._onMessageCallbacks.indexOf(callback)
      if (index > -1) {
        this._onMessageCallbacks.splice(index, 1)
      }
    }
  }

  /**
   * 注册状态变更回调
   * @param {Function} callback - 状态变更回调函数 (newState, oldState) => void
   * @returns {Function} 取消注册函数
   */
  onStateChange(callback) {
    this._onStateChangeCallbacks.push(callback)
    return () => {
      const index = this._onStateChangeCallbacks.indexOf(callback)
      if (index > -1) {
        this._onStateChangeCallbacks.splice(index, 1)
      }
    }
  }

  /**
   * 注册错误回调
   * @param {Function} callback - 错误回调函数
   * @returns {Function} 取消注册函数
   */
  onError(callback) {
    this._onErrorCallbacks.push(callback)
    return () => {
      const index = this._onErrorCallbacks.indexOf(callback)
      if (index > -1) {
        this._onErrorCallbacks.splice(index, 1)
      }
    }
  }

  /**
   * 发送消息
   * @param {Object} message - 消息对象
   * @private
   */
  _send(message) {
    const messageStr = JSON.stringify(message)

    if (this._state === ConnectionState.CONNECTED && this._ws) {
      this._ws.send(messageStr)
    } else {
      // 连接未建立，加入待发送队列
      this._pendingMessages.push(messageStr)
    }
  }

  /**
   * 发送订阅消息
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @private
   */
  _sendSubscribe(viewCode, deviceCode) {
    this._send({
      action: 'subscribe',
      view_code: viewCode,
      device_code: deviceCode,
    })
  }

  /**
   * 发送取消订阅消息
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @private
   */
  _sendUnsubscribe(viewCode, deviceCode) {
    this._send({
      action: 'unsubscribe',
      view_code: viewCode,
      device_code: deviceCode,
    })
  }

  /**
   * 发送心跳消息
   * @private
   */
  _sendPing() {
    this._send({ action: 'ping' })
  }

  /**
   * 处理接收到的消息
   * @param {string} data - 消息数据
   * @private
   */
  _handleMessage(data) {
    try {
      const message = JSON.parse(data)

      // 触发通用消息回调
      this._onMessageCallbacks.forEach((callback) => {
        try {
          callback(message)
        } catch (error) {
          console.error('[WebSocket] 消息回调执行失败:', error)
        }
      })

      // 处理不同类型的消息
      if (message.type === 'data_update') {
        // 数据更新消息
        this._handleDataUpdate(message)
      } else if (message.status === 'pong') {
        // 心跳响应
        this._handlePong()
      } else if (message.status === 'subscribed') {
        // 订阅成功
        console.log('[WebSocket] 订阅成功:', message.view_code, message.device_code)
      } else if (message.status === 'unsubscribed') {
        // 取消订阅成功
        console.log('[WebSocket] 取消订阅成功:', message.view_code, message.device_code)
      } else if (message.status === 'error') {
        // 错误消息
        console.error('[WebSocket] 服务器错误:', message.message)
        this._onErrorCallbacks.forEach((callback) => {
          try {
            callback(new Error(message.message))
          } catch (e) {
            console.error('[WebSocket] 错误回调执行失败:', e)
          }
        })
      }
    } catch (error) {
      console.error('[WebSocket] 消息解析失败:', error, data)
    }
  }

  /**
   * 处理数据更新消息
   * @param {Object} message - 数据更新消息
   * @private
   */
  _handleDataUpdate(message) {
    const { view_code, device_code, data, timestamp } = message
    const key = this._makeSubscriptionKey(view_code, device_code)

    const callbacks = this._subscriptions.get(key)
    if (callbacks && callbacks.length > 0) {
      callbacks.forEach((callback) => {
        try {
          callback({
            viewCode: view_code,
            deviceCode: device_code,
            data,
            timestamp,
          })
        } catch (error) {
          console.error('[WebSocket] 数据更新回调执行失败:', error)
        }
      })
    }
  }

  /**
   * 处理心跳响应
   * @private
   */
  _handlePong() {
    // 清除心跳超时定时器
    if (this._heartbeatTimeoutTimer) {
      clearTimeout(this._heartbeatTimeoutTimer)
      this._heartbeatTimeoutTimer = null
    }
  }

  /**
   * 启动心跳机制
   * @private
   */
  _startHeartbeat() {
    this._stopHeartbeat()

    this._heartbeatTimer = setInterval(() => {
      if (this._state === ConnectionState.CONNECTED) {
        this._sendPing()

        // 设置心跳超时定时器
        this._heartbeatTimeoutTimer = setTimeout(() => {
          console.warn('[WebSocket] 心跳超时，重新连接')
          this._ws?.close()
        }, this._heartbeatTimeout)
      }
    }, this._heartbeatInterval)
  }

  /**
   * 停止心跳机制
   * @private
   */
  _stopHeartbeat() {
    if (this._heartbeatTimer) {
      clearInterval(this._heartbeatTimer)
      this._heartbeatTimer = null
    }
    if (this._heartbeatTimeoutTimer) {
      clearTimeout(this._heartbeatTimeoutTimer)
      this._heartbeatTimeoutTimer = null
    }
  }

  /**
   * 处理重连逻辑
   * @private
   */
  _handleReconnect() {
    // 如果已经在重连或已达到最大重连次数，不再重连
    if (this._reconnectTimer) {
      return
    }

    if (this._reconnectAttempts >= this._maxReconnectAttempts) {
      console.error('[WebSocket] 达到最大重连次数，停止重连')
      return
    }

    // 如果没有订阅，不需要重连
    if (this._subscriptions.size === 0) {
      console.log('[WebSocket] 没有活跃订阅，不进行重连')
      return
    }

    this._reconnectAttempts++
    this._setState(ConnectionState.RECONNECTING)

    const delay = this._reconnectInterval * Math.min(this._reconnectAttempts, 5)
    console.log(`[WebSocket] ${delay}ms 后进行第 ${this._reconnectAttempts} 次重连`)

    this._reconnectTimer = setTimeout(() => {
      this._reconnectTimer = null
      this.connect().catch((error) => {
        console.error('[WebSocket] 重连失败:', error)
      })
    }, delay)
  }

  /**
   * 清除重连定时器
   * @private
   */
  _clearReconnectTimer() {
    if (this._reconnectTimer) {
      clearTimeout(this._reconnectTimer)
      this._reconnectTimer = null
    }
  }

  /**
   * 发送待发送队列中的消息
   * @private
   */
  _flushPendingMessages() {
    while (this._pendingMessages.length > 0) {
      const message = this._pendingMessages.shift()
      if (this._ws && this._state === ConnectionState.CONNECTED) {
        this._ws.send(message)
      }
    }
  }

  /**
   * 重新订阅所有已订阅的视图/设备
   * @private
   */
  _resubscribeAll() {
    for (const key of this._subscriptions.keys()) {
      const [viewCode, deviceCode] = key.split(':')
      this._sendSubscribe(viewCode, deviceCode)
    }
  }

  /**
   * 获取当前所有订阅
   * @returns {Array<{viewCode: string, deviceCode: string}>} 订阅列表
   */
  getSubscriptions() {
    const subscriptions = []
    for (const key of this._subscriptions.keys()) {
      const [viewCode, deviceCode] = key.split(':')
      subscriptions.push({ viewCode, deviceCode })
    }
    return subscriptions
  }

  /**
   * 清除所有订阅
   */
  clearSubscriptions() {
    for (const key of this._subscriptions.keys()) {
      const [viewCode, deviceCode] = key.split(':')
      this._sendUnsubscribe(viewCode, deviceCode)
    }
    this._subscriptions.clear()
  }
}

/**
 * 全局单例实例
 */
export const websocketClient = new WebSocketClient()

/**
 * 导出默认对象
 */
export default websocketClient
