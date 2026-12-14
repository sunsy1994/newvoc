import type { Metadata } from "next";

import { AppShell } from "@/components/layout/AppShell";

import { AccountGate } from "@/components/layout/Account";
import { serverApiBaseUrl } from "@/config/navigation";
import { sessionHeaders } from "@/lib/session";

import "./globals.css";

export const metadata: Metadata = {
  title: "AutoVOC",
  description: "VOC event intelligence dashboard",
};

export default async function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  const headers = sessionHeaders();
  const account = headers.cookie
    ? await fetch(`${serverApiBaseUrl}/auth/me`, { headers, cache: "no-store" })
        .then(response => response.ok ? response.json() : null).catch(() => null)
    : null;
  return (
    <html lang="zh-CN">
      <body>
        <AccountGate account={account}><AppShell>{children}</AppShell></AccountGate>
      </body>
    </html>
  );
}
