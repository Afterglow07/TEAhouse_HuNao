"use client";

import { useState } from "react";
import Avatar from "../avatar";

const types = { answer: "回答", article: "文章", zvideo: "视频", pin: "想法", question: "提问" };
const formatDate = new Intl.DateTimeFormat("zh-CN", { dateStyle: "medium", timeZone: "Asia/Shanghai" });
const number = new Intl.NumberFormat("zh-CN");

function Entry({ kind, item }) {
  const isContent = kind === "contents";
  const title = isContent ? item.title : item.name;
  const date = Number.isFinite(item.createdAt) ? new Date(item.createdAt * 1000) : null;
  const detail = isContent ? item.summary : item.headline;
  return (
    <li className="profile-row">
      {!isContent && <Avatar name={title} src={item.avatar} />}
      <div className="row-text">
        <h3>{item.url ? <a href={item.url} target="_blank" rel="noreferrer">{title}</a> : title}</h3>
        {detail && <p className="summary">{detail}</p>}
        <div className="meta">
          {isContent ? (
            <>
              <span>{types[item.type] || "创作"}</span>
              {date && !Number.isNaN(date.getTime()) && <span>{formatDate.format(date)}</span>}
              {Number.isFinite(item.likes) && <span>{number.format(item.likes)} 赞同</span>}
              {Number.isFinite(item.comments) && <span>{number.format(item.comments)} 评论</span>}
            </>
          ) : Number.isFinite(item.followers) && <span>{number.format(item.followers)} 粉丝</span>}
        </div>
      </div>
    </li>
  );
}

export default function ProfileList({ kind, title, initial }) {
  const [list, setList] = useState(initial.data);
  const [error, setError] = useState(initial.error);
  const [expired, setExpired] = useState(initial.expired);
  const [loading, setLoading] = useState(false);
  const offset = list ? list.nextOffset : "0";

  async function load() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch(`/api/profile/${kind}?offset=${encodeURIComponent(offset)}`);
      const page = await response.json();
      if (!response.ok) {
        if (response.status === 401) setExpired(true);
        throw new Error(page.error || "无法加载列表。");
      }
      setList((previous) => ({ ...page, items: [...(previous?.items ?? []), ...page.items] }));
    } catch (failure) {
      setError(failure.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="surface profile-panel" aria-labelledby={kind}>
      <div className="list-header">
        <h2 id={kind}>{title}</h2>
        {Number.isFinite(list?.total) && <span>共 {number.format(list.total)} 项</span>}
      </div>
      {list?.items.length > 0 && (
        <ul className="rows" aria-live="polite">
          {list.items.map((item, index) => <Entry kind={kind} item={item} key={index} />)}
        </ul>
      )}
      {list?.items.length === 0 && <p className="panel-note">没有可显示的{title}记录。</p>}
      {error && <p className="panel-note" role="alert">{error}</p>}
      {expired ? (
        <div className="panel-action"><a href="/api/auth/login" className="button secondary">重新登录</a></div>
      ) : offset !== null && (
        <div className="panel-action">
          <button className="button secondary" onClick={load} disabled={loading} type="button">
            {loading ? "正在加载…" : error ? "重试" : "加载更多"}
          </button>
        </div>
      )}
    </section>
  );
}
