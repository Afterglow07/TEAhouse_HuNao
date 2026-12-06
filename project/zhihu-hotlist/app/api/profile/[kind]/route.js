import { getUserList, validOffset, ZhihuError } from "../../../../lib/zhihu";
import { destroySession, readSession } from "../../../../lib/session";

export async function GET(request, { params }) {
  const headers = { "Cache-Control": "private, no-store" };
  const session = await readSession();
  if (!session) return Response.json({ error: "请先登录知乎。" }, { status: 401, headers });
  const { kind } = await params;
  if (!["followees", "contents"].includes(kind)) {
    return Response.json({ error: "该列表不存在。" }, { status: 404, headers });
  }
  const offset = request.nextUrl.searchParams.get("offset") ?? "0";
  if (!validOffset(offset)) {
    return Response.json({ error: "分页偏移量无效。" }, { status: 400, headers });
  }
  try {
    return Response.json(await getUserList(kind, offset, session.token), { headers });
  } catch (error) {
    const known = error instanceof ZhihuError;
    if (known && error.status === 401) destroySession(session.id);
    return Response.json({ error: known ? error.message : "暂时无法加载列表。" }, {
      status: known ? error.status : 500, headers,
    });
  }
}
