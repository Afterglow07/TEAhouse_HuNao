import { redirect } from "next/navigation";
import { logout } from "../actions";
import Avatar from "../avatar";
import { destroySession, readSession } from "../../lib/session";
import { getUserList, ZhihuError } from "../../lib/zhihu";
import ProfileList from "./lists";

export const metadata = { title: "个人主页" };

async function firstPage(kind, session) {
  try {
    return { data: await getUserList(kind, "0", session.token) };
  } catch (error) {
    const known = error instanceof ZhihuError;
    return {
      error: known ? error.message : "暂时无法加载列表。",
      expired: known && error.status === 401,
    };
  }
}

export default async function Profile() {
  const session = await readSession();
  if (!session) redirect("/");
  const { user } = session;
  const [followees, contents] = await Promise.all([
    firstPage("followees", session),
    firstPage("contents", session),
  ]);
  if (followees.expired || contents.expired) {
    destroySession(session.id);
    redirect("/?auth=expired");
  }
  return (
    <>
      <section className="profile-heading" aria-label="知乎个人信息">
        <Avatar name={user.name} src={user.avatar} large />
        <div className="identity">
          <h1>{user.name}</h1>
          {user.headline && <p>{user.headline}</p>}
          {user.description && user.description !== user.headline && <p>{user.description}</p>}
        </div>
        <form action={logout}><button type="submit" className="button secondary">退出登录</button></form>
      </section>
      <div className="profile-grid">
        <ProfileList kind="followees" title="关注的人" initial={followees} />
        <ProfileList kind="contents" title="创作" initial={contents} />
      </div>
    </>
  );
}
