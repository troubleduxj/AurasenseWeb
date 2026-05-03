<template>
  <section class="dashboard-redirect">
    <p>正在跳转到系统看板...</p>
  </section>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import { useRouter } from "vue-router";

const router = useRouter();

onMounted(() => {
  void router.replace("/dashboard/system");
});
</script>

