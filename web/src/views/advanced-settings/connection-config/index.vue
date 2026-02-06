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
              <n-card hoverable class="config-card">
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
                  <n-descriptions-item label="主机"
                    >localhost</n-descriptions-item
                  >
                  <n-descriptions-item label="端口">6030</n-descriptions-item>
                  <n-descriptions-item label="数据库"
                    >device_monitor</n-descriptions-item
                  >
                </n-descriptions>
                <template #action>
                  <n-button secondary block type="primary">配置详情</n-button>
                </template>
              </n-card>
            </n-gi>

            <!-- Redis Card -->
            <n-gi class="animate-card" style="animation-delay: 0.1s">
              <n-card hoverable class="config-card">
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
                    <n-tag type="warning" size="small" round>未连接</n-tag>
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
                  <n-descriptions-item label="主机"
                    >localhost</n-descriptions-item
                  >
                  <n-descriptions-item label="端口">6379</n-descriptions-item>
                  <n-descriptions-item label="DB">0</n-descriptions-item>
                </n-descriptions>
                <template #action>
                  <n-button secondary block type="primary">配置详情</n-button>
                </template>
              </n-card>
            </n-gi>

            <!-- Add New TSDB -->
            <n-gi class="animate-card" style="animation-delay: 0.2s">
              <n-card class="config-card add-card" hoverable>
                <n-space
                  vertical
                  align="center"
                  justify="center"
                  class="h-full"
                >
                  <div class="add-icon-wrapper">
                    <the-icon icon="mdi:plus" size="40" />
                  </div>
                  <span class="add-text">添加其他时序数据库</span>
                </n-space>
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
                  <n-descriptions-item label="主机"
                    >localhost</n-descriptions-item
                  >
                  <n-descriptions-item label="端口">5432</n-descriptions-item>
                  <n-descriptions-item label="数据库"
                    >device_monitor</n-descriptions-item
                  >
                  <n-descriptions-item label="用户"
                    >postgres</n-descriptions-item
                  >
                </n-descriptions>
                <template #action>
                  <n-space>
                    <n-button type="primary" ghost block>测试连接</n-button>
                  </n-space>
                </template>
              </n-card>
            </n-gi>
            <n-gi class="animate-card" style="animation-delay: 0.1s">
              <n-card class="config-card add-card" hoverable>
                <n-space
                  vertical
                  align="center"
                  justify="center"
                  class="h-full"
                >
                  <div class="add-icon-wrapper">
                    <the-icon icon="mdi:plus" size="40" />
                  </div>
                  <span class="add-text">添加关系数据库</span>
                </n-space>
              </n-card>
            </n-gi>
          </n-grid>
        </n-tab-pane>
      </n-tabs>
    </n-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from "vue";
import TheIcon from "@/components/icon/TheIcon.vue";

defineOptions({ name: "ConnectionConfig" });

// Mock LLM Providers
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

const handleEditLLM = (provider: any) => {
  console.log("Edit LLM", provider);
};

const setDefaultLLM = (id: number) => {
  llmProviders.value.forEach((p) => (p.isDefault = p.id === id));
};

const testLLMConnection = (provider: any) => {
  console.log("Test Connection", provider);
};

const handleAddLLM = () => {
  console.log("Add LLM");
};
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
  transition: all 0.3s ease;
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
