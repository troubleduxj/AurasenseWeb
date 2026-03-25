/**
 * API URL 工具
 * 根据环境变量动态生成正确的 API URL
 */

// 获取 API 基础 URL
export function getApiBaseURL() {
  const useProxy = 
    import.meta.env.VITE_USE_PROXY === 'true' || 
    import.meta.env.VITE_USE_PROXY === true;
  
  if (useProxy) {
    return '/api';
  }
  
  // 不使用代理时，使用完整的后端地址
  return import.meta.env.VITE_BASE_API || 'http://localhost:8001/api';
}

// 获取 API v2 基础 URL
export function getApiV2BaseURL() {
  return `${getApiBaseURL()}/v2`;
}

// 生成完整的 API URL
export function getApiUrl(path) {
  const baseURL = getApiBaseURL();
  // 移除路径开头的斜杠避免双斜杠
  const cleanPath = path.startsWith('/') ? path.slice(1) : path;
  return `${baseURL}/${cleanPath}`;
}

// 生成完整的 API v2 URL
export function getApiV2Url(path) {
  const baseURL = getApiV2BaseURL();
  // 移除路径开头的斜杠避免双斜杠
  const cleanPath = path.startsWith('/') ? path.slice(1) : path;
  return `${baseURL}/${cleanPath}`;
}

export default {
  getApiBaseURL,
  getApiV2BaseURL,
  getApiUrl,
  getApiV2Url,
};