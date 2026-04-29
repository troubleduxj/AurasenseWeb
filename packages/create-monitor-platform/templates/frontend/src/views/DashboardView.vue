<template>
  <div class="dashboard">
    <h1>{{ projectName }} Dashboard</h1>
    <p>Welcome to your platform admin panel.</p>
  </div>
</template>

<script setup lang="ts">
const projectName = "{{PROJECT_NAME}}";
</script>

<style scoped>
.dashboard {
  padding: 24px;
}
</style>
