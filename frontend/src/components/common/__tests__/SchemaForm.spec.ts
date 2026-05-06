import { createApp, defineComponent, h, nextTick, ref } from "vue";
import { createI18n } from "vue-i18n";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import SchemaForm from "@/components/common/SchemaForm.vue";
import type { SchemaFormSection } from "@/components/common/formSchema";

describe("SchemaForm", () => {
  let host: HTMLDivElement;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    host.remove();
  });

  it("renders searchable remote select controls without changing the select contract", async () => {
    const onSearch = vi.fn();
    const model = ref<Record<string, unknown>>({ owner_id: "" });
    const sections: SchemaFormSection[] = [
      {
        key: "default",
        fields: [
          {
            key: "owner_id",
            label: "负责人",
            type: "select",
            options: [
              { label: "不选择", value: "" },
              { label: "Alice", value: "1" },
            ],
            remoteOptions: {
              enabled: true,
              searchValue: "",
              searchPlaceholder: "搜索负责人",
              hint: "共有 100 个选项，当前显示前 50 个，可输入关键词搜索。",
              onSearch,
            },
          },
        ],
      },
    ];

    const Root = defineComponent({
      setup() {
        return () =>
          h(SchemaForm, {
            modelValue: model.value,
            sections,
            onSubmit: vi.fn(),
            "onUpdate:modelValue": (next: Record<string, unknown>) => {
              model.value = next;
            },
          });
      },
    });

    const i18n = createI18n({
      legacy: false,
      locale: "zh-CN",
      messages: {
        "zh-CN": {
          common: {
            customFieldEmpty: "未配置自定义字段",
            reset: "重置",
            save: "保存",
            saving: "保存中",
          },
        },
      },
    });

    createApp(Root).use(i18n).mount(host);

    const search = host.querySelector<HTMLInputElement>('input[type="search"]');
    search!.value = "ali";
    search!.dispatchEvent(new Event("input"));
    await nextTick();

    const select = host.querySelector<HTMLSelectElement>("select");
    select!.value = "1";
    select!.dispatchEvent(new Event("change"));
    await nextTick();

    expect(search?.placeholder).toBe("搜索负责人");
    expect(onSearch).toHaveBeenCalledWith("ali");
    expect(host.textContent).toContain("当前显示前 50 个");
    expect(model.value.owner_id).toBe("1");
  });
});
