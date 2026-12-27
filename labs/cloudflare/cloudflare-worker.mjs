// Local Worker for the four-request cache project. Wrangler 4.177.0.
// /page returns page body. /item fetches the origin. Neither path says where the answer came from.
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const cache = caches.default;
    const hit = await cache.match(request);
    if (hit) return hit;

    let response;
    if (url.pathname === '/page') {
      response = new Response('page body', {
        headers: { 'Content-Type': 'text/plain', 'Cache-Control': 'max-age=60' },
      });
    } else if (url.pathname === '/item') {
      const origin = await fetch('http://127.0.0.1:8798/item');
      const body = await origin.text();
      response = new Response(body, {
        headers: { 'Content-Type': 'text/plain', 'Cache-Control': 'max-age=60' },
      });
    } else {
      return new Response('missing', { status: 404 });
    }
    ctx.waitUntil(cache.put(request, response.clone()));
    return response;
  },
};
