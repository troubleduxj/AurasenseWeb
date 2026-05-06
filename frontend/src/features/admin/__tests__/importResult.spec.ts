import { describe, expect, it } from "vitest";

import {
  buildImportErrorReportCsv,
  buildImportErrorReportJson,
  buildImportResultView,
  formatImportErrorSummary,
} from "@/features/admin/importResult";
import type { AdminResourceImportResponse } from "@/features/admin/resourceTypes";

describe("admin import result view", () => {
  it("formats field-level dry-run failures for operator review", () => {
    const result: AdminResourceImportResponse = {
      created: 0,
      failed: 1,
      dry_run: true,
      valid: 2,
      errors: [
        {
          index: 2,
          message: "Validation failed",
          fields: [
            {
              field: "name",
              message: "Field required",
              type: "missing",
            },
          ],
        },
      ],
    };

    const view = buildImportResultView(result, 3, "dry-run", "设备类型");

    expect(formatImportErrorSummary(result.errors)).toBe("第 3 行，字段 name：Field required");
    expect(view.tone).toBe("danger");
    expect(view.title).toBe("导入预检结果");
    expect(view.bannerMessage).toContain("共 1 项失败");
    expect(view.summaryItems).toEqual([
      { key: "total", label: "文件记录", value: 3 },
      { key: "valid", label: "预检通过", value: 2 },
      { key: "failed", label: "失败记录", value: 1 },
      { key: "mode", label: "模式", value: "Dry-run" },
    ]);
  });

  it("formats successful commit results separately from dry-run summaries", () => {
    const result: AdminResourceImportResponse = {
      batch_id: "import-batch-1",
      task_id: "task-1",
      status: "completed",
      total: 4,
      created: 4,
      failed: 0,
      dry_run: false,
      valid: 0,
      errors: [],
    };

    const view = buildImportResultView(result, 4, "commit", "数据源");

    expect(view.tone).toBe("success");
    expect(view.title).toBe("导入执行结果");
    expect(view.bannerMessage).toBe("成功新增 4 项。");
    expect(view.summaryItems[1]).toEqual({ key: "valid", label: "成功新增", value: 4 });
    expect(view.summaryItems).toContainEqual({ key: "status", label: "批次状态", value: "已完成" });
    expect(view.summaryItems).toContainEqual({ key: "batch", label: "批次号", value: "import-batch-1" });
    expect(view.summaryItems).toContainEqual({ key: "task", label: "任务号", value: "task-1" });
  });

  it("builds downloadable JSON and CSV error reports", () => {
    const result: AdminResourceImportResponse = {
      created: 0,
      failed: 1,
      dry_run: true,
      valid: 0,
      errors: [
        {
          index: 0,
          message: 'Name "demo" is invalid',
          fields: [
            {
              field: "name",
              message: "Invalid value, retry",
              type: "value_error",
            },
          ],
        },
      ],
    };
    const view = buildImportResultView(result, 1, "dry-run", "设备类型", [
      {
        name: "demo",
        enabled: true,
      },
    ]);
    const generatedAt = new Date("2026-05-05T10:00:00.000Z");
    const jsonReport = JSON.parse(buildImportErrorReportJson(view, "device-type", generatedAt));

    expect(jsonReport).toMatchObject({
      resource: "device-type",
      generated_at: "2026-05-05T10:00:00.000Z",
      total_errors: 1,
    });
    expect(jsonReport.errors[0].source_item).toEqual({
      name: "demo",
      enabled: true,
    });
    expect(buildImportErrorReportCsv(view)).toBe(
      'row_number,message,field_errors,source_item\r\n1,"Name ""demo"" is invalid","name: Invalid value, retry (value_error)","{""name"":""demo"",""enabled"":true}"',
    );
  });
});
