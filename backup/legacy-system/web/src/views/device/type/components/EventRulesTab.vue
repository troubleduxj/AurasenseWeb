<script setup lang="ts">
import { NAlert, NForm, NFormItem, NInput } from 'naive-ui'
</script>

<template>
  <div>
    <NAlert type="info" :bordered="false" style="margin-bottom: 16px">
      规则配置功能即将上线
    </NAlert>

    <NForm
      label-placement="left"
      label-align="left"
      :label-width="120"
    >
      <NFormItem label="规则名称">
        <NInput placeholder="请输入规则名称" disabled />
      </NFormItem>

      <NFormItem label="触发条件">
        <NInput placeholder="请输入触发条件" disabled />
      </NFormItem>
    </NForm>
  </div>
</template>
