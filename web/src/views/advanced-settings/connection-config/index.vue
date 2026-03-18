<template>
  <div class="connection-config">
    <n-card :bordered="false" class="h-full" content-style="padding: 0;">
      <n-tabs
        type="line"
        animated
        class="h-full"
        pane-style="padding: 20px; height: 100%; overflow: auto;"
      >
        <!-- LLM Configuration -->
        <n-tab-pane name="llm" tab="LLM大模型配置信息">
          <n-grid
            :x-gap="20"
            :y-gap="20"
            cols="1 s:2 m:3 l:4"
            responsive="screen"
          >
            <n-gi
              v-for="(provider, index) in llmProviders"
              :key="provider.id"
              class="animate-card"
              :style="{ animationDelay: `${index * 0.1}s` }"
            >
              <n-card hoverable class="config-card">
                <template #header>
                  <n-space align="center">
                    <div class="icon-wrapper">
                      <the-icon :icon="provider.icon" size="28" />
                    </div>
                    <span class="card-title">{{ provider.name }}</span>
                    <n-tag
                      v-if="provider.isDefault"
                      type="success"
                      size="small"
                      round
                      >默认</n-tag
                    >
                  </n-space>
                </template>
                <template #header-extra>
                  <n-button
                    text
                    type="primary"
                    class="edit-btn"
                    @click="handleEditLLM(provider)"
                  >
                    <template #icon>
                      <the-icon icon="mdi:pencil" />
                    </template>
                  </n-button>
                </template>
                <n-descriptions
                  :column="1"
                  size="small"
                  label-placement="left"
                  class="card-desc"
                >
                  <n-descriptions-item label="状态">
                    <n-space align="center" :size="6">
                      <n-badge
                        :type="provider.isConnected ? 'success' : 'error'"
                        dot
                      />
                      <span
                        :class="
                          provider.isConnected ? 'text-success' : 'text-error'
                        "
                      >
                        {{ provider.isConnected ? "已连接" : "未连接" }}
                      </span>
                    </n-space>
                  </n-descriptions-item>
                  <n-descriptions-item label="Base URL">
                    <n-ellipsis style="max-width: 150px">
                      {{ provider.baseUrl }}
                    </n-ellipsis>
                  </n-descriptions-item>
                </n-descriptions>
                <template #action>
                  <n-space justify="end" :size="12">
                    <n-button
                      v-if="!provider.isDefault"
                      size="small"
                      secondary
                      type="primary"
                      @click="setDefaultLLM(provider.id)"
                      >设为默认</n-button
                    >
                    <n-button size="small" @click="testLLMConnection(provider)"
                      >测试连接</n-button
                    >
                  </n-space>
                </template>
              </n-card>
            </n-gi>
            <n-gi
              class="animate-card"
              :style="{ animationDelay: `${llmProviders.length * 0.1}s` }"
            >
              <n-card
                class="config-card add-card"
                hoverable
                @click="handleAddLLM"
              >
                <n-space
                  vertical
                  align="center"
                  justify="center"
                  class="h-full"
                >
                  <div class="add-icon-wrapper">
                    <the-icon icon="mdi:plus" size="40" />
                  </div>
                  <span class="add-text">添加 LLM 供应商</span>
                </n-space>
              </n-card>
            </n-gi>
          </n-grid>
        </n-tab-pane>

        <!-- Time Series Database Configuration -->
        <n-tab-pane name="tsdb" tab="时序数据库配置">
          <n-grid
            :x-gap="20"
            :y-gap="20"
            cols="1 s:2 m:3 l:4"
            responsive="screen"
          >
            <!-- TDengine Card -->
            <n-gi class="animate-card" style="animation-delay: 0s">
              <n-card hoverable class="config-card" :loading="loading">
                <template #header>
                  <n-space align="center">
                    <div class="icon-wrapper tdengine-bg">
                      <the-icon
                        icon="simple-icons:tdengine"
                        size="24"
                        color="#fff"
                      />
                    </div>
                    <span class="card-title">TDengine</span>
                  </n-space>
                </template>
                <template #header-extra>
                  <n-space align="center">
                    <n-tag 
                      :type="config.tdengine?.is_connected ? 'success' : 'warning'" 
                      size="small" 
                      round
                    >
                      {{ config.tdengine?.is_connected ? '已连接' : '未测试' }}
                    </n-tag>
                    <n-button text type="primary" class="edit-btn" @click="handleEditTDengine">
                      <template #icon><the-icon icon="mdi:pencil" /></template>
                    </n-button>
                  </n-space>
                </template>
                <n-descriptions
                  :column="1"
                  size="small"
                  label-placement="left"
                  class="card-desc"
                >
                  <n-descriptions-item label="主机">
                    {{ config.tdengine?.host || 'localhost' }}
                  </n-descriptions-item>
                  <n-descriptions-item label="端口">
                    {{ config.tdengine?.port || 6041 }}
                  </n-descriptions-item>
                  <n-descriptions-item label="数据库">
                    {{ config.tdengine?.database || 'test_db' }}
                  </n-descriptions-item>
                  <n-descriptions-item label="用户">
                    {{ config.tdengine?.user || 'root' }}
                  </n-descriptions-item>
                </n-descriptions>
                <template #action>
                  <n-space>
                    <n-button 
                      secondary 
                      type="primary" 
                      :loading="testing.tdengine"
                      @click="handleTestTDengine"
                    >
                      测试连接
                    </n-button>
                    <n-button 
                      type="info" 
                      secondary
                      @click="handleEditTDengine"
                    >
                      编辑配置
                    </n-button>
                  </n-space>
                </template>
              </n-card>
            </n-gi>

            <!-- Redis Card -->
            <n-gi class="animate-card" style="animation-delay: 0.1s">
              <n-card hoverable class="config-card" :loading="loading">
                <template #header>
                  <n-space align="center">
                    <div class="icon-wrapper redis-bg">
                      <the-icon icon="logos:redis" size="24" />
                    </div>
                    <span class="card-title">Redis</span>
                  </n-space>
                </template>
                <template #header-extra>
                  <n-space align="center">
                    <n-tag 
                      :type="config.redis?.is_connected ? 'success' : 'warning'" 
                      size="small" 
                      round
                    >
                      {{ config.redis?.is_connected ? '已连接' : '未测试' }}
                    </n-tag>
                    <n-button text type="primary" class="edit-btn" @click="handleEditRedis">
                      <template #icon><the-icon icon="mdi:pencil" /></template>
                    </n-button>
                  </n-space>
                </template>
                <n-descriptions
                  :column="1"
                  size="small"
                  label-placement="left"
                  class="card-desc"
                >
                  <n-descriptions-item label="主机">
                    {{ config.redis?.host || 'localhost' }}
                  </n-descriptions-item>
                  <n-descriptions-item label="端口">
                    {{ config.redis?.port || 6379 }}
                  </n-descriptions-item>
                  <n-descriptions-item label="DB">
                    {{ config.redis?.db || 0 }}
                  </n-descriptions-item>
                  <n-descriptions-item label="密码">
                    {{ config.redis?.password_set ? '已设置' : '未设置' }}
                  </n-descriptions-item>
                </n-descriptions>
                <template #action>
                  <n-space>
                    <n-button 
                      secondary 
                      type="primary" 
                      :loading="testing.redis"
                      @click="handleTestRedis"
                    >
                      测试连接
                    </n-button>
                    <n-button 
                      type="info" 
                      secondary
                      @click="handleEditRedis"
                    >
                      编辑配置
                    </n-button>
                  </n-space>
                </template>
              </n-card>
            </n-gi>
          </n-grid>
        </n-tab-pane>

        <!-- Relational Database Configuration -->
        <n-tab-pane name="rdb" tab="关系数据库配置">
          <n-grid
            :x-gap="20"
            :y-gap="20"
            cols="1 s:2 m:3 l:4"
            responsive="screen"
          >
            <n-gi class="animate-card" style="animation-delay: 0s">
              <n-card hoverable class="config-card">
                <template #header>
                  <n-space align="center">
                    <div class="icon-wrapper postgres-bg">
                      <the-icon icon="logos:postgresql" size="24" />
                    </div>
                    <span class="card-title">PostgreSQL</span>
                  </n-space>
                </template>
                <template #header-extra>
                  <n-space align="center">
                    <n-tag type="success" size="small" round>已连接</n-tag>
                    <n-button text type="primary" class="edit-btn">
                      <template #icon><the-icon icon="mdi:pencil" /></template>
                    </n-button>
                  </n-space>
                </template>
                <n-descriptions
                  :column="1"
                  size="small"
                  label-placement="left"
                  class="card-desc"
                >
                  <n-descriptions-item label="主机">localhost</n-descriptions-item>
                  <n-descriptions-item label="端口">5432</n-descriptions-item>
                  <n-descriptions-item label="数据库">device_monitor</n-descriptions-item>
                  <n-descriptions-item label="用户">postgres</n-descriptions-item>
                </n-descriptions>
                <template #action>
                  <n-space>
                    <n-button type="primary" ghost block>测试连接</n-button>
                  </n-space>
                </template>
              </n-card>
            </n-gi>
          </n-grid>
        </n-tab-pane>
      </n-tabs>
    </n-card>

    <!-- TDengine编辑对话框 -->
    <n-modal
      v-model:show="showTDengineModal"
      preset="card"
      title="编辑TDengine配置"
      style="width: 500px"
      :mask-closable="false"
    >
      <n-form
        ref="tdengineFormRef"
        :model="tdengineForm"
        :rules="tdengineRules"
        label-placement="left"
        label-width="100px"
      >
        <n-form-item label="主机地址" path="host">
          <n-input v-model:value="tdengineForm.host" placeholder="请输入主机地址" />
        </n-form-item>
        <n-form-item label="端口" path="port">
          <n-input-number v-model:value="tdengineForm.port" style="width: 100%" />
        </n-form-item>
        <n-form-item label="用户名" path="user">
          <n-input v-model:value="tdengineForm.user" placeholder="请输入用户名" />
        </n-form-item>
        <n-form-item label="密码" path="password">
          <n-input
            v-model:value="tdengineForm.password"
            type="password"
            placeholder="请输入密码（留空则不修改）"
            show-password-on="click"
          />
          <template #feedback v-if="config.tdengine?.password_set"
            >已设置密码，留空则保持原密码</template
          >
        </n-form-item>
        <n-form-item label="数据库" path="database">
          <n-input v-model:value="tdengineForm.database" placeholder="请输入数据库名" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showTDengineModal = false">取消</n-button>
          <n-button type="primary" :loading="saving.tdengine" @click="handleSaveTDengine"
            >保存</n-button
          >
        </n-space>
      </template>
    </n-modal>

    <!-- Redis编辑对话框 -->
    <n-modal
      v-model:show="showRedisModal"
      preset="card"
      title="编辑Redis配置"
      style="width: 500px"
      :mask-closable="false"
    >
      <n-form
        ref="redisFormRef"
        :model="redisForm"
        :rules="redisRules"
        label-placement="left"
        label-width="100px"
      >
        <n-form-item label="主机地址" path="host">
          <n-input v-model:value="redisForm.host" placeholder="请输入主机地址" />
        </n-form-item>
        <n-form-item label="端口" path="port">
          <n-input-number v-model:value="redisForm.port" style="width: 100%" />
        </n-form-item>
        <n-form-item label="密码" path="password">
          <n-input
            v-model:value="redisForm.password"
            type="password"
            placeholder="请输入密码（留空则不修改）"
            show-password-on="click"
          />
          <template #feedback v-if="config.redis?.password_set"
            >已设置密码，留空则保持原密码</template
          >
        </n-form-item>
        <n-form-item label="数据库号" path="db">
          <n-input-number v-model:value="redisForm.db" :min="0" :max="15" style="width: 100%" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showRedisModal = false">取消</n-button>
          <n-button type="primary" :loading="saving.redis" @click="handleSaveRedis"
            >保存</n-button
          >
        </n-space>
      </template>
    </n-modal>

    <!-- 重启提示对话框 -->
    <n-modal
      v-model:show="showRestartModal"
      preset="dialog"
      title="配置已更新"
      content="配置已保存到配置文件。部分配置需要重启后端服务才能生效。是否立即重启？"
      positive-text="重启服务"
      negative-text="稍后手动重启"
      @positive-click="handleRestart"
      @negative-click="showRestartModal = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useMessage } from "naive-ui";
import TheIcon from "@/components/icon/TheIcon.vue";
import { connectionConfigApi } from "@/api/v2/connection-config";

const message = useMessage();

defineOptions({ name: "ConnectionConfig" });

// 配置数据
const config = ref({
  tdengine: null,
  redis: null
});

// 加载状态
const loading = ref(false);

// 测试连接状态
const testing = reactive({
  tdengine: false,
  redis: false
});

// 保存状态
const saving = reactive({
  tdengine: false,
  redis: false
});

// TDengine编辑
const showTDengineModal = ref(false);
const tdengineFormRef = ref(null);
const tdengineForm = reactive({
  host: "localhost",
  port: 6041,
  user: "root",
  password: "",
  database: "test_db"
});
const tdengineRules = {
  host: { required: true, message: "请输入主机地址", trigger: "blur" },
  port: { required: true, type: "number", message: "请输入端口", trigger: "blur" },
  user: { required: true, message: "请输入用户名", trigger: "blur" },
  database: { required: true, message: "请输入数据库名", trigger: "blur" }
};

// Redis编辑
const showRedisModal = ref(false);
const redisFormRef = ref(null);
const redisForm = reactive({
  host: "localhost",
  port: 6379,
  password: "",
  db: 0
});
const redisRules = {
  host: { required: true, message: "请输入主机地址", trigger: "blur" },
  port: { required: true, type: "number", message: "请输入端口", trigger: "blur" },
  db: { required: true, type: "number", message: "请输入数据库号", trigger: "blur" }
};

// 重启提示
const showRestartModal = ref(false);
const restartService = ref("");

// LLM Providers (保留原有功能)
const llmProviders = ref([
  {
    id: 1,
    name: "OpenAI",
    icon: "logos:openai-icon",
    baseUrl: "https://api.openai.com/v1",
    isConnected: true,
    isDefault: true,
  },
  {
    id: 2,
    name: "Azure OpenAI",
    icon: "logos:azure-icon",
    baseUrl: "https://azure-openai-api.com",
    isConnected: false,
    isDefault: false,
  },
  {
    id: 3,
    name: "Local LLM",
    icon: "mdi:server-network",
    baseUrl: "http://localhost:11434",
    isConnected: true,
    isDefault: false,
  },
]);

// 加载配置
const loadConfig = async () => {
  loading.value = true;
  try {
    const res = await connectionConfigApi.getConfig();
    if (res.success) {
      config.value = res.data;
    } else {
      message.error(res.message || "加载配置失败");
    }
  } catch (error) {
    message.error("加载配置失败: " + error.message);
  } finally {
    loading.value = false;
  }
};

// TDengine操作
const handleEditTDengine = () => {
  if (config.value.tdengine) {
    tdengineForm.host = config.value.tdengine.host;
    tdengineForm.port = config.value.tdengine.port;
    tdengineForm.user = config.value.tdengine.user;
    tdengineForm.password = "";
    tdengineForm.database = config.value.tdengine.database;
  }
  showTDengineModal.value = true;
};

const handleSaveTDengine = async () => {
  try {
    await tdengineFormRef.value?.validate();
  } catch (error) {
    return;
  }

  saving.tdengine = true;
  try {
    const data = {
      host: tdengineForm.host,
      port: tdengineForm.port,
      user: tdengineForm.user,
      database: tdengineForm.database
    };
    if (tdengineForm.password) {
      data.password = tdengineForm.password;
    }

    const res = await connectionConfigApi.updateTDengine(data);
    if (res.success) {
      message.success("TDengine配置已保存");
      showTDengineModal.value = false;
      tdengineForm.password = "";
      restartService.value = "tdengine";
      showRestartModal.value = true;
      await loadConfig();
    } else {
      message.error(res.message || "保存失败");
    }
  } catch (error) {
    message.error("保存失败: " + error.message);
  } finally {
    saving.tdengine = false;
  }
};

const handleTestTDengine = async () => {
  testing.tdengine = true;
  try {
    const res = await connectionConfigApi.testConnection({
      service_type: "tdengine",
      host: config.value.tdengine?.host || "localhost",
      port: config.value.tdengine?.port || 6041,
      user: config.value.tdengine?.user || "root",
      database: config.value.tdengine?.database || "test_db"
    });
    if (res.success && res.data?.success) {
      message.success(res.message);
      config.value.tdengine.is_connected = true;
    } else {
      message.error(res.data?.message || res.message || "连接失败");
      config.value.tdengine.is_connected = false;
    }
  } catch (error) {
    message.error("测试连接失败: " + error.message);
    config.value.tdengine.is_connected = false;
  } finally {
    testing.tdengine = false;
  }
};

// Redis操作
const handleEditRedis = () => {
  if (config.value.redis) {
    redisForm.host = config.value.redis.host;
    redisForm.port = config.value.redis.port;
    redisForm.password = "";
    redisForm.db = config.value.redis.db;
  }
  showRedisModal.value = true;
};

const handleSaveRedis = async () => {
  try {
    await redisFormRef.value?.validate();
  } catch (error) {
    return;
  }

  saving.redis = true;
  try {
    const data = {
      host: redisForm.host,
      port: redisForm.port,
      db: redisForm.db
    };
    if (redisForm.password) {
      data.password = redisForm.password;
    }

    const res = await connectionConfigApi.updateRedis(data);
    if (res.success) {
      message.success("Redis配置已保存");
      showRedisModal.value = false;
      redisForm.password = "";
      restartService.value = "redis";
      showRestartModal.value = true;
      await loadConfig();
    } else {
      message.error(res.message || "保存失败");
    }
  } catch (error) {
    message.error("保存失败: " + error.message);
  } finally {
    saving.redis = false;
  }
};

const handleTestRedis = async () => {
  testing.redis = true;
  try {
    const res = await connectionConfigApi.testConnection({
      service_type: "redis",
      host: config.value.redis?.host || "localhost",
      port: config.value.redis?.port || 6379
    });
    if (res.success && res.data?.success) {
      message.success(res.message);
      config.value.redis.is_connected = true;
    } else {
      message.error(res.data?.message || res.message || "连接失败");
      config.value.redis.is_connected = false;
    }
  } catch (error) {
    message.error("测试连接失败: " + error.message);
    config.value.redis.is_connected = false;
  } finally {
    testing.redis = false;
  }
};

// 重启服务
const handleRestart = () => {
  message.info("请手动重启后端服务以应用新配置");
  showRestartModal.value = false;
};

// LLM操作（保留原有功能）
const handleEditLLM = (provider) => {
  console.log("Edit LLM", provider);
};

const setDefaultLLM = (id) => {
  llmProviders.value.forEach((p) => (p.isDefault = p.id === id));
};

const testLLMConnection = (provider) => {
  console.log("Test Connection", provider);
};

const handleAddLLM = () => {
  console.log("Add LLM");
};

// 页面加载
onMounted(() => {
  loadConfig();
});
</script>

<style scoped lang="scss">
.connection-config {
  height: 100%;
  padding: 16px;

  :deep(.n-card) {
    background-color: transparent;
  }
}

.config-card {
  height: 100%;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid var(--n-border-color);
  background-color: var(--n-color);
  border-radius: 8px;
  overflow: hidden;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 24px -10px rgba(0, 0, 0, 0.1);
    border-color: var(--n-primary-color);

    .edit-btn {
      opacity: 1;
    }
  }

  :deep(.n-card-header) {
    padding: 16px 20px;
    border-bottom: 1px solid var(--n-divider-color);
  }

  :deep(.n-card__content) {
    padding: 20px;
  }

  :deep(.n-card__action) {
    padding: 12px 20px;
    background-color: var(--n-action-color);
    border-top: 1px solid var(--n-divider-color);
  }
}

.icon-wrapper {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background-color: var(--n-color-modal);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.tdengine-bg {
  background-color: #00a1ea;
}

.redis-bg {
  background-color: #dc382d;
}

.postgres-bg {
  background-color: #336791;
}

.card-title {
  font-weight: 600;
  font-size: 16px;
  margin-left: 8px;
}

.card-desc {
  margin-top: 8px;
  margin-bottom: 8px;
}

.edit-btn {
  opacity: 0.6;
  transition: opacity 0.3s ease;

  &:hover {
    opacity: 1;
  }
}

.add-card {
  border-style: dashed;
  cursor: pointer;
  background-color: transparent;

  &:hover {
    border-color: var(--n-primary-color);
    background-color: var(--n-color-hover);

    .add-icon-wrapper {
      transform: scale(1.1);
      color: var(--n-primary-color);
    }

    .add-text {
      color: var(--n-primary-color);
    }
  }
}

.add-icon-wrapper {
  color: #999;
  transition: all 0.3s ease;
  margin-bottom: 12px;
}

.add-text {
  color: #999;
  font-weight: 500;
  transition: all 0.3 ease;
}

.text-success {
  color: var(--n-success-color);
}

.text-error {
  color: var(--n-error-color);
}

.h-full {
  height: 100%;
}

/* Animations */
.animate-card {
  opacity: 0;
  animation: fadeInUp 0.5s ease-out forwards;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
