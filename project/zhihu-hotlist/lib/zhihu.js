import "server-only";

const developer = "https://developer.zhihu.com";
const oauth = "https://openapi.zhihu.com";
let hotCache;
let hotRequest;

export class ZhihuError extends Error {
  constructor(message, status = 502) {
    super(message);
    this.status = status;
  }
}

export function safeUrl(value, image = false) {
  try {
    const url = new URL(value);
    const domain = image ? "zhimg.com" : "zhihu.com";
    if (url.protocol === "https:" && !url.username && !url.password &&
        (url.hostname === domain || url.hostname.endsWith("." + domain))) {
      return url.href;
    }
  } catch {}
  return "";
}

export function oauthConfig() {
  const appId = process.env.ZHIHU_OAUTH_APP_ID || "200";
  const key = process.env.ZHIHU_OAUTH_APP_KEY;
  const redirect = process.env.ZHIHU_OAUTH_REDIRECT_URI;
  if (!key || !redirect) throw new ZhihuError("知乎登录尚未配置。", 503);
  let callback;
  try {
    callback = new URL(redirect);
  } catch {
    throw new ZhihuError("知乎回调地址格式无效。", 503);
  }
  if (callback.username || callback.password || callback.hash ||
      callback.pathname !== "/api/auth/callback" ||
      (callback.protocol !== "https:" &&
       !(callback.protocol === "http:" && ["localhost", "127.0.0.1"].includes(callback.hostname)))) {
    throw new ZhihuError("知乎回调地址必须指向本站回调路由。", 503);
  }
  return { appId, key, redirect, callback };
}

export function authorizeUrl(state, config) {
  const url = new URL("/authorize", oauth);
  url.search = new URLSearchParams({
    app_id: config.appId, redirect_uri: config.redirect, response_type: "code", state,
  });
  return url;
}

async function requestJson(url, options = {}) {
  let response;
  let body;
  try {
    response = await fetch(url, {
      ...options, cache: "no-store", redirect: "error", signal: AbortSignal.timeout(10_000),
    });
    if (response.status === 401 || response.status === 403) {
      throw new ZhihuError("知乎拒绝了本次授权请求。", 401);
    }
    if (response.status === 429) throw new ZhihuError("知乎接口暂时达到调用上限。", 429);
    if (!response.ok) throw new ZhihuError("知乎接口暂时不可用。");
    body = JSON.parse(await response.text(), (key, value, context) =>
      key === "uid" && typeof value === "number" ? context.source : value);
  } catch (error) {
    if (error instanceof ZhihuError) throw error;
    throw new ZhihuError("无法读取知乎接口响应，请稍后重试。");
  }
  if (!body || typeof body !== "object") throw new ZhihuError("知乎接口返回了无效数据。");
  return body;
}

async function developerData(path, params, userToken) {
  const secret = process.env.ZHIHU_ACCESS_SECRET;
  if (!secret) throw new ZhihuError("服务端尚未配置知乎 Access Secret。", 503);
  const url = new URL(path, developer);
  url.search = new URLSearchParams(params);
  const headers = {
    Authorization: "Bearer " + secret,
    "X-Request-Timestamp": String(Math.floor(Date.now() / 1000)),
    "Content-Type": "application/json",
  };
  if (userToken) headers["X-OAuth-Token"] = userToken;
  let body;
  try {
    body = await requestJson(url, { headers });
  } catch (error) {
    if (error instanceof ZhihuError && error.status === 401 && !userToken) {
      throw new ZhihuError("热榜服务的知乎凭证无效。", 503);
    }
    throw error;
  }
  if (body.Code === 20001) {
    throw new ZhihuError(
      userToken ? "知乎授权已失效，请重新登录。" : "热榜服务的知乎凭证无效。",
      userToken ? 401 : 503,
    );
  }
  if ([30001, 30002].includes(body.Code)) throw new ZhihuError("知乎接口暂时达到调用上限。", 429);
  if (body.Code !== 0 || !Array.isArray(body.Data?.Items)) {
    throw new ZhihuError("知乎接口返回了无效列表。");
  }
  return body.Data;
}

export async function getHot() {
  if (hotCache && Date.now() - hotCache.updatedAt < 120_000) return hotCache;
  if (!hotRequest) {
    hotRequest = developerData("/api/v1/content/hot_list", { Limit: "30" })
      .then((data) => {
        hotCache = {
          updatedAt: Date.now(),
          items: data.Items.map((item, index) => ({
            rank: index + 1,
            title: item.Title || "知乎热榜话题",
            summary: item.Summary || "",
            url: safeUrl(item.Url),
            image: safeUrl(item.ThumbnailUrl, true),
          })),
        };
        return hotCache;
      })
      .finally(() => { hotRequest = undefined; });
  }
  return hotRequest;
}

export async function exchangeCode(code, config) {
  const response = await requestJson(new URL("/access_token", oauth), {
    method: "POST",
    body: new URLSearchParams({
      app_id: config.appId, app_key: config.key, redirect_uri: config.redirect,
      grant_type: "authorization_code", code,
    }),
  });
  const token = response.data ?? response;
  const seconds = Number(token.expires_in);
  if (![0, 20000, undefined].includes(response.code) ||
      typeof token.access_token !== "string" || !token.access_token ||
      !Number.isSafeInteger(seconds) || seconds <= 0) {
    throw new ZhihuError("知乎没有返回有效的访问令牌。");
  }
  return { token: token.access_token, expiresAt: Date.now() + Math.min(seconds, 86_400) * 1000 };
}

export async function getIdentity(token) {
  const response = await requestJson(new URL("/user", oauth), {
    headers: { Authorization: "Bearer " + token },
  });
  const user = response.data ?? response;
  if (![0, 20000, undefined].includes(response.code) || !user ||
      !(typeof user.hash_id === "string" && user.hash_id.trim()) &&
      !(typeof user.uid === "string" && /^[1-9]\d*$/.test(user.uid))) {
    throw new ZhihuError("知乎未返回有效的用户身份。");
  }
  return {
    id: user.hash_id || user.uid,
    name: user.fullname || "知乎用户",
    avatar: safeUrl(user.avatar_path, true),
    headline: user.headline || "",
    description: user.description || "",
  };
}

export function validOffset(offset) {
  return typeof offset === "string" && /^\d{1,19}$/.test(offset) &&
    BigInt(offset) <= 9223372036854775807n;
}

export async function getUserList(kind, offset, token) {
  const params = { Offset: offset, Limit: "10" };
  if (kind === "contents") params.ContentType = "all";
  const data = await developerData("/api/v1/user/" + kind, params, token);
  const paging = data.Paging;
  if (typeof paging?.IsEnd !== "boolean" ||
      (!paging.IsEnd && (!validOffset(paging.NextOffset) || BigInt(paging.NextOffset) <= BigInt(offset)))) {
    throw new ZhihuError("知乎接口返回了无效分页信息。");
  }
  const items = kind === "contents"
    ? data.Items.map((item) => ({
      title: item.Title || "未命名创作", url: safeUrl(item.Url), summary: item.Summary || "",
      type: item.ContentType, createdAt: item.CreatedAt,
      likes: item.LikeCount, comments: item.CommentCount,
    }))
    : data.Items.map((item) => ({
      name: item.Fullname || "知乎用户", avatar: safeUrl(item.AvatarUrl, true),
      url: safeUrl(item.Url), headline: item.Headline || "", followers: item.FollowerCount,
    }));
  return { items, nextOffset: paging.IsEnd ? null : paging.NextOffset, total: paging.Totals };
}
