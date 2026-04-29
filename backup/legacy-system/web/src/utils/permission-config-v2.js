/**
 * API权限重构项目 - 权限配置核心工具 v2
 * 统一的权限配置管理，支持API v2规范
 *
 * 功能特性：
 * 1. 统一的权限标识格式：HTTP方法 /api/v2/资源路径
 * 2. 页面路径到权限资源的自动映射
 * 3. 新旧权限格式的兼容性支持
 * 4. 权限验证和批量操作
 * 5. 开发工具支持
 */

// API v2权限配置映射 - 遵循RESTful规范
export const PERMISSION_CONFIG_V2 = {
  // 系统管理模块
  users: {
    read: "GET /api/v2/users",
    create: "POST /api/v2/users",
    update: "PUT /api/v2/users/{id}",
    delete: "DELETE /api/v2/users/{id}",
    "reset-password": "POST /api/v2/users/{id}/actions/reset-password",
    permissions: "GET /api/v2/users/{id}/permissions",
    batch: "POST /api/v2/users/batch",
  },

  roles: {
    read: "GET /api/v2/roles",
    create: "POST /api/v2/roles",
    update: "PUT /api/v2/roles/{id}",
    delete: "DELETE /api/v2/roles/{id}",
    permissions: "GET /api/v2/roles/{id}/permissions",
    "assign-permissions": "PUT /api/v2/roles/{id}/permissions",
    users: "GET /api/v2/roles/{id}/users",
  },

  menus: {
    read: "GET /api/v2/menus",
    create: "POST /api/v2/menus",
    update: "PUT /api/v2/menus/{id}",
    delete: "DELETE /api/v2/menus/{id}",
    tree: "GET /api/v2/menus/tree",
  },

  departments: {
    read: "GET /api/v2/departments",
    create: "POST /api/v2/departments",
    update: "PUT /api/v2/departments/{id}",
    delete: "DELETE /api/v2/departments/{id}",
    tree: "GET /api/v2/departments/tree",
  },

  // 设备管理模块
  devices: {
    read: "GET /api/v2/devices",
    create: "POST /api/v2/devices",
    update: "PUT /api/v2/devices/{id}",
    delete: "DELETE /api/v2/devices/{id}",
    batch: "POST /api/v2/devices/batch",
    search: "GET /api/v2/devices/search",
    data: "GET /api/v2/devices/{id}/data",
    status: "GET /api/v2/devices/{id}/status",
    statistics: "GET /api/v2/devices/statistics",
  },

  "device-types": {
    read: "GET /api/v2/devices/types",
    create: "POST /api/v2/devices/types",
    update: "PUT /api/v2/devices/types/{id}",
    delete: "DELETE /api/v2/devices/types/{id}",
  },

  "device-maintenance": {
    read: "GET /api/v2/devices/{id}/maintenance",
    create: "POST /api/v2/devices/{id}/maintenance",
    update: "PUT /api/v2/devices/maintenance/{id}",
    delete: "DELETE /api/v2/devices/maintenance/{id}",
    schedule: "GET /api/v2/devices/maintenance/schedule",
  },

  "device-processes": {
    read: "GET /api/v2/devices/{id}/processes",
    create: "POST /api/v2/devices/{id}/processes",
    update: "PUT /api/v2/devices/processes/{id}",
    delete: "DELETE /api/v2/devices/processes/{id}",
    execute: "POST /api/v2/devices/processes/{id}/execute",
  },

  // 报警管理模块
  alarms: {
    read: "GET /api/v2/alarms",
    update: "PUT /api/v2/alarms/{id}",
    handle: "PUT /api/v2/alarms/{id}/handle",
    "batch-handle": "PUT /api/v2/alarms/batch-handle",
    acknowledge: "POST /api/v2/alarms/{id}/acknowledge",
    statistics: "GET /api/v2/alarms/statistics",
  },

  // 统计分析模块
  statistics: {
    read: "GET /api/v2/devices/statistics",
    "online-rate": "GET /api/v2/devices/statistics/online-rate",
    "weld-records": "GET /api/v2/devices/statistics/use-record/list",
    "weld-time": "GET /api/v2/devices/statistics/weld-time",
    "welding-reports": "GET /api/v2/devices/statistics/daily-report/detail",
    dashboard: "GET /api/v2/statistics/dashboard",
    "custom-report": "POST /api/v2/statistics/custom-report",
  },

  // 统计分析具体资源配置
  online_rate_statistics: {
    read: "GET /api/v2/devices/statistics",
    export: "GET /api/v2/devices/statistics",
  },

  weld_record: {
    read: "GET /api/v2/devices/statistics",
    export: "GET /api/v2/devices/statistics",
  },

  weld_time: {
    read: "GET /api/v2/devices/statistics",
    export: "GET /api/v2/devices/statistics",
  },

  welding_report: {
    read: "GET /api/v2/devices/statistics",
    export: "GET /api/v2/devices/statistics",
  },

  // 系统参数配置
  system_param: {
    read: "GET /api/v2/system-params",
    create: "POST /api/v2/system-params",
    update: "PUT /api/v2/system-params/{id}",
    delete: "DELETE /api/v2/system-params/{id}",
  },

  // 字典类型配置
  dict_type: {
    read: "GET /api/v2/dict-types",
    create: "POST /api/v2/dict-types",
    update: "PUT /api/v2/dict-types/{id}",
    delete: "DELETE /api/v2/dict-types/{id}",
  },

  // 字典数据配置
  dict_data: {
    read: "GET /api/v2/dict-data",
    create: "POST /api/v2/dict-data",
    update: "PUT /api/v2/dict-data/{id}",
    delete: "DELETE /api/v2/dict-data/{id}",
  },

  // API管理配置
  api: {
    read: "GET /api/v2/system/apis",
    create: "POST /api/v2/system/apis",
    update: "PUT /api/v2/system/apis/{id}",
    delete: "DELETE /api/v2/system/apis/{id}",
  },

  "api-groups": {
    read: "GET /api/v2/api-groups",
    create: "POST /api/v2/api-groups",
    update: "PUT /api/v2/api-groups/{id}",
    delete: "DELETE /api/v2/api-groups/{id}",
    "move-apis": "POST /api/v2/api-groups/{id}/apis",
    all: "GET /api/v2/api-groups/all",
  },

  // 仪表板模块
  dashboard: {
    overview: "GET /api/v2/dashboard/overview",
    "device-stats": "GET /api/v2/dashboard/device-stats",
    "alarm-stats": "GET /api/v2/dashboard/alarm-stats",
    widgets: "GET /api/v2/dashboard/widgets",
    "create-widget": "POST /api/v2/dashboard/widgets",
    "update-widget": "PUT /api/v2/dashboard/widgets/{id}",
  },
};

// 页面路径到权限资源的映射 - 支持v2页面结构
export const PAGE_PERMISSION_MAP_V2 = {
  // 系统管理模块
  "/system/user": "users",
  "/system/role": "roles",
  "/system/menu": "menus",
  "/system/dept": "departments",
  "/system/param": "system_param",
  "/system/dict": "dict_type",
  "/system/dict/data": "dict_data",
  "/system/api/groups": "api-groups",

  // 设备管理页面
  "/device/baseinfo": "devices",
  "/device/type": "device-types",
  "/device-maintenance/repair-records": "device-maintenance",
  "/process/process-card": "device-processes",
  "/device-monitor": "devices",

  // 报警管理页面
  "/alarm/alarm-info": "alarms",

  // 统计分析页面
  "/statistics/online-rate": "statistics",
  "/statistics/weld-record": "statistics",
  "/statistics/weld-time": "statistics",
  "/statistics/welding-report": "statistics",

  // 仪表板页面
  "/dashboard": "dashboard",
};

export const PERMISSION_MIGRATION_MAP_V2 = {
  "api:batch_delete": "DELETE /api/v2/apis/batch",
  "api_group:batch_delete": "DELETE /api/v2/api-groups/batch",
  "dict_type:batch_delete": "DELETE /api/v2/dict-types/batch",
  "dict_data:batch_delete": "DELETE /api/v2/dict-data/batch",
  "system_param:batch_delete": "DELETE /api/v2/system-params/batch",
  "dept:batch_delete": "DELETE /api/v2/departments/batch",
  "department:batch_delete": "DELETE /api/v2/departments/batch",
  "user:batch_delete": "DELETE /api/v2/users/batch",
  "role:batch_delete": "DELETE /api/v2/roles/batch",
  "menu:batch_delete": "DELETE /api/v2/menus/batch",
  "GET /api/v2/dict/types": "GET /api/v2/dict-types",
  "POST /api/v2/dict/types": "POST /api/v2/dict-types",
  "PUT /api/v2/dict/types/{id}": "PUT /api/v2/dict-types/{id}",
  "DELETE /api/v2/dict/types/{id}": "DELETE /api/v2/dict-types/{id}",
  "GET /api/v2/dict/data": "GET /api/v2/dict-data",
  "POST /api/v2/dict/data": "POST /api/v2/dict-data",
  "PUT /api/v2/dict/data/{id}": "PUT /api/v2/dict-data/{id}",
  "DELETE /api/v2/dict/data/{id}": "DELETE /api/v2/dict-data/{id}",
};

/**
 * 权限配置管理器类
 * 提供统一的权限配置管理接口
 */
export class PermissionConfigManager {
  constructor() {
    this.config = PERMISSION_CONFIG_V2;
    this.pageMap = PAGE_PERMISSION_MAP_V2;
    this.migrationMap = PERMISSION_MIGRATION_MAP_V2;
  }

  /**
   * 获取权限标识
   * @param {string} resource - 资源名称 (如: 'users', 'devices')
   * @param {string} action - 操作类型 (如: 'read', 'create', 'update', 'delete')
   * @returns {string|null} 权限标识
   */
  getPermission(resource, action) {
    return this.config[resource]?.[action] || null;
  }

  /**
   * 批量获取资源的所有权限
   * @param {string} resource - 资源名称
   * @returns {Object} 权限映射对象
   */
  getResourcePermissions(resource) {
    return this.config[resource] || {};
  }

  /**
   * 根据页面路径获取对应的权限资源
   * @param {string} pagePath - 页面路径
   * @returns {string|null} 权限资源名称
   */
  getResourceByPage(pagePath) {
    return this.pageMap[pagePath] || null;
  }

  /**
   * 根据页面路径和操作获取权限标识
   * @param {string} pagePath - 页面路径
   * @param {string} action - 操作类型
   * @returns {string|null} 权限标识
   */
  getPermissionByPage(pagePath, action) {
    const resource = this.getResourceByPage(pagePath);
    return resource ? this.getPermission(resource, action) : null;
  }

  /**
   * 权限验证
   * @param {string[]} userPermissions - 用户权限列表
   * @param {string|string[]} requiredPermission - 需要的权限
   * @param {string} mode - 验证模式: 'any' | 'all'
   * @returns {boolean} 是否有权限
   */
  hasPermission(userPermissions, requiredPermission, mode = "any") {
    if (!Array.isArray(userPermissions)) {
      return false;
    }

    if (typeof requiredPermission === "string") {
      return userPermissions.includes(requiredPermission);
    }

    if (Array.isArray(requiredPermission)) {
      if (mode === "all") {
        return requiredPermission.every((perm) =>
          userPermissions.includes(perm)
        );
      } else {
        return requiredPermission.some((perm) =>
          userPermissions.includes(perm)
        );
      }
    }

    return false;
  }

  /**
   * 迁移旧权限标识到新权限标识
   * @param {string} oldPermission - 旧的权限标识
   * @returns {string} 新的权限标识
   */
  migratePermission(oldPermission) {
    return this.migrationMap[oldPermission] || oldPermission;
  }

  /**
   * 批量迁移权限标识
   * @param {string[]} oldPermissions - 旧的权限标识数组
   * @returns {string[]} 新的权限标识数组
   */
  migratePermissions(oldPermissions) {
    return oldPermissions.map((permission) =>
      this.migratePermission(permission)
    );
  }

  /**
   * 检查权限是否需要迁移
   * @param {string} permission - 权限标识
   * @returns {boolean} 是否需要迁移
   */
  needsMigration(permission) {
    return !!this.migrationMap[permission];
  }

  /**
   * 验证权限格式是否正确
   * @param {string} permission - 权限标识
   * @returns {boolean} 是否为有效格式
   */
  isValidPermissionFormat(permission) {
    // v2权限格式: HTTP方法 /api/v2/资源路径
    const v2Pattern = /^(GET|POST|PUT|DELETE|PATCH)\s+\/api\/v2\/[\w/{}-]+$/;
    return v2Pattern.test(permission);
  }

  /**
   * 获取所有权限列表
   * @returns {string[]} 权限标识列表
   */
  getAllPermissions() {
    const permissions = [];
    Object.values(this.config).forEach((resourceConfig) => {
      Object.values(resourceConfig).forEach((permission) => {
        if (permission && !permissions.includes(permission)) {
          permissions.push(permission);
        }
      });
    });
    return permissions;
  }

  /**
   * 按模块分组获取权限
   * @returns {Object} 按模块分组的权限
   */
  getPermissionsByModule() {
    return {
      system: {
        users: this.config.users,
        roles: this.config.roles,
        menus: this.config.menus,
        departments: this.config.departments,
      },
      device: {
        devices: this.config.devices,
        "device-types": this.config["device-types"],
        "device-maintenance": this.config["device-maintenance"],
        "device-processes": this.config["device-processes"],
      },
      monitoring: {
        alarms: this.config.alarms,
        statistics: this.config.statistics,
        dashboard: this.config.dashboard,
      },
    };
  }

  /**
   * 兼容性检查 - 检查新旧权限格式的兼容性
   * @param {string[]} permissions - 权限列表
   * @returns {Object} 兼容性检查结果
   */
  checkCompatibility(permissions) {
    const result = {
      valid: [],
      invalid: [],
      needsMigration: [],
      migrated: [],
    };

    permissions.forEach((permission) => {
      if (this.isValidPermissionFormat(permission)) {
        result.valid.push(permission);

        if (this.needsMigration(permission)) {
          result.needsMigration.push(permission);
          result.migrated.push(this.migratePermission(permission));
        }
      } else {
        result.invalid.push(permission);
      }
    });

    return result;
  }
}

// 创建全局实例
export const permissionManager = new PermissionConfigManager();

// 便捷函数导出
export const getPermission = (resource, action) =>
  permissionManager.getPermission(resource, action);
export const getResourcePermissions = (resource) =>
  permissionManager.getResourcePermissions(resource);
export const getPermissionByPage = (pagePath, action) =>
  permissionManager.getPermissionByPage(pagePath, action);
export const getResourceByPage = (pagePath) =>
  permissionManager.getResourceByPage(pagePath);
export const migratePermission = (oldPermission) =>
  permissionManager.migratePermission(oldPermission);
export const migratePermissions = (oldPermissions) =>
  permissionManager.migratePermissions(oldPermissions);
export const hasPermission = (userPermissions, requiredPermission, mode) =>
  permissionManager.hasPermission(userPermissions, requiredPermission, mode);
export const isValidPermissionFormat = (permission) =>
  permissionManager.isValidPermissionFormat(permission);
export const needsMigration = (permission) =>
  permissionManager.needsMigration(permission);
export const getAllPermissions = () => permissionManager.getAllPermissions();
export const getPermissionsByModule = () =>
  permissionManager.getPermissionsByModule();
export const checkCompatibility = (permissions) =>
  permissionManager.checkCompatibility(permissions);

export default permissionManager;
