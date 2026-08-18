// Cloudflare Pages Functions 代理: 转发请求到币安 API
// 部署为 Pages Functions 后: https://<project>.pages.dev/api/v3/ping → api.binance.com/api/v3/ping
export async function onRequest(context) {
  const { request } = context;
  const url = new URL(request.url);
  const target = "https://api.binance.com" + url.pathname + url.search;
  const headers = new Headers(request.headers);
  headers.delete("host");
  headers.delete("cf-connecting-ip");
  headers.delete("cf-ipcountry");
  headers.delete("cf-ray");
  headers.delete("cf-visitor");
  const body = request.method === "GET" ? undefined : await request.text();
  try {
    const resp = await fetch(target, { method: request.method, headers, body });
    return new Response(resp.body, {
      status: resp.status,
      headers: { "Content-Type": resp.headers.get("Content-Type") || "application/json" }
    });
  } catch (e) {
    return new Response(JSON.stringify({ error: String(e) }), { status: 502 });
  }
}
