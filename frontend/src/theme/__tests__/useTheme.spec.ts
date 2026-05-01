import { beforeEach, describe, expect, it, vi } from "vitest";

import { useTheme } from "@monitor-platform/ui";

describe("useTheme", () => {
  beforeEach(() => {
    Object.defineProperty(window, "matchMedia", {
      writable: true,
      value: vi.fn().mockImplementation(() => ({
        matches: false,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      })),
    });
    localStorage.clear();
    document.head.innerHTML = "";
    document.documentElement.removeAttribute("data-theme");
    document.documentElement.removeAttribute("style");
    vi.restoreAllMocks();
  });

  it("restores local preference when overrides are allowed", () => {
    localStorage.setItem(
      "monitor-platform-theme-preference",
      JSON.stringify({
        mode: "dark",
        preset: "fresh",
        density: "comfortable",
        customHue: 240,
        customSaturation: 0.9,
      }),
    );

    const theme = useTheme();

    expect(theme.mode.value).toBe("dark");
    expect(theme.preset.value).toBe("fresh");
    expect(theme.density.value).toBe("comfortable");
    expect(theme.customHue.value).toBe(240);
    expect(theme.customSaturation.value).toBe(0.9);
  });

  it("does not restore local preference when overrides are disabled", () => {
    localStorage.setItem(
      "monitor-platform-theme-preference",
      JSON.stringify({
        mode: "dark",
        preset: "fresh",
        density: "comfortable",
        customHue: 240,
        customSaturation: 0.9,
      }),
    );

    const theme = useTheme({
      initialMode: "light",
      initialPreset: "industrial-blue",
      initialDensity: "compact",
      initialCustomHue: 215,
      initialCustomSaturation: 0.85,
      allowUserOverride: false,
      deferApply: true,
    });

    theme.restorePreference();

    expect(theme.mode.value).toBe("light");
    expect(theme.preset.value).toBe("industrial-blue");
    expect(theme.density.value).toBe("compact");
    expect(theme.customHue.value).toBe(215);
    expect(theme.customSaturation.value).toBe(0.85);
  });

  it("persists custom brand values on commit when overrides are allowed", () => {
    const theme = useTheme({
      initialMode: "light",
      initialPreset: "industrial-blue",
      initialDensity: "default",
      allowUserOverride: true,
      deferApply: true,
    });

    theme.commitTheme({
      mode: "dark",
      preset: "fresh",
      density: "comfortable",
      customHue: 238,
      customSaturation: 0.92,
    });

    const raw = localStorage.getItem("monitor-platform-theme-preference");
    expect(raw).toBeTruthy();

    const parsed = JSON.parse(raw!);
    expect(parsed).toMatchObject({
      mode: "dark",
      preset: "fresh",
      density: "comfortable",
      customHue: 238,
      customSaturation: 0.92,
    });
  });

  it("does not persist preference on commit when overrides are disabled", () => {
    const theme = useTheme({
      initialMode: "light",
      initialPreset: "industrial-blue",
      allowUserOverride: false,
      deferApply: true,
    });

    theme.commitTheme({
      mode: "dark",
      preset: "fresh",
    });

    expect(localStorage.getItem("monitor-platform-theme-preference")).toBeNull();
  });
});
