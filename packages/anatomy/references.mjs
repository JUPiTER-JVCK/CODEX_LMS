// Keep destinations and their human-readable names separate from the imported filenames.
const FILE_LABEL = /\.(?:md|txt|ksy|hexpat|hexinc|url|pdf|webloc|hx|cs|c|h|cpp)`?$/i;
const TRACKING = /^(?:utm_.+|fbclid|gclid)$/i;

export function referenceKey(address) {
  const url = new URL(address);
  const host = url.hostname.replace(/^www\./, "");
  let path = url.pathname.replace(/\/+$/, "");
  for (const key of [...url.searchParams.keys()]) {
    if (TRACKING.test(key)) url.searchParams.delete(key);
  }
  if (host === "wiki.multimedia.cx" && path === "/index.php" && url.searchParams.has("title")) {
    path += "/" + encodeURIComponent(url.searchParams.get("title"));
    url.searchParams.delete("title");
  }
  if (host === "en.wikipedia.org" && path === "/wiki/AAC") path = "/wiki/Advanced_Audio_Coding";
  url.searchParams.sort();
  const route = /^#(?:\/|!\/)/.test(url.hash) ? url.hash : "";
  return host + path + url.search + route;
}

export function references(links, titles) {
  const seen = new Set();
  return links.flatMap(([name, url]) => {
    const key = referenceKey(url);
    if (seen.has(key)) return [];
    seen.add(key);
    const title = titles[url] ?? name;
    if (!title || (title === name && FILE_LABEL.test(name))) {
      throw new Error("Add a readable reference title for " + url);
    }
    return [[title, url, new URL(url).hostname.replace(/^www\./, "")]];
  });
}
