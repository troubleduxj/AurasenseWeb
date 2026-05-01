import { computed } from "vue";
import { useThemeContext } from "@monitor-platform/ui";

export function useMonitorChartTokens() {
  const { preset, isDark } = useThemeContext();

  const isIndustrialTheme = computed(() => preset.value === "industrial-blue");

  return computed(() => {
    if (isIndustrialTheme.value) {
      if (isDark.value) {
        return {
          legendText: "#9db4cb",
          axisLine: "rgba(143, 191, 240, 0.18)",
          axisLabel: "#7f95aa",
          splitLine: "rgba(143, 191, 240, 0.08)",
          pointerLabel: "#17324b",
          border: "#102132",
          linePrimary: "#6ca3e1",
          linePrimaryAreaStart: "rgba(108, 163, 225, 0.36)",
          linePrimaryAreaEnd: "rgba(108, 163, 225, 0.02)",
          lineSecondary: "#46b39d",
          lineSecondaryAreaStart: "rgba(70, 179, 157, 0.30)",
          lineSecondaryAreaEnd: "rgba(70, 179, 157, 0.02)",
          pieColors: ["#6ca3e1", "#46b39d", "#e2a646", "#d96b7a", "#7b8da4"],
        };
      }

      return {
        legendText: "#597087",
        axisLine: "rgba(47, 108, 174, 0.18)",
        axisLabel: "#6e8397",
        splitLine: "rgba(47, 108, 174, 0.10)",
        pointerLabel: "#365c84",
        border: "#f4f8fc",
        linePrimary: "#3c84cf",
        linePrimaryAreaStart: "rgba(60, 132, 207, 0.32)",
        linePrimaryAreaEnd: "rgba(60, 132, 207, 0.03)",
        lineSecondary: "#35a091",
        lineSecondaryAreaStart: "rgba(53, 160, 145, 0.28)",
        lineSecondaryAreaEnd: "rgba(53, 160, 145, 0.03)",
        pieColors: ["#3c84cf", "#35a091", "#dba548", "#d86d79", "#7f95aa"],
      };
    }

    return {
      legendText: "#64748b",
      axisLine: "#e2e8f0",
      axisLabel: "#94a3b8",
      splitLine: "#f1f5f9",
      pointerLabel: "#6a7985",
      border: "#ffffff",
      linePrimary: "#5da8ff",
      linePrimaryAreaStart: "rgba(93, 168, 255, 0.28)",
      linePrimaryAreaEnd: "rgba(93, 168, 255, 0.03)",
      lineSecondary: "#26deca",
      lineSecondaryAreaStart: "rgba(38, 222, 202, 0.24)",
      lineSecondaryAreaEnd: "rgba(38, 222, 202, 0.03)",
      pieColors: ["#5da8ff", "#26deca", "#fedc69", "#8e9dff", "#cbd5e1"],
    };
  });
}
