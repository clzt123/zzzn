import { FileSearch } from "lucide-react";

export default function TracePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold">质量追溯</h1>
        <p className="text-sm text-muted-foreground">
          批次追溯 · 物料图谱 · 缺陷关联
        </p>
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="mb-4 text-sm font-semibold">追溯查询</h2>
        <div className="flex gap-3">
          <input
            placeholder="输入批次号、工单号或物料编码..."
            className="flex-1 rounded-lg border border-border bg-muted px-4 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
          />
          <button className="flex items-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-medium text-primary-foreground hover:bg-primary/90">
            <FileSearch className="h-4 w-4" />
            追溯
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="mb-4 text-sm font-semibold">追溯结果</h2>
        <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
          输入查询条件后，将展示知识图谱追溯结果
        </div>
      </div>
    </div>
  );
}
