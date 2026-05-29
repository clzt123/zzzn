import {
  AlertTriangle,
  CheckCircle2,
  Gauge,
  TrendingDown,
} from "lucide-react";

const kpis = [
  { label: "今日良率", value: "98.7%", delta: "+0.3%", icon: Gauge },
  {
    label: "活跃风险",
    value: "3",
    delta: "-2 vs 上周",
    icon: AlertTriangle,
  },
  {
    label: "RCA 完成",
    value: "12",
    delta: "本周",
    icon: CheckCircle2,
  },
  {
    label: "缺陷趋势",
    value: "下降",
    delta: "-15% MoM",
    icon: TrendingDown,
  },
];

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold">仪表板</h1>
        <p className="text-sm text-muted-foreground">
          龙华厂区 · 制程质量总览
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {kpis.map(({ label, value, delta, icon: Icon }) => (
          <div
            key={label}
            className="rounded-xl border border-border bg-card p-5"
          >
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                <Icon className="h-5 w-5 text-primary" />
              </div>
              <div>
                <p className="text-xs text-muted-foreground">{label}</p>
                <p className="text-2xl font-bold tracking-tight">{value}</p>
                <p className="text-xs text-accent">{delta}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="rounded-xl border border-border bg-card p-6">
        <h2 className="mb-4 text-sm font-semibold">质量趋势图</h2>
        <div className="flex h-64 items-center justify-center text-sm text-muted-foreground">
          Recharts 图表区域 — 需要从 API 获取实时数据
        </div>
      </div>
    </div>
  );
}
