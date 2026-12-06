import { getHot, ZhihuError } from "../../../lib/zhihu";

export async function GET() {
  try {
    return Response.json(await getHot(), { headers: { "Cache-Control": "no-store" } });
  } catch (error) {
    const known = error instanceof ZhihuError;
    return Response.json({ error: known ? error.message : "暂时无法加载热榜。" }, {
      status: known ? error.status : 500,
      headers: { "Cache-Control": "no-store" },
    });
  }
}
