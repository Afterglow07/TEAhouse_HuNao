"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { destroySession, sessionCookie } from "../lib/session";

export async function logout() {
  const jar = await cookies();
  destroySession(jar.get(sessionCookie)?.value);
  jar.delete(sessionCookie);
  redirect("/");
}
