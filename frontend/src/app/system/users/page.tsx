"use client";

import { useEffect, useState, type FormEvent } from "react";
import { api, type Account } from "@/components/layout/Account";

const input = "mt-1.5 block w-full rounded-xl border border-[var(--sys-border)] bg-white px-3 py-2.5";
const primary = "rounded-xl bg-[var(--sys-icon-fill)] px-4 py-2.5 text-sm font-medium text-white disabled:opacity-50";

export default function UsersPage() {
  const [users, setUsers] = useState<Account[]>([]);
  const [edit, setEdit] = useState<Account | "new">();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function refresh() {
    setUsers(await api<Account[]>("/admin/users"));
  }
  useEffect(() => { refresh().catch(err => setError(err.message)); }, []);

  async function save(path: string, method: string, data: object) {
    setError("");
    setBusy(true);
    try {
      await api(path, method, data);
      setEdit(undefined);
      await refresh();
    } catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!edit) return;
    const data = Object.fromEntries(new FormData(event.currentTarget));
    if (!data.password) delete data.password;
    if (edit === "new") void save("/admin/users", "POST", data);
    else void save("/admin/users/" + edit.id, "PATCH", data);
  }

  return <section className="space-y-6 text-sm text-[var(--sys-body)]">
    <header className="flex flex-wrap items-center justify-between gap-4">
      <div><h1 className="text-2xl font-semibold text-[var(--sys-ink)]">用户管理</h1>
        <p className="mt-2 text-[var(--sys-muted)]">共 {users.length} 个账号 · 停用账号或重置密码后，已登录的设备需要重新登录。</p></div>
      <button className={primary} onClick={() => { setError(""); setEdit("new"); }}>新建用户</button>
    </header>
    {error && !edit && <p role="alert" className="text-red-700">{error}</p>}
    <div className="overflow-auto rounded-2xl border border-[var(--sys-border)] bg-white">
      <table className="w-full whitespace-nowrap text-left [&_td]:p-4 [&_th]:p-4">
        <thead className="bg-[var(--sys-panel-bg)] text-xs"><tr>{["姓名 / 账号","部门","角色","最近登录","状态","操作"].map(k => <th key={k}>{k}</th>)}</tr></thead>
        <tbody>{users.map(row => <tr key={row.id} className="border-t border-[var(--sys-border)]">
          <td><strong>{row.display_name}</strong><p className="text-xs text-[var(--sys-muted)]">{row.username}</p></td>
          <td>{row.department || "—"}</td><td>{row.role === "admin" ? "管理员" : "普通用户"}</td>
          <td>{row.last_login ? new Date(row.last_login).toLocaleString("zh-CN") : "尚未登录"}</td>
          <td className={row.enabled ? "text-teal-700" : "text-red-700"}>{row.enabled ? "正常" : "已停用"}</td>
          <td>{row.role === "user" && <div className="flex gap-4 text-[var(--sys-icon-fill)]">
            <button onClick={() => { setError(""); setEdit(row); }}>编辑 / 重置密码</button>
            <button disabled={busy} onClick={() => {
              if (row.enabled && !window.confirm(`确定停用 ${row.username}？`)) return;
              void save("/admin/users/" + row.id, "PATCH", { enabled: !row.enabled });
            }}>{row.enabled ? "停用" : "启用"}</button>
          </div>}</td>
        </tr>)}</tbody>
      </table>
    </div>
    {edit && <div className="fixed inset-0 z-50 grid place-items-center overflow-auto bg-black/25 p-4">
      <form role="dialog" aria-label="账号信息" onSubmit={submit} className="w-full max-w-md space-y-4 rounded-2xl bg-white p-7 shadow-xl">
        <h2 className="text-lg font-semibold">{edit === "new" ? "新建普通用户" : "编辑用户"}</h2>
        <label className="block">用户名<input name="username" required maxLength={64} className={input} disabled={edit !== "new"} defaultValue={edit === "new" ? "" : edit.username} /></label>
        <label className="block">姓名<input name="display_name" required maxLength={64} className={input} defaultValue={edit === "new" ? "" : edit.display_name} /></label>
        <label className="block">部门<input name="department" maxLength={64} className={input} defaultValue={edit === "new" ? "" : edit.department} /></label>
        <label className="block">{edit === "new" ? "初始密码（至少 10 位）" : "重置密码（留空保持不变）"}
          <input name="password" type="password" autoComplete="new-password" required={edit === "new"} minLength={10} maxLength={128} className={input} /></label>
        {error && <p role="alert" className="text-red-700">{error}</p>}
        <div className="flex justify-end gap-5"><button type="button" onClick={() => { setEdit(undefined); setError(""); }}>取消</button><button className={primary} disabled={busy}>保存</button></div>
      </form>
    </div>}
  </section>;
}
