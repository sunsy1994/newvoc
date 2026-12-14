import { Check, ChevronDown, CircleAlert, Loader2 } from "lucide-react";

import type { AgentProgress } from "@/lib/agentProgress";

function duration(ms: number) {
  return ms < 100 ? "<0.1 秒" : `${(ms / 1000).toFixed(1)} 秒`;
}

export function AgentTimeline({ progress, active = false, failed = false }: {
  progress: AgentProgress;
  active?: boolean;
  failed?: boolean;
}) {
  const { steps, elapsedMs } = progress;
  const current = steps[steps.length - 1];
  if (!current) return null;
  const incomplete = failed || current.status === "failed";
  const summary = active ? current.label : incomplete ? "执行未完成" : current.node === "clarify" ? "等待补充信息" : "执行过程";

  return (
    <details open={active} className="group mb-2 min-w-0 text-xs text-[var(--sys-muted)]">
      <summary className="flex cursor-pointer list-none items-center gap-2 rounded-lg py-1.5 focus-visible:outline-offset-2 [&::-webkit-details-marker]:hidden">
        {active ? <Loader2 className="h-4 w-4 shrink-0 text-[var(--sys-icon-fill)] motion-safe:animate-spin" /> :
          incomplete ? <CircleAlert className="h-4 w-4 text-[var(--theme-negative)]" /> : <Check className="h-4 w-4 text-[var(--sys-icon-fill)]" />}
        <span role="status" className="font-medium text-[var(--sys-body)]">{summary}</span>
        <span className="whitespace-nowrap tabular-nums">{active ? `第 ${steps.length} 步` : `${steps.length} 步`}{elapsedMs != null && ` · ${duration(elapsedMs)}`}</span>
        <ChevronDown className="h-3.5 w-3.5 shrink-0 group-open:rotate-180" />
      </summary>
      <ol className="ml-2 mt-1 border-l border-[var(--sys-border)] pl-4">
        {steps.map((step, index) => {
          const running = step.status === "running" && active;
          const error = step.status === "failed" || (step.status === "running" && !active);
          return (
            <li key={index} className="relative py-1.5">
              <span className={`absolute -left-[25px] top-1.5 grid h-4 w-4 place-items-center rounded-full text-[10px] font-semibold ${running ? "bg-[var(--sys-icon-fill)] text-white" : "bg-[var(--theme-primary-soft)] text-[var(--sys-icon-fill)]"}`}>{index + 1}</span>
              <div className="flex items-center justify-between gap-2">
                <span className={running ? "font-semibold text-[var(--sys-icon-fill)]" : "text-[var(--sys-body)]"}>{step.label}</span>
                <span className="shrink-0 tabular-nums">{error ? <span className="text-[var(--theme-negative)]">未完成</span> : running ? "进行中" : step.elapsed_ms != null && duration(step.elapsed_ms)}</span>
              </div>
              {step.tool && <div className="mt-1 flex flex-wrap items-center gap-x-2 text-[11px]"><code>{step.tool}</code>{step.detail}</div>}
            </li>
          );
        })}
      </ol>
    </details>
  );
}
