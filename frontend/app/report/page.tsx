import { FileText, Download } from "lucide-react";

const mockReports = [
  { id: 1, name: "日报 - 2024-06-15", type: "日报", status: "已生成" },
  { id: 2, name: "周报 - W24", type: "周报", status: "已生成" },
  { id: 3, name: "CAPA 有效性报告", type: "专项", status: "审核中" },
];

export default function ReportPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold">分析报告</h1>
        <p className="text-sm text-muted-foreground">
          AI 自动生成 · 定时推送 · 一键导出
        </p>
      </div>

      <div className="space-y-3">
        {mockReports.map((r) => (
          <div
            key={r.id}
            className="flex items-center gap-4 rounded-xl border border-border bg-card p-4"
          >
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
              <FileText className="h-5 w-5 text-primary" />
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium">{r.name}</p>
              <div className="flex gap-3 text-xs text-muted-foreground">
                <span>{r.type}</span>
                <span>{r.status}</span>
              </div>
            </div>
            <button className="flex items-center gap-1.5 rounded-lg border border-border px-3 py-1.5 text-xs hover:bg-muted">
              <Download className="h-3.5 w-3.5" />
              导出
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
