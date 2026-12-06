import { NextResponse } from "next/server";
import { exchangeCode, getIdentity, oauthConfig } from "../../../../lib/zhihu";
import {
  cookieOptions, createSession, destroySession, matchesState, sessionCookie, stateCookie,
} from "../../../../lib/session";

export async function GET(request) {
  let config;
  try {
    config = oauthConfig();
  } catch (error) {
    return new NextResponse(error.message, { status: 503 });
  }
  const secure = config.callback.protocol === "https:";
  const params = request.nextUrl.searchParams;
  function redirect(path) {
    const response = NextResponse.redirect(new URL(path, config.callback.origin), 303);
    response.cookies.set(stateCookie, "", cookieOptions(secure, 0));
    response.headers.set("Cache-Control", "no-store");
    response.headers.set("Referrer-Policy", "no-referrer");
    return response;
  }
  if (!matchesState(request.cookies.get(stateCookie)?.value, params.get("state"))) {
    return redirect("/?auth=state");
  }
  const code = params.get("authorization_code") ?? params.get("code");
  if (!code || code.length > 2048 || params.has("error")) return redirect("/?auth=cancelled");
  try {
    const grant = await exchangeCode(code, config);
    const user = await getIdentity(grant.token);
    destroySession(request.cookies.get(sessionCookie)?.value);
    const id = createSession({ ...grant, user });
    const response = redirect("/profile");
    response.cookies.set(sessionCookie, id, cookieOptions(
      secure, Math.ceil((grant.expiresAt - Date.now()) / 1000),
    ));
    return response;
  } catch {
    return redirect("/?auth=failed");
  }
}
