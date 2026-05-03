import { describe, expect, it } from "vitest";

import { buildMessagesFromModules, mergeLocaleTree } from "../index";

describe("i18n feature locale merging", () => {
  it("deep merges nested locale trees without dropping existing keys", () => {
    const merged = mergeLocaleTree(
      {
        section: {
          title: "Base title",
          description: "Base description",
        },
      },
      {
        section: {
          description: "Overridden description",
        },
        page: {
          title: "New page",
        },
      },
    );

    expect(merged).toEqual({
      section: {
        title: "Base title",
        description: "Overridden description",
      },
      page: {
        title: "New page",
      },
    });
  });

  it("merges feature locales into both zh-CN and en-US message trees", () => {
    const messages = buildMessagesFromModules(
      {
        "../features/device-center/locales/zh-CN.ts": {
          default: {
            deviceCenter: {
              section: {
                title: "设备中心",
              },
            },
          },
        },
        "../features/device-center/locales/en-US.ts": {
          default: {
            deviceCenter: {
              section: {
                title: "Device Center",
              },
            },
          },
        },
      },
      {
        "zh-CN": {
          common: {
            save: "保存",
          },
        },
        "en-US": {
          common: {
            save: "Save",
          },
        },
      },
    );

    expect(messages["zh-CN"]).toMatchObject({
      common: {
        save: "保存",
      },
      deviceCenter: {
        section: {
          title: "设备中心",
        },
      },
    });

    expect(messages["en-US"]).toMatchObject({
      common: {
        save: "Save",
      },
      deviceCenter: {
        section: {
          title: "Device Center",
        },
      },
    });
  });

  it("ignores unsupported locale files and invalid module payloads", () => {
    const messages = buildMessagesFromModules(
      {
        "../features/device-center/locales/fr-FR.ts": {
          default: {
            ignored: true,
          },
        },
        "../features/device-center/locales/zh-CN.ts": {
          default: "invalid-payload" as never,
        },
      },
      {
        "zh-CN": {
          common: {
            save: "保存",
          },
        },
        "en-US": {
          common: {
            save: "Save",
          },
        },
      },
    );

    expect(messages).toEqual({
      "zh-CN": {
        common: {
          save: "保存",
        },
      },
      "en-US": {
        common: {
          save: "Save",
        },
      },
    });
  });
});
