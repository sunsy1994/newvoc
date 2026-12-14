export function statusLabel(status: string) {
  return { uploaded: "待执行", running: "运行中", success: "成功", failed: "失败" }[status] ?? status;
}

export function statusClass(status: string) {
  if (status === "success") return "bg-[var(--theme-status-bg)] text-[#0f9695]";
  if (status === "failed") return "bg-[#fff0f0] text-[#d94a4a]";
  if (status === "running") return "bg-[var(--theme-soft-panel)] text-[var(--voc-chart-5)]";
  return "bg-[var(--sys-icon-bg)] text-[var(--sys-icon-fill)]";
}
