<template>
  <CommonPage title="服务配置管理" show-footer>
    <n-card :bordered="false" class="config-card">
      <n-tabs type="line" animated v-model:value="activeTab">
        <!-- TDengine配置 -->
        <n-tab-pane name="tdengine" tab="TDengine配置">
          <n-form
            ref="tdengineFormRef"
            :model="tdengineForm"
            :rules="tdengineRules"
            label-placement="left"
            label-width="120px"
            class="config-form"
          >
            <n-divider title-placement="left">连接信息</n-divider>
            
            <n-form-item label="主机地址" path="tdengine_host">
              <n-input
                v-model:value="tdengineForm.tdengine_host"
                placeholder="请输入TDengine主机地址"
                clearable
              />
            </n-form-item>
            
            <n-form-item label="端口" path="tdengine_port">
              <n-input-number
                v-model:value="tdengineForm.tdengine_port"
                placeholder="请输入端口"
                :min="1"
                :max="65535"
                style="width: 100%"
              />
            </n-form-item>
            
            <n-form-item label="用户名" path="tdengine_user">
              <n-input
                v-model:value="tdengineForm.tdengine_user"
                placeholder="请输入用户名"
                clearable
              />
            </n-form-item>
            
            <n-form-item label="密码" path="tdengine_password">
              <n-input
                v-model:value="tdengineForm.tdengine_password"
                type="password"
                placeholder="请输入密码（留空则不修改）"
                show-password-on="click"
                clearable
              />
              <template #feedback v-if="config.tdengine_password_set">
                <n-text type="info">已设置密码，留空则保持原密码</n-text>
              </template>
            </n-form-item>
            
            <n-form-item label="数据库名" path="tdengine_database">
              <n-input
                v-model:value="tdengineForm.tdengine_database"
                placeholder="请输入数据库名"
                clearable
              />
            </n-form-item>

            <n-divider />
            
            <n-space>
              <n-button type="primary" @click="handleTestConnection('tdengine')" :loading="testing.tdengine">
                <template #icon>
                  <TheIcon icon="material-symbols:flash-on" />
                </template>
                测试连接
              </n-button>
              <n-button type="success" @click="handleSaveConfig" :loading="saving">
                <template #icon>
                  <TheIcon icon="material-symbols:save" />
                </template>
                保存配置
              </n-button>
            </n-space>
          </n-form>
        </n-tab-pane>

        <!-- Redis配置 -->
        <n-tab-pane name="redis" tab="Redis配置">
          <n-form
            ref="redisFormRef"
            :model="redisForm"
            :rules="redisRules"
            label-placement="left"
            label-width="120px"
            class="config-form"
          >
            <n-divider title-placement="left">连接信息</n-divider>
            
            <n-form-item label="主机地址" path="redis_host">
              <n-input
                v-model:value="redisForm.redis_host"
                placeholder="请输入Redis主机地址"
                clearable
              />
            </n-form-item>
            
            <n-form-item label="端口" path="redis_port">
              <n-input-number
                v-model:value="redisForm.redis_port"
                placeholder="请输入端口"
                :min="1"
                :max="65535"
                style="width: 100%"
              />
            </n-form-item>
            
            <n-form-item label="密码" path="redis_password">
              <n-input
                v-model:value="redisForm.redis_password"
                type="password"
                placeholder="请输入密码（留空则不修改）"
                show-password-on="click"
                clearable
              />
              <template #feedback v-if="config.redis_password_set">
                <n-text type="info">已设置密码，留空则保持原密码</n-text>
              </template>
            </n-form-item>
            
            <n-form-item label="数据库号" path="redis_db">
              <n-input-number
                v-model:value="redisForm.redis_db"
                placeholder="请输入数据库号"
                :min="0"
                :max="15"
                style="width: 100%"
              />
            </n-form-item>

            <n-divider />
            
            <n-space>
              <n-button type="primary" @click="handleTestConnection('redis')" :loading="testing.redis">
                <template #icon>
                  <TheIcon icon="material-symbols:flash-on" />
                </template>
                测试连接
              </n-button>
              <n-button type="success" @click="handleSaveConfig" :loading="saving">
                <template #icon>
                  <TheIcon icon="material-symbols:save" />
                </template>
                保存配置
              </n-button>
            </n-space>
          </n-form>
        </n-tab-pane>

        <!-- Celery配置 -->
        <n-tab-pane name="celery" tab="Celery配置">
          <n-form
            ref="celeryFormRef"
            :model="celeryForm"
            label-placement="left"
            label-width="150px"
            class="config-form"
          >
            <n-divider title-placement="left">Broker配置</n-divider>
            
            <n-form-item label="Broker URL" path="celery_broker_url">
              <n-input
                v-model:value="celeryForm.celery_broker_url"
                placeholder="例如: redis://localhost:6379/0"
                clearable
              />
            </n-form-item>
            
            <n-form-item label="Result Backend" path="celery_result_backend">
              <n-input
                v-model:value="celeryForm.celery_result_backend"
                placeholder="例如: redis://localhost:6379/1"
                clearable
              />
            </n-form-item>

            <n-divider />
            
            <n-space>
              <n-button type="success" @click="handleSaveConfig" :loading="saving">
                <template #icon>
                  <TheIcon icon="material-symbols:save" />
                </template>
                保存配置
              </n-button>
            </n-space>
          </n-form>
        </n-tab-pane>
      </n-tabs>
    </n-card>

    <!-- 重启提示对话框 -->
    <n-modal
      v-model:show="showRestartModal"
      preset="dialog"
      title="配置已更新"
      content="配置已保存到配置文件。部分配置（如数据库连接）需要重启后端服务才能生效。是否立即重启？"
      positive-text="重启服务"
      negative-text="稍后手动重启"
      @positive-click="handleRestart"
      @negative-click="showRestartModal = false"
    />
  </CommonPage>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useMessage, useDialog } from 'naive-ui'
import CommonPage from '@/components/common/CommonPage.vue'
import TheIcon from '@/components/common/TheIcon.vue'
import { serviceConfigApi } from '@/api/v2/service-config'

const message = useMessage()
const dialog = useDialog()

// 当前激活的Tab
const activeTab = ref('tdengine')

// 表单引用
const tdengineFormRef = ref(null)
const redisFormRef = ref(null)
const celeryFormRef = ref(null)

// 原始配置数据
const config = ref({
  tdengine_password_set: false,
  redis_password_set: false
})

// TDengine表单
const tdengineForm = reactive({
  tdengine_host: 'localhost',
  tdengine_port: 6041,
  tdengine_user: 'root',
  tdengine_password: '',
  tdengine_database: 'test_db'
})

// Redis表单
const redisForm = reactive({
  redis_host: 'localhost',
  redis_port: 6379,
  redis_password: '',
  redis_db: 0
})

// Celery表单
const celeryForm = reactive({
  celery_broker_url: 'redis://localhost:6379/0',
  celery_result_backend: 'redis://localhost:6379/1'
})

// 表单验证规则
const tdengineRules = {
  tdengine_host: { required: true, message: '请输入主机地址', trigger: 'blur' },
  tdengine_port: { required: true, type: 'number', message: '请输入端口', trigger: 'blur' },
  tdengine_user: { required: true, message: '请输入用户名', trigger: 'blur' },
  tdengine_database: { required: true, message: '请输入数据库名', trigger: 'blur' }
}

const redisRules = {
  redis_host: { required: true, message: '请输入主机地址', trigger: 'blur' },
  redis_port: { required: true, type: 'number', message: '请输入端口', trigger: 'blur' },
  redis_db: { required: true, type: 'number', message: '请输入数据库号', trigger: 'blur' }
}

// 加载状态
const loading = ref(false)
const saving = ref(false)
const testing = reactive({
  tdengine: false,
  redis: false
})

// 重启对话框
const showRestartModal = ref(false)

// 加载配置
const loadConfig = async () => {
  loading.value = true
  try {
    const res = await serviceConfigApi.getConfig()
    if (res.success) {
      const data = res.data
      // 更新配置
      Object.assign(config.value, data)
      
      // 更新表单
      if (data.tdengine_host) tdengineForm.tdengine_host = data.tdengine_host
      if (data.tdengine_port) tdengineForm.tdengine_port = data.tdengine_port
      if (data.tdengine_user) tdengineForm.tdengine_user = data.tdengine_user
      if (data.tdengine_database) tdengineForm.tdengine_database = data.tdengine_database
      
      if (data.redis_host) redisForm.redis_host = data.redis_host
      if (data.redis_port) redisForm.redis_port = data.redis_port
      if (data.redis_db !== undefined) redisForm.redis_db = data.redis_db
      
      if (data.celery_broker_url) celeryForm.celery_broker_url = data.celery_broker_url
      if (data.celery_result_backend) celeryForm.celery_result_backend = data.celery_result_backend
    } else {
      message.error(res.message || '加载配置失败')
    }
  } catch (error) {
    message.error('加载配置失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 保存配置
const handleSaveConfig = async () => {
  // 验证当前Tab的表单
  let formRef = null
  if (activeTab.value === 'tdengine') formRef = tdengineFormRef.value
  else if (activeTab.value === 'redis') formRef = redisFormRef.value
  else if (activeTab.value === 'celery') formRef = celeryFormRef.value
  
  if (formRef) {
    try {
      await formRef.validate()
    } catch (error) {
      return
    }
  }
  
  saving.value = true
  try {
    // 构建更新数据
    const updateData = {}
    
    // 根据当前Tab添加对应配置
    if (activeTab.value === 'tdengine') {
      updateData.tdengine_host = tdengineForm.tdengine_host
      updateData.tdengine_port = tdengineForm.tdengine_port
      updateData.tdengine_user = tdengineForm.tdengine_user
      updateData.tdengine_database = tdengineForm.tdengine_database
      if (tdengineForm.tdengine_password) {
        updateData.tdengine_password = tdengineForm.tdengine_password
      }
    } else if (activeTab.value === 'redis') {
      updateData.redis_host = redisForm.redis_host
      updateData.redis_port = redisForm.redis_port
      updateData.redis_db = redisForm.redis_db
      if (redisForm.redis_password) {
        updateData.redis_password = redisForm.redis_password
      }
    } else if (activeTab.value === 'celery') {
      updateData.celery_broker_url = celeryForm.celery_broker_url
      updateData.celery_result_backend = celeryForm.celery_result_backend
    }
    
    const res = await serviceConfigApi.updateConfig(updateData)
    if (res.success) {
      message.success('配置已保存')
      
      // 清空密码字段
      if (activeTab.value === 'tdengine') {
        tdengineForm.tdengine_password = ''
      } else if (activeTab.value === 'redis') {
        redisForm.redis_password = ''
      }
      
      // 显示重启提示
      if (activeTab.value === 'tdengine' || activeTab.value === 'redis') {
        showRestartModal.value = true
      }
    } else {
      message.error(res.message || '保存失败')
    }
  } catch (error) {
    message.error('保存失败: ' + error.message)
  } finally {
    saving.value = false
  }
}

// 测试连接
const handleTestConnection = async (serviceType) => {
  testing[serviceType] = true
  try {
    let params = {}
    if (serviceType === 'tdengine') {
      params = {
        service_type: 'tdengine',
        host: tdengineForm.tdengine_host,
        port: tdengineForm.tdengine_port,
        user: tdengineForm.tdengine_user,
        password: tdengineForm.tdengine_password || undefined,
        database: tdengineForm.tdengine_database
      }
    } else if (serviceType === 'redis') {
      params = {
        service_type: 'redis',
        host: redisForm.redis_host,
        port: redisForm.redis_port,
        password: redisForm.redis_password || undefined
      }
    }
    
    const res = await serviceConfigApi.testConnection(params)
    if (res.success && res.data?.success) {
      message.success(res.message)
    } else {
      message.error(res.data?.message || res.message || '连接失败')
    }
  } catch (error) {
    message.error('测试连接失败: ' + error.message)
  } finally {
    testing[serviceType] = false
  }
}

// 重启服务
const handleRestart = () => {
  message.info('请手动重启后端服务以应用新配置')
  showRestartModal.value = false
}

// 页面加载
onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.config-card {
  max-width: 800px;
  margin: 0 auto;
}

.config-form {
  padding: 20px 0;
}

:deep(.n-divider__title) {
  font-weight: 600;
  color: var(--primary-color);
}
</style>
