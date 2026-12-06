import { NextResponse } from "next/server";
import { authorizeUrl, oauthConfig } from "../../../../lib/zhihu";
import { cookieOptions, nonce, stateCookie } from "../../../../lib/session";

export async function GET(request) {
  let config;
  try {
    config = oauthConfig();
  } catch (error) {
    return new NextResponse(error.message, {
      status: 503, headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" },
    });
  }
  if (request.headers.get("host") !== config.callback.host &&
      request.nextUrl.host !== config.callback.host) {
    return new NextResponse("请从登记回调地址所在域名打开本站后再登录。", { status: 400 });
  }
  const state = nonce();
  const response = NextResponse.redirect(authorizeUrl(state, config));
  response.headers.set("Cache-Control", "no-store");
  response.cookies.set(stateCookie, state, cookieOptions(config.callback.protocol === "https:", 600));
  return response;
}
