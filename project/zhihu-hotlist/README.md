# 热议 · 知乎热榜

Next.js App Router 全栈项目。主页从知乎开放平台获取热榜，展示标题、摘要和缩略图。知乎授权完成后，点击右上角头像即可进入个人主页。关注和创作分别按知乎返回的偏移量加载下一页。

## 本地运行

需要 Node.js 22 或更新版本。在项目目录执行：

```sh
npm ci
npm run dev
```

打开 [本地站点](http://localhost:3000)。从 `.env.example` 复制一份 `.env.local`，按需填写以下服务端变量。修改后重启服务。

| 变量 | 用途 |
| --- | --- |
| `ZHIHU_ACCESS_SECRET` | 开放平台凭证。热榜、关注和创作列表均使用它 |
| `ZHIHU_OAUTH_APP_ID` | 黑客松应用 ID，默认 `200` |
| `ZHIHU_OAUTH_APP_KEY` | 黑客松后台提供的完整 App Key |
| `ZHIHU_OAUTH_REDIRECT_URI` | 知乎登记的完整回调 URL，例如 `https://your-domain.example/api/auth/callback` |

OAuth 登录应从回调地址所在域名发起。只有知乎后台允许并登记了 localhost 回调时，才可以直接在 localhost 测试授权。授权请求和换令牌使用同一个回调地址。应用要求知乎原样回传 `state`。已知历史版本曾省略这个字段，遇到这种响应时网站会中止登录。使用应用 200 上线前请完成真实回调验收。

## 独立部署

在单个常驻 Node.js 进程中运行，使用平台的服务端环境变量配置上表凭证，并通过 HTTPS 暴露站点。

```sh
npm ci
npm run build
npm start
```

服务端直接请求知乎 HTTPS API。部署时无需知乎 CLI。OAuth 令牌保存在服务端进程内存，浏览器只持有 HttpOnly 会话标识。进程重启后需要重新登录。多实例或 Serverless 部署前，应把进程内会话替换为共享服务端存储。
