import Link from "next/link";
import { getHot, ZhihuError } from "../lib/zhihu";

const date = new Intl.DateTimeFormat("zh-CN", {
  timeZone: "Asia/Shanghai", month: "long", day: "numeric", hour: "2-digit", minute: "2-digit",
});
const authMessages = {
  state: "未能校验知乎授权回调。请重新发起登录。如果问题持续，请检查知乎是否回传 state。",
  cancelled: "知乎登录未完成，可以重新发起授权。",
  failed: "知乎登录失败，请检查应用配置或稍后重试。",
  expired: "知乎授权已失效，请重新登录。",
};

export default async function Home({ searchParams }) {
  const { auth } = await searchParams;
  let hot;
  let problem;
  try {
    hot = await getHot();
  } catch (error) {
    problem = error instanceof ZhihuError ? error.message : "暂时无法加载知乎热榜。";
  }
  return (
    <>
      <header className="page-heading">
        <div><h1>知乎热榜</h1><p>浏览知乎社区正在讨论的话题。</p></div>
        {hot && <time dateTime={new Date(hot.updatedAt).toISOString()}>
          更新于 {date.format(hot.updatedAt)}
        </time>}
      </header>
      {Object.hasOwn(authMessages, auth) && <p className="notice" role="alert">{authMessages[auth]}</p>}
      {problem ? (
        <section className="surface empty">
          <h2>暂时无法加载热榜</h2><p>{problem}</p>
          <Link className="button secondary" href={`/?retry=${Date.now()}`}>重试</Link>
        </section>
      ) : hot.items.length ? (
        <section className="surface" aria-label="热榜排行">
          <div className="list-header"><h2>话题排行</h2><span>{hot.items.length} 条话题</span></div>
          <ol className="rows">
            {hot.items.map((item) => {
              const content = (
                <>
                  <span className={item.rank < 4 ? "rank rank-top" : "rank"}>{item.rank}</span>
                  <div className="row-text">
                    <h3>{item.title}</h3>
                    {item.summary && <p className="summary">{item.summary}</p>}
                  </div>
                  {item.image && <img className="thumbnail" src={item.image} alt="" loading={item.rank < 4 ? "eager" : "lazy"} referrerPolicy="no-referrer" />}
                </>
              );
              return <li key={item.rank}>{item.url ? (
                <a className="hot-row" href={item.url} target="_blank" rel="noreferrer">{content}</a>
              ) : <div className="hot-row">{content}</div>}</li>;
            })}
          </ol>
        </section>
      ) : <section className="surface empty"><h2>当前没有热榜话题</h2><p>稍后再来查看。</p></section>}
    </>
  );
}
