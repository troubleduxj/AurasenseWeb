<template>
  <section class="home-metric-widget">
    <article
      v-for="card in metricCards"
      :key="card.key"
      class="home-metric-card"
      :style="{ background: card.gradient }"
    >
      <div class="home-metric-card__topline">
        <span class="home-metric-card__label">{{ card.title }}</span>
        <Icon :icon="card.icon" width="20" height="20" />
      </div>
      <strong class="home-metric-card__value">{{ card.value }}</strong>
      <p class="home-metric-card__hint">{{ card.hint }}</p>
    </article>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { Icon } from "@iconify/vue";
import { useThemeContext } from "@monitor-platform/ui";

import { fetchWorkbenchOverview } from "@/api/system/workbench";
import { getWorkbenchCachedData } from "@/features/workbench/cache";

const { t, locale } = useI18n();
const { preset, isDark } = useThemeContext();

const isIndustrialTheme = computed(() => preset.value === "industrial-blue");
const isEnterprisePro = computed(() => preset.value === "enterprise-pro");
const totalCount = ref(0);
const onlineCount = ref(0);
const offlineCount = ref(0);
const alarmCount = ref(0);

const metricGradients = computed(() => {
  if (isIndustrialTheme.value) {
    return isDark.value
      ? [
          "linear-gradient(135deg, rgba(31, 62, 93, 0.98) 0%, rgba(19, 43, 66, 1) 100%)",
          "linear-gradient(135deg, rgba(21, 73, 109, 0.98) 0%, rgba(14, 44, 69, 1) 100%)",
          "linear-gradient(135deg, rgba(20, 88, 95, 0.98) 0%, rgba(15, 53, 58, 1) 100%)",
          "linear-gradient(135deg, rgba(106, 72, 16, 0.95) 0%, rgba(62, 42, 11, 0.98) 100%)",
        ]
      : [
          "linear-gradient(135deg, #1a4f81 0%, #2f6cae 100%)",
          "linear-gradient(135deg, #204d73 0%, #2f7b95 100%)",
          "linear-gradient(135deg, #1f6a63 0%, #2f9287 100%)",
          "linear-gradient(135deg, #8a6415 0%, #b98422 100%)",
        ];
  }

  if (isEnterprisePro.value) {
    return [
      "linear-gradient(135deg, #3d7dff 0%, #2b63e8 100%)",
      "linear-gradient(135deg, #3f84ff 0%, #2d6cff 100%)",
      "linear-gradient(135deg, #ff6a57 0%, #ef4444 100%)",
      "linear-gradient(135deg, #21c58b 0%, #10b981 100%)",
    ];
  }

  return [
    "linear-gradient(135deg, #ec4786 0%, #b955a4 100%)",
    "linear-gradient(135deg, #865ec0 0%, #5144b4 100%)",
    "linear-gradient(135deg, #56cdf3 0%, #719de3 100%)",
    "linear-gradient(135deg, #fcbc25 0%, #f68057 100%)",
  ];
});

const metricCards = computed(() => [
  {
    key: "device-total",
    title: t("home.deviceMetrics.total"),
    value: totalCount.value.toLocaleString(locale.value),
    icon: "carbon:application-web",
    hint: t("home.deviceMetrics.totalHint"),
    gradient: metricGradients.value[0],
  },
  {
    key: "device-online",
    title: t("home.deviceMetrics.online"),
    value: onlineCount.value.toLocaleString(locale.value),
    icon: "carbon:checkmark-filled",
    hint: t("home.deviceMetrics.onlineHint"),
    gradient: metricGradients.value[1],
  },
  {
    key: "device-offline",
    title: t("home.deviceMetrics.offline"),
    value: offlineCount.value.toLocaleString(locale.value),
    icon: "carbon:dot-mark",
    hint: t("home.deviceMetrics.offlineHint"),
    gradient: metricGradients.value[2],
  },
  {
    key: "device-alarm",
    title: t("home.deviceMetrics.alarm"),
    value: alarmCount.value.toLocaleString(locale.value),
    icon: "carbon:warning-alt-filled",
    hint: t("home.deviceMetrics.alarmHint"),
    gradient: metricGradients.value[3],
  },
]);

async function loadMetrics() {
  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    totalCount.value = Number(overview.monitor?.device_total ?? 0);
    onlineCount.value = Number(overview.monitor?.online_count ?? 0);
    offlineCount.value = Number(overview.monitor?.offline_count ?? 0);
    alarmCount.value = Number(overview.monitor?.alarm_count ?? 0);
  } catch {
    totalCount.value = 0;
    onlineCount.value = 0;
    offlineCount.value = 0;
    alarmCount.value = 0;
  }
}

onMounted(() => {
  void loadMetrics();
});
</script>

<style scoped>
.home-metric-widget {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
}

.home-metric-card {
  display: grid;
  gap: 14px;
  min-height: 164px;
  padding: 20px 20px 18px;
  border-radius: 22px;
  color: #f7fbff;
  box-shadow: 0 18px 36px rgba(16, 42, 68, 0.14);
}

:global(:root[data-theme="enterprise-pro"] .home-metric-card) {
  gap: 12px;
  min-height: 142px;
  padding: 18px 18px 16px;
  border-radius: 20px;
  box-shadow: 0 12px 24px rgba(15, 23, 42, 0.1);
}

.home-metric-card__topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.home-metric-card__label {
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  opacity: 0.82;
}

.home-metric-card__value {
  font-size: clamp(28px, 2.2vw, 36px);
  font-weight: 800;
  line-height: 1.05;
}

.home-metric-card__hint {
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
  opacity: 0.84;
}

:global(:root[data-theme="enterprise-pro"] .home-metric-card__label) {
  opacity: 0.9;
}

:global(:root[data-theme="enterprise-pro"] .home-metric-card__value) {
  font-size: clamp(24px, 2vw, 32px);
}

:global(:root[data-theme="enterprise-pro"] .home-metric-card__hint) {
  font-size: 11px;
  line-height: 1.45;
  opacity: 0.9;
}

@media (max-width: 1280px) {
  .home-metric-widget {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .home-metric-widget {
    grid-template-columns: 1fr;
  }
}
</style>
