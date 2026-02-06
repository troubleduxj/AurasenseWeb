/**
 * 页面版本管理 API
 */
import request from '@/utils/request'

const BASE_URL = '/api/v2/page-config'

/**
 * 获取版本历史列表
 * @param {number} pageId - 页面ID
 * @param {Object} params - 查询参数
 * @param {boolean} params.includeAutoSave - 是否包含自动保存版本
 * @param {number} params.limit - 每页数量
 * @param {number} params.offset - 偏移量
 */
export function getVersionList(pageId, params = {}) {
  return request({
    url: `${BASE_URL}/${pageId}/versions`,
    method: 'get',
    params: {
      include_auto_save: params.includeAutoSave || false,
      limit: params.limit || 20,
      offset: params.offset || 0
    }
  })
}

/**
 * 获取版本详情
 * @param {number} pageId - 页面ID
 * @param {number} version - 版本号
 */
export function getVersionDetail(pageId, version) {
  return request({
    url: `${BASE_URL}/${pageId}/versions/${version}`,
    method: 'get'
  })
}

/**
 * 创建新版本
 * @param {number} pageId - 页面ID
 * @param {Object} data - 版本信息
 * @param {string} data.versionTag - 版本标签
 * @param {string} data.versionName - 版本名称
 * @param {string} data.description - 版本描述
 * @param {boolean} data.isAutoSave - 是否为自动保存
 */
export function createVersion(pageId, data = {}) {
  return request({
    url: `${BASE_URL}/${pageId}/versions`,
    method: 'post',
    data: {
      version_tag: data.versionTag,
      version_name: data.versionName,
      description: data.description,
      is_auto_save: data.isAutoSave || false
    }
  })
}

/**
 * 自动保存草稿
 * @param {number} pageId - 页面ID
 * @param {Object} config - 配置数据
 */
export function autoSaveDraft(pageId, config) {
  return request({
    url: `${BASE_URL}/${pageId}/auto-save`,
    method: 'post',
    data: config
  })
}

/**
 * 获取草稿
 * @param {number} pageId - 页面ID
 */
export function getDraft(pageId) {
  return request({
    url: `${BASE_URL}/${pageId}/draft`,
    method: 'get'
  })
}

/**
 * 丢弃草稿
 * @param {number} pageId - 页面ID
 */
export function discardDraft(pageId) {
  return request({
    url: `${BASE_URL}/${pageId}/draft`,
    method: 'delete'
  })
}

/**
 * 对比两个版本
 * @param {number} pageId - 页面ID
 * @param {number} fromVersion - 源版本号
 * @param {number} toVersion - 目标版本号
 */
export function compareVersions(pageId, fromVersion, toVersion) {
  return request({
    url: `${BASE_URL}/${pageId}/versions/compare`,
    method: 'get',
    params: {
      from_version: fromVersion,
      to_version: toVersion
    }
  })
}

/**
 * 回滚到指定版本
 * @param {number} pageId - 页面ID
 * @param {Object} data - 回滚参数
 * @param {number} data.targetVersion - 目标版本号
 * @param {boolean} data.createBackup - 是否创建备份
 * @param {string} data.description - 回滚描述
 */
export function rollbackVersion(pageId, data) {
  return request({
    url: `${BASE_URL}/${pageId}/rollback`,
    method: 'post',
    data: {
      target_version: data.targetVersion,
      create_backup: data.createBackup !== false,
      description: data.description
    }
  })
}

/**
 * 删除版本
 * @param {number} pageId - 页面ID
 * @param {number} version - 版本号
 */
export function deleteVersion(pageId, version) {
  return request({
    url: `${BASE_URL}/${pageId}/versions/${version}`,
    method: 'delete'
  })
}

export default {
  getVersionList,
  getVersionDetail,
  createVersion,
  autoSaveDraft,
  getDraft,
  discardDraft,
  compareVersions,
  rollbackVersion,
  deleteVersion
}
