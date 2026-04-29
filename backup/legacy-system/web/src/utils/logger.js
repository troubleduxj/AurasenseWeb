/**
 * 前端日志工具
 * 将日志写入后端日志目录，与后端日志区分命名
 */
import { getApiV2Url } from './api-url';

class Logger {
  constructor() {
    this.logBuffer = [];
    this.maxBufferSize = 50; // 缓冲区最大条数
    this.flushInterval = 5000; // 5秒自动刷新一次
    this.apiEndpoint = getApiV2Url('/logs/frontend'); // 后端日志接口
    this.isEnabled = true;
    
    // 启动定时刷新
    this.startAutoFlush();
    
    // 页面卸载时刷新日志
    window.addEventListener('beforeunload', () => {
      this.flush(true);
    });
  }

  /**
   * 格式化日志消息
   */
  formatMessage(level, message, data) {
    const timestamp = new Date().toISOString();
    const userAgent = navigator.userAgent;
    const url = window.location.href;
    
    return {
      timestamp,
      level,
      message,
      data,
      userAgent,
      url,
      sessionId: this.getSessionId(),
    };
  }

  /**
   * 获取会话ID
   */
  getSessionId() {
    let sessionId = sessionStorage.getItem('log_session_id');
    if (!sessionId) {
      sessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      sessionStorage.setItem('log_session_id', sessionId);
    }
    return sessionId;
  }

  /**
   * 添加日志到缓冲区
   */
  addLog(level, message, data = null) {
    if (!this.isEnabled) return;

    const logEntry = this.formatMessage(level, message, data);
    
    // 同时输出到控制台
    const consoleMethod = level === 'ERROR' ? 'error' : level === 'WARN' ? 'warn' : 'log';
    console[consoleMethod](`[${level}]`, message, data || '');
    
    this.logBuffer.push(logEntry);
    
    // 如果缓冲区满了，立即刷新
    if (this.logBuffer.length >= this.maxBufferSize) {
      this.flush();
    }
  }

  /**
   * 刷新日志到服务器
   */
  async flush(isSync = false) {
    if (this.logBuffer.length === 0) return;

    const logs = [...this.logBuffer];
    this.logBuffer = [];

    try {
      if (isSync) {
        // 同步发送（页面卸载时使用）
        const blob = new Blob([JSON.stringify({ logs })], { type: 'application/json' });
        navigator.sendBeacon(this.apiEndpoint, blob);
      } else {
        // 异步发送
        await fetch(this.apiEndpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ logs }),
        });
      }
    } catch (error) {
      console.error('日志发送失败:', error);
      // 发送失败时，将日志重新加入缓冲区
      this.logBuffer.unshift(...logs);
    }
  }

  /**
   * 启动自动刷新
   */
  startAutoFlush() {
    setInterval(() => {
      this.flush();
    }, this.flushInterval);
  }

  /**
   * 日志方法
   */
  debug(message, data) {
    this.addLog('DEBUG', message, data);
  }

  info(message, data) {
    this.addLog('INFO', message, data);
  }

  warn(message, data) {
    this.addLog('WARN', message, data);
  }

  error(message, data) {
    this.addLog('ERROR', message, data);
  }

  /**
   * 启用/禁用日志
   */
  enable() {
    this.isEnabled = true;
  }

  disable() {
    this.isEnabled = false;
  }
}

// 创建全局日志实例
const logger = new Logger();

// 捕获全局错误
window.addEventListener('error', (event) => {
  logger.error('全局错误', {
    message: event.message,
    filename: event.filename,
    lineno: event.lineno,
    colno: event.colno,
    error: event.error?.stack,
  });
});

// 捕获未处理的Promise拒绝
window.addEventListener('unhandledrejection', (event) => {
  logger.error('未处理的Promise拒绝', {
    reason: event.reason,
    promise: event.promise,
  });
});

// 捕获资源加载错误
window.addEventListener('error', (event) => {
  if (event.target !== window) {
    logger.error('资源加载失败', {
      tagName: event.target.tagName,
      src: event.target.src || event.target.href,
    });
  }
}, true);

export default logger;
