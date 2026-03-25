const TOKEN_CODE = "access_token";

function isTokenDebugEnabled() {
  return (
    import.meta.env.MODE === "development" &&
    localStorage.getItem("AUTH_VERBOSE_LOG") === "true"
  );
}

export function getToken() {
  const token = localStorage.getItem(TOKEN_CODE);
  if (isTokenDebugEnabled()) {
    console.log("从localStorage获取token:", token);
  }
  return token;
}

export function setToken(token) {
  if (isTokenDebugEnabled()) {
    console.log("存储token到localStorage:", token);
  }
  localStorage.setItem(TOKEN_CODE, token);
}

export function removeToken() {
  localStorage.removeItem(TOKEN_CODE);
}

// export async function refreshAccessToken() {
//   const tokenItem = lStorage.getItem(TOKEN_CODE)
//   if (!tokenItem) {
//     return
//   }
//   const { time } = tokenItem
//   // token生成或者刷新后30分钟内不执行刷新
//   if (new Date().getTime() - time <= 1000 * 60 * 30) return
//   try {
//     const res = await api.refreshToken()
//     setToken(res.data.token)
//   } catch (error) {
//     console.error(error)
//   }
// }
