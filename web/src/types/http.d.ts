import 'axios'

declare module 'axios' {
  export interface AxiosResponse<T = any, D = any> {
    data: T
    status: number
    statusText: string
    headers: any
    config: any
    request?: any
    // 扩展字段，用于兼容项目中的响应格式
    success?: boolean
    message?: string
    total?: number
    meta?: {
      total?: number
      page?: number
      pageSize?: number
      totalPages?: number
    }
    items?: T
    records?: T
  }
}
