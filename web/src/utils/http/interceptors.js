import { getToken } from "@/utils";
import { resolveResError } from "./helpers";
import { useUserStore } from "@/store";

export function reqResolve(config) {
  // 处理不需要token的请求
  if (config.noNeedToken) {
    return config;
  }

  const token = getToken();
  if (token) {
    config.headers.token = config.headers.token || token;
  }

  return config;
}

export function reqReject(error) {
  return Promise.reject(error);
}

export function resResolve(response) {
  const { data, status, statusText } = response;
  if (data?.code !== 200) {
    const code = data?.code ?? status;
    /** 根据code处理对应的操作，并返回处理后的message */
    // 优先使用 data.message，其次 data.msg，最后使用 statusText
    const backendMessage = data?.message || data?.msg || statusText;
    const message = resolveResError(code, backendMessage);
    window.$message?.error(message, { keepAliveOnHover: true });
    return Promise.reject({ code, message, error: data || response });
  }
  return Promise.resolve(data);
}

export async function resReject(error) {
  if (!error || !error.response) {
    const code = error?.code;
    /** 根据code处理对应的操作，并返回处理后的message */
    const message = resolveResError(code, error.message);
    window.$message?.error(message);
    return Promise.reject({ code, message, error });
  }
  const { data, status } = error.response;

  if (data?.code === 401) {
    try {
      const userStore = useUserStore();
      userStore.logout();
    } catch (error) {
      console.log("resReject error", error);
      return;
    }
  }
  // 后端返回的response数据
  const code = data?.code ?? status;
  // 优先使用 data.message，其次 data.msg，最后使用 error.message
  const backendMessage = data?.message || data?.msg || error.message;
  const message = resolveResError(code, backendMessage);
  
  // 只在非404/400错误时自动显示消息，让组件自己处理这些错误
  if (code !== 404 && code !== 400) {
    window.$message?.error(message, { keepAliveOnHover: true });
  }
  
  return Promise.reject({
    code,
    message,
    error: error.response?.data || error.response,
  });
}
