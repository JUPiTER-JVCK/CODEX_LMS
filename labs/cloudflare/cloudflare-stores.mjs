// Reads one KV value, one D1 row and one R2 object. Local Wrangler only.
export default {
  async fetch(request, env) {
    const note = await env.NOTES.get('greeting');
    const row = await env.DB.prepare('SELECT body FROM notes WHERE id = 1').first();
    const file = await env.FILES.get('note.txt');
    const body = file ? await file.text() : 'missing';
    const text = 'kv ' + note + '\nd1 ' + (row && row.body) + '\nr2 ' + body.trim() + '\n';
    return new Response(text, { headers: { 'Content-Type': 'text/plain' } });
  },
};
