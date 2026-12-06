import Link from "next/link";
import { readSession } from "../lib/session";
import Avatar from "./avatar";
import "./styles.css";

export const metadata = {
  title: { default: "知乎热榜 · 热议", template: "%s · 热议" },
  description: "浏览知乎当前热榜，登录后查看自己的关注和创作。",
  referrer: "no-referrer",
};

export default async function Layout({ children }) {
  const session = await readSession();
  const user = session?.user;
  return (
    <html lang="zh-CN">
      <body>
        <header className="site-header">
          <div className="frame header-inner">
            <Link href="/" className="brand" aria-label="热议首页">
              <span className="mark" aria-hidden="true"><i /><i /><i /></span>热议
            </Link>
            <nav aria-label="主导航"><Link href="/">知乎热榜</Link></nav>
            {user ? (
              <Link href="/profile" className="account" aria-label={`打开 ${user.name} 的个人页`}>
                <span>{user.name}</span><Avatar name={user.name} src={user.avatar} />
              </Link>
            ) : <a className="button primary" href="/api/auth/login">知乎登录</a>}
          </div>
        </header>
        <main className="frame main">{children}</main>
        <footer className="frame footer">数据来源于知乎开放平台</footer>
      </body>
    </html>
  );
}
