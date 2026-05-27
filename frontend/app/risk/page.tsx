import { AlertTriangle, ShieldCheck } from "lucide-react";

const mockAlerts = [
  { id: 1, level: "高", title: "SMT 焊接异常", station: "SMT-L3", time: "2h 前" },
  { id: 2, level: "中", title: "来料尺寸偏差", station: "IQC", time: "5h 前" },
  { id: 3, level: "低", title: "测试良率波动", station: "FCT", time: "1d 前" },
];

const levelColors: Record<string, string> = {
  "高": "bg-destructive/10 text-destructive border-destructive/20",
  "中": "bg-yellow-500/10 text-yellow-500 border-yellow-500/20",
  "低": "bg-accent/10 text-accent border-accent/20",
};

export default function RiskPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold">风险预警</h1>
          <p className="text-sm text-muted-foreground">
            实时监控 · 自动告警 · 风险评级
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-lg bg-accent/10 px-3 py-1.5 text-sm text-accent">
          <ShieldCheck className="h-4 w-4" />
          监控中
        </div>
      </div>

      <div className="space-y-3">
        {mockAlerts.map((alert) => (
          <div
            key={alert.id}
            className="flex items-center gap-4 rounded-xl border border-border bg-card p-4"
          >
            <span
              className={`inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium ${levelColors[alert.level] ?? ""}`}
            >
              {alert.level}
            </span>
            <div className="flex-1">
              <p className="text-sm font-medium">{alert.title}</p>
              <p className="text-xs text-muted-foreground">
                {alert.station} · {alert.time}
              </p>
            </div>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </div>
        ))}
      </div>
    </div>
  );
}
