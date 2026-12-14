import { useEffect, useState } from "react";
import { Pencil, Trash2 } from "lucide-react";

import { api } from "@/components/layout/Account";

type Conversation = { id: number; title: string; updated_at: string };

export function ConversationHistory({ current, select }: {
  current?: number;
  select: (id?: number) => Promise<void>;
}) {
  const [items, setItems] = useState<Conversation[]>([]);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState("");
  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    try { await action(); } catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  }
  useEffect(() => {
    void run(async () => setItems(await api<Conversation[]>("/conversations")));
  }, []);

  function rename(item: Conversation) {
    const title = window.prompt("对话标题", item.title)?.trim();
    if (!title || title === item.title) return;
    void run(async () => {
      await api("/conversations/" + item.id, "PATCH", { title });
      setItems(items.map(row => row.id === item.id ? { ...row, title } : row));
    });
  }

  function remove(item: Conversation) {
    if (!window.confirm("从个人历史中删除此对话？管理员仍可查看使用记录。")) return;
    void run(async () => {
      await api("/conversations/" + item.id, "DELETE");
      setItems(items.filter(row => row.id !== item.id));
      if (item.id === current) await select();
    });
  }

  return <fieldset disabled={busy} className="mt-5 min-h-0 overflow-y-auto text-left text-sm text-[var(--sys-body)]">
    {error && <p role="alert" className="text-red-700">{error}</p>}
    {!items.length && !error && <p className="py-6 text-center">{busy ? "加载中…" : "还没有历史对话"}</p>}
    {items.map(item => (
      <div key={item.id} className={`mb-1 flex items-center gap-1 rounded-xl px-3 py-2.5 hover:bg-[var(--sys-panel-bg)] ${item.id === current ? "bg-[var(--theme-selected-bg)]" : ""}`}>
        <button className="min-w-0 flex-1 text-left" onClick={() => run(() => select(item.id))}>
          <span className="block truncate font-medium">{item.title}</span>
          <time className="text-xs text-[var(--sys-muted)]">{new Date(item.updated_at).toLocaleString("zh-CN")}</time>
        </button>
        <button className="p-2" aria-label="重命名" onClick={() => rename(item)}><Pencil size={14} /></button>
        <button className="p-2 hover:text-red-700" aria-label="删除对话" onClick={() => remove(item)}><Trash2 size={14} /></button>
      </div>
    ))}
  </fieldset>;
}
