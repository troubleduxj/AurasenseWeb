import { createApp, defineComponent, h, nextTick, reactive } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ThemeProvider, useThemeContext } from "@monitor-platform/ui";

const Consumer = defineComponent({
  name: "ThemeConsumerProbe",
  setup() {
    const theme = useThemeContext();
    return () =>
      h("div", {
        "data-mode": theme.mode.value,
        "data-preset": theme.preset.value,
        "data-density": theme.density.value,
        "data-hue": String(theme.customHue.value),
        "data-saturation": String(theme.customSaturation.value),
        "data-allow": String(theme.allowUserOverride.value),
      });
  },
});

describe("ThemeProvider", () => {
  let host: HTMLDivElement;

  beforeEach(() => {
    Object.defineProperty(window, "matchMedia", {
      writable: true,
      value: vi.fn().mockImplementation(() => ({
        matches: false,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      })),
    });

    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    host.remove();
  });

  it("applies updated props into shared theme context", async () => {
    const state = reactive({
      initialMode: "light" as "light" | "dark" | "auto",
      initialPreset: "industrial-blue",
      initialDensity: "compact" as "compact" | "default" | "comfortable",
      initialCustomHue: 215,
      initialCustomSaturation: 0.85,
      allowUserOverride: false,
    });

    const Root = defineComponent({
      setup() {
        return () =>
          h(
            ThemeProvider,
            { ...state },
            {
              default: () => h(Consumer),
            },
          );
      },
    });

    createApp(Root).mount(host);

    state.initialMode = "dark";
    state.initialPreset = "fresh";
    state.initialDensity = "comfortable";
    state.initialCustomHue = 240;
    state.initialCustomSaturation = 0.9;
    state.allowUserOverride = true;

    await nextTick();
    await nextTick();

    const consumer = host.querySelector("div");
    expect(consumer?.getAttribute("data-mode")).toBe("dark");
    expect(consumer?.getAttribute("data-preset")).toBe("fresh");
    expect(consumer?.getAttribute("data-density")).toBe("comfortable");
    expect(consumer?.getAttribute("data-hue")).toBe("240");
    expect(consumer?.getAttribute("data-saturation")).toBe("0.9");
    expect(consumer?.getAttribute("data-allow")).toBe("true");
  });
});
