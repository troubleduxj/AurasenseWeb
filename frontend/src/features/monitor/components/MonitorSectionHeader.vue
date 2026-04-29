<template>
  <BaseSectionHeader :title="title" :description="description" :meta="meta" />
</template>

<script setup lang="ts">
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";

defineProps<{
  title: string;
  description: string;
  meta: string | number;
}>();
</script>
