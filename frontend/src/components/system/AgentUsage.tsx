"use client";

import { useEffect, useState } from "react";
import { api } from "@/components/layout/Account";
import type { AgentStep } from "@/lib/agentProgress";

const names: Record<string,string> = {
  data_question: "精准问数", qa: "智能问答", report: "事件报告", competitor_report: "竞品报告",
  insight: "情景洞察", market_report: "市场摘要", product_report: "产品摘要", sales_report: "销售摘要",
};
const statuses: Record<string,string> = {
  answered: "已回答", completed: "已完成", generated: "已生成", running: "执行中", failed: "失败",
  needs_clarification: "待补充", no_data: "暂无数据", insufficient_data: "证据不足", partial: "部分完成",
};
type Run = {
  id: number; display_name: string; username: string; department: string; started_at: string;
  status: string; capability: string; question: string; elapsed_ms: number | null;
};
type Usage = {
  total: number; people: number; failed: number; avg_ms: number | null;
  groups: { capability: string; total: number }[]; rows: Run[];
};
const seconds = (ms: number | null) => ms == null ? "—" : (ms / 1000).toFixed(1) + " 秒";

export function AgentUsage({ stats = false }: { stats?: boolean }) {
  const [filter, setFilter] = useState(new URLSearchParams());
  const [usage, setUsage] = useState<Usage>();
  const [error, setError] = useState("");
  const [detail, setDetail] = useState<Run & { steps: AgentStep[]; answer: string }>();
  const offset = Number(filter.get("offset") || 0);
  useEffect(() => {
    let ignore = false;
    setError("");
    setUsage(undefined);
    api<Usage>("/admin/runs?" + filter).then(data => { if (!ignore) setUsage(data); })
      .catch(err => { if (!ignore) setError(err.message); });
    return () => { ignore = true; };
  }, [filter]);
  function page(value: number) {
    const next = new URLSearchParams(filter);
    next.set("offset", String(value));
    setFilter(next);
  }
  async function open(item: Run) {
    try {
      const info = await api<{steps: AgentStep[]; answer: string}>("/admin/runs/" + item.id);
      setDetail({ ...item, ...info });
    } catch (err) { setError((err as Error).message); }
  }

  return <section className="space-y-5 text-sm text-[var(--sys-body)]">
    <h1 className="text-2xl font-semibold text-[var(--sys-ink)]">Agent 使用{stats ? "统计" : "记录"}</h1>
    <form onSubmit={event => {
      event.preventDefault();
      const params = new URLSearchParams();
      new FormData(event.currentTarget).forEach((value, key) => { if (value) params.set(key, String(value)); });
      setFilter(params);
    }} className="flex flex-wrap items-center gap-3 [&_input]:rounded-xl [&_input]:border [&_input]:px-3 [&_input]:py-2 [&_select]:rounded-xl [&_select]:border [&_select]:px-3 [&_select]:py-2">
      <input name="q" placeholder="用户名、姓名或部门" />
      <select name="capability" aria-label="Agent 类型"><option value="">全部 Agent</option>{Object.entries(names).map(([k,v]) => <option key={k} value={k}>{v}</option>)}</select>
      <select name="status" aria-label="状态"><option value="">全部状态</option>{Object.entries(statuses).map(([k,v]) => <option key={k} value={k}>{v}</option>)}</select>
      <input name="start" type="date" aria-label="开始日期" />至<input name="end" type="date" aria-label="结束日期" />
      <button className="rounded-xl bg-[var(--sys-icon-fill)] px-5 py-2 text-white">查询</button>
    </form>
    {error && <p role="alert" className="text-red-700">{error}</p>}
    {!usage && !error && <p>加载中…</p>}
    {usage && (stats ? <div className="rounded-2xl border border-[var(--sys-border)] bg-white p-6">
      <dl className="grid grid-cols-2 gap-6 border-b pb-6 lg:grid-cols-4">
        {[["调用次数", usage.total], ["使用人数", usage.people], ["平均耗时", seconds(usage.avg_ms)], ["失败次数", usage.failed]].map(([k,v]) =>
          <div key={k}><dt>{k}</dt><dd className="mt-2 text-2xl font-semibold tabular-nums">{v}</dd></div>)}
      </dl>
      <h2 className="my-6 font-semibold">各 Agent 调用占比</h2>
      {!usage.total && <p>当前范围暂无记录</p>}
      {usage.groups.map(g => <div key={g.capability} className="mb-5 flex items-center gap-4">
        <span className="w-20">{names[g.capability] ?? g.capability}</span>
        <div className="h-2 flex-1 rounded-full bg-[var(--sys-panel-bg)]"><div className="h-full rounded-full bg-[var(--sys-icon-fill)]" style={{ width: g.total / usage.total * 100 + "%" }} /></div>
        <span className="w-28 text-right tabular-nums">{g.total} 次 · {(100 * g.total / usage.total).toFixed(1)}%</span>
      </div>)}
    </div> : <>
      <div className="overflow-auto rounded-2xl border border-[var(--sys-border)] bg-white">
        <table className="w-full text-left [&_td]:p-4 [&_th]:p-4">
          <thead className="whitespace-nowrap bg-[var(--sys-panel-bg)] text-xs"><tr>{["时间","用户","Agent","问题 / 事件","耗时","状态","操作"].map(k => <th key={k}>{k}</th>)}</tr></thead>
          <tbody>{usage.rows.map(row => <tr key={row.id} className="border-t border-[var(--sys-border)]">
            <td>{new Date(row.started_at).toLocaleString("zh-CN")}</td><td>{row.display_name}<div className="text-xs">{row.username} · {row.department}</div></td>
            <td>{names[row.capability] ?? row.capability}</td><td className="max-w-xs truncate">{row.question}</td>
            <td>{seconds(row.elapsed_ms)}</td><td>{statuses[row.status] ?? row.status}</td>
            <td><button className="whitespace-nowrap font-medium text-[var(--sys-icon-fill)]" onClick={() => open(row)}>查看详情</button></td>
          </tr>)}</tbody>
        </table>
      </div>
      <div className="flex justify-end gap-5">共 {usage.total} 条
        <button className="disabled:opacity-40" disabled={!offset} onClick={() => page(offset - 20)}>上一页</button>
        <button className="disabled:opacity-40" disabled={offset + 20 >= usage.total} onClick={() => page(offset + 20)}>下一页</button>
      </div>
    </>)}
    {detail && <div className="fixed inset-0 z-50 grid place-items-center bg-black/25 p-4">
      <section role="dialog" aria-label="执行详情" className="max-h-[85vh] w-full max-w-2xl space-y-4 overflow-y-auto rounded-2xl bg-white p-7">
        <header className="flex justify-between"><strong>{detail.display_name} · {names[detail.capability]} · {seconds(detail.elapsed_ms)}</strong><button onClick={() => setDetail(undefined)}>关闭</button></header>
        <p className="whitespace-pre-wrap break-words rounded-xl bg-[var(--sys-panel-bg)] p-4">{detail.question}</p>
        <ol>{detail.steps.map((step,i) => <li key={i} className="py-1">{i+1}. {step.label} {step.tool} {step.detail} · {seconds(step.elapsed_ms ?? null)} {step.status === "failed" && "失败"}</li>)}</ol>
        <p className="whitespace-pre-wrap break-words leading-7">{detail.answer || "暂无回答"}</p>
      </section>
    </div>}
  </section>;
}
