import { Search } from "lucide-react";

export default function RCAPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold">根因分析</h1>
        <p className="text-sm text-muted-foreground">
          5-Why 分析 · 鱼骨图 · 深度推理引擎
        </p>
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="mb-4 text-sm font-semibold">缺陷分析表单</h2>
        <div className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium">缺陷ID</label>
            <input
              placeholder="例如: DEF-2024-001"
              className="w-full rounded-lg border border-border bg-muted px-4 py-2.5 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">缺陷描述</label>
            <textarea
              rows={3}
              placeholder="描述缺陷现象..."
              className="w-full rounded-lg border border-border bg-muted px-4 py-3 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </div>
          <button
            type="button"
            className="flex items-center gap-2 rounded-lg bg-primary px-5 py-2.5 text-sm font-medium text-primary-foreground hover:bg-primary/90"
          >
            <Search className="h-4 w-4" />
            开始分析
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="mb-4 text-sm font-semibold">分析结果</h2>
        <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">
          提交缺陷后，AI 将在这里展示分析结果
        </div>
      </div>
    </div>
  );
}
