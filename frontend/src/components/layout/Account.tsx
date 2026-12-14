"use client";

import { createContext, useContext, useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { usePathname } from "next/navigation";
import { ChevronDown, KeyRound, LogOut, UserRound } from "lucide-react";

export type Account = {
  id: number;
  username: string;
  display_name: string;
  department: string;
  role: "user" | "admin";
  enabled: boolean;
  last_login: string | null;
};

const AccountContext = createContext<Account | null>(null);
export const useAccount = () => useContext(AccountContext);

export async function api<T>(path: string, method = "GET", data?: unknown): Promise<T> {
  const response = await fetch("/api" + path, {
    method, cache: "no-store",
    headers: { "Content-Type": "application/json" },
    body: data === undefined ? undefined : JSON.stringify(data),
  });
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    if (response.status === 401 && path !== "/auth/login") location.replace("/auto-voc");
    throw new Error(typeof result?.detail === "string" ? result.detail : "服务暂时不可用，请稍后重试");
  }
  return result;
}

function resetSession() {
  const channel = new BroadcastChannel("autovoc-account");
  channel.postMessage("changed");
  channel.close();
  window.location.replace("/auto-voc");
}

const input = "mt-2 w-full rounded-xl border border-[var(--sys-border)] bg-white px-4 py-3 text-sm text-[var(--sys-ink)] focus:outline-[var(--sys-icon-fill)]";

function PasswordForm({ change = false }: { change?: boolean }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      await api(change ? "/auth/password" : "/auth/login", "POST", Object.fromEntries(new FormData(event.currentTarget)));
      resetSession();
    } catch (err) {
      setError((err as Error).message);
      setBusy(false);
    }
  }
  return <form className="space-y-5 text-left text-sm text-[var(--sys-body)]" onSubmit={submit}>
    <label className="block">{change ? "当前密码" : "用户名"}
      <input className={input} name={change ? "current" : "username"} autoComplete={change ? "current-password" : "username"} type={change ? "password" : "text"} required />
    </label>
    <label className="block">{change ? "新密码（至少 10 位）" : "密码"}
      <input className={input} name="password" type="password" minLength={change ? 10 : 1} maxLength={128} required autoComplete={change ? "new-password" : "current-password"} />
    </label>
    {error && <p role="alert" className="text-red-700">{error}</p>}
    <button disabled={busy} className="w-full rounded-xl bg-[var(--sys-icon-fill)] py-3 font-medium text-white disabled:opacity-60">
      {busy ? "请稍候…" : change ? "修改并重新登录" : "登录"}
    </button>
  </form>;
}

export function AccountGate({ account, children }: { account: Account | null; children: ReactNode }) {
  const path = usePathname();
  useEffect(() => {
    const channel = new BroadcastChannel("autovoc-account");
    channel.onmessage = () => location.replace("/auto-voc");
    const verify = async () => {
      if (document.hidden || !account) return;
      const current = await api<Account>("/auth/me").catch(() => null);
      if (current && current.id !== account.id) window.location.reload();
    };
    window.addEventListener("pageshow", verify);
    document.addEventListener("visibilitychange", verify);
    const interval = window.setInterval(verify, 60000);
    return () => {
      channel.close();
      window.removeEventListener("pageshow", verify);
      document.removeEventListener("visibilitychange", verify);
      window.clearInterval(interval);
    };
  }, [account]);
  if (!account) return (
    <main className="grid min-h-[100dvh] place-items-center bg-[var(--sys-page)] px-4">
      <section className="w-full max-w-[420px] rounded-[26px] border border-[var(--sys-border)] bg-white p-8 shadow-[var(--sys-shell-shadow)] sm:p-10">
        <div className="flex items-center gap-3 font-semibold text-[var(--sys-ink)]"><span className="grid h-10 w-10 place-items-center rounded-xl bg-[var(--sys-icon-fill)] text-white">A</span>AutoVOC</div>
        <h1 className="mb-7 mt-9 text-2xl font-semibold text-[var(--sys-ink)]">登录工作空间</h1>
        <PasswordForm />
        <p className="mt-6 text-xs leading-5 text-[var(--sys-muted)]">请联系管理员开通账号。管理员可查看 AI 提问、回答和执行记录。</p>
      </section>
    </main>
  );
  const allowed = path === "/" || path === "/auto-voc" || path.startsWith("/voc/");
  if (account.role !== "admin" && !allowed) return <main className="p-10">此页面仅限管理员。<a className="underline" href="/auto-voc">返回首页</a></main>;
  return <AccountContext.Provider value={account}>{children}</AccountContext.Provider>;
}

export function AccountMenu() {
  const account = useAccount();
  const menu = useRef<HTMLDetailsElement>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    function closeOutside(event: PointerEvent) {
      if (menu.current?.open && !menu.current.contains(event.target as Node)) menu.current.open = false;
    }
    document.addEventListener("pointerdown", closeOutside);
    return () => document.removeEventListener("pointerdown", closeOutside);
  }, []);

  if (!account) return null;
  return (
    <div className="mb-4 flex justify-end text-sm text-[var(--sys-body)]">
      <details ref={menu} className="group relative" onKeyDown={event => {
        if (event.key === "Escape") {
          event.currentTarget.open = false;
          event.currentTarget.querySelector("summary")?.focus();
        }
      }}>
        <summary className="flex cursor-pointer list-none items-center gap-2 rounded-full border border-[var(--sys-border)] bg-white py-1 pl-1 pr-3 hover:bg-[var(--sys-panel-bg)] [&::-webkit-details-marker]:hidden">
          <span className="grid h-7 w-7 place-items-center rounded-full bg-[var(--theme-primary-soft)] text-[var(--sys-icon-fill)]"><UserRound size={16} /></span>
          <span className="max-w-[30vw] truncate font-medium sm:max-w-40">{account.display_name}</span>
          <ChevronDown size={14} className="group-open:rotate-180" />
        </summary>
        <div className="absolute right-0 top-full z-50 mt-2 w-44 rounded-2xl border border-[var(--sys-border)] bg-white p-1.5 shadow-lg">
          <button className="flex w-full items-center gap-2 rounded-xl px-3 py-2.5 hover:bg-[var(--sys-panel-bg)]" onClick={() => {
            if (menu.current) menu.current.open = false;
            setEditing(true);
            dialog.current?.showModal();
          }}><KeyRound size={16} />修改密码</button>
          <button className="flex w-full items-center gap-2 rounded-xl px-3 py-2.5 hover:bg-[var(--sys-panel-bg)]" onClick={() => api("/auth/logout", "POST").then(resetSession).catch(e => setError(e.message))}>
            <LogOut size={16} />退出登录
          </button>
          {error && <p role="alert" className="p-2 text-xs text-red-700">{error}</p>}
        </div>
      </details>
      <dialog ref={dialog} aria-label="修改密码" className="m-auto w-[calc(100%-2rem)] max-w-sm rounded-2xl bg-white p-6 backdrop:bg-black/25" onClose={() => setEditing(false)}>
        <div className="mb-5 flex justify-between"><h2 className="text-base font-semibold">修改密码</h2><button onClick={() => dialog.current?.close()}>取消</button></div>
        {editing && <PasswordForm change />}
      </dialog>
    </div>
  );
}
