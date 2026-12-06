import "server-only";
import { randomBytes, timingSafeEqual } from "node:crypto";
import { cookies } from "next/headers";

export const stateCookie = "xh_state";
export const sessionCookie = "xh_session";
const sessions = globalThis.zhihuHotlistSessions ??= new Map();

export function nonce() {
  return randomBytes(32).toString("base64url");
}

export function matchesState(expected, actual) {
  return typeof expected === "string" && typeof actual === "string" &&
    /^[\w-]{43}$/.test(expected) && /^[\w-]{43}$/.test(actual) &&
    timingSafeEqual(Buffer.from(expected), Buffer.from(actual));
}

export function cookieOptions(secure, maxAge) {
  return { httpOnly: true, secure, sameSite: "lax", path: "/", maxAge };
}

export function createSession(value) {
  const now = Date.now();
  for (const [key, session] of sessions) {
    if (session.expiresAt <= now) sessions.delete(key);
  }
  if (sessions.size >= 5000) throw new Error("Session capacity reached");
  const id = nonce();
  sessions.set(id, value);
  return id;
}

export function destroySession(id) {
  sessions.delete(id);
}

export async function readSession() {
  const id = (await cookies()).get(sessionCookie)?.value;
  const session = sessions.get(id);
  if (!session || session.expiresAt <= Date.now()) {
    destroySession(id);
    return null;
  }
  return { id, ...session };
}
