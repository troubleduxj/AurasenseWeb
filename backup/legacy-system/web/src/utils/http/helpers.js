import { useUserStore } from "@/store";

export function addBaseParams(params) {
  if (!params.userId) {
    params.userId = useUserStore().userId;
  }
}

export function resolveResError(code, message) {
  // 如果后端已经返回了详细的错误消息，直接使用
  if (message && message.trim() !== '') {
    return message;
  }
  
  // 否则使用默认消息
  switch (code) {
    case 400:
      return "请求参数错误";
    case 401:
      return "登录已过期";
    case 403:
      return "没有权限";
    case 404:
      return "资源或接口不存在";
    case 500:
      return "服务器异常";
    default:
      return `【${code}】: 未知异常!`;
  }
}
