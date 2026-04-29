<template>
  <img
    :src="avatarUrl"
    :alt="alt"
    :width="size"
    :height="size"
    class="base-avatar"
    :class="[`base-avatar--${shape}`]"
  />
</template>

<script setup lang="ts">
import { computed } from "vue";
import { createAvatar } from "@dicebear/core";
import * as lorelei from "@dicebear/lorelei";
import * as initials from "@dicebear/initials";

interface Props {
  seed: string;
  size?: number;
  shape?: "circle" | "rounded" | "square";
  fallback?: "lorelei" | "initials";
  alt?: string;
}

const props = withDefaults(defineProps<Props>(), {
  size: 40,
  shape: "circle",
  fallback: "initials",
  alt: "avatar",
});

const avatarUrl = computed(() => {
  const style = props.fallback === "lorelei" ? lorelei : initials;
  return createAvatar(style, {
    seed: props.seed,
    size: props.size * 2, // 2x for retina
  }).toDataUri();
});
</script>

<style scoped>
.base-avatar {
  display: inline-block;
  object-fit: cover;
  flex-shrink: 0;
}

.base-avatar--circle {
  border-radius: 50%;
}

.base-avatar--rounded {
  border-radius: 12px;
}

.base-avatar--square {
  border-radius: 4px;
}
</style>
