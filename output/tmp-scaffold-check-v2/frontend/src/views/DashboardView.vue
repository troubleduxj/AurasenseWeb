<template>
  <div class="dashboard">
    <h1>{{ projectName }} Dashboard</h1>
    <p>Welcome to your Monitor Platform admin panel.</p>
  </div>
</template>

<script setup lang="ts">
const projectName = "aurasenseweb-sample";
</script>

<style scoped>
.dashboard {
  padding: 24px;
}
</style>
