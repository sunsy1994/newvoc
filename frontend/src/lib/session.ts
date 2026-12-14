import { cookies } from "next/headers";

export function sessionHeaders() {
  const token = cookies().get("autovoc_session")?.value;
  return { cookie: token ? `autovoc_session=${encodeURIComponent(token)}` : "" };
}
