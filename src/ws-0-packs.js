/* Large parts of the book travel compressed in inert <script type="text/plain" id="pack-NAME"> elements (tools/build.py) and are unpacked the first time something asks. */
(function () {
  "use strict";
  // Starting the book replaces the body, so remember the elements now.
  var held = {};
  document.querySelectorAll('script[type="text/plain"][id]').forEach(function (e) { held[e.id] = e; });
  function bytes(id) {
    if (!held[id]) return null;
    var bin = atob(held[id].textContent), out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }
  function unzip(name) {
    var data = bytes("pack-" + name);
    if (!data) return Promise.reject(new Error("this copy of the book has no " + name + " pack"));
    if (!("DecompressionStream" in window)) return Promise.reject(new Error("this browser cannot unpack it"));
    return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip")));
  }
  var text = {}, raw = {};
  /** The unpacked text of a pack. */
  window.__pack = function (name) { return text[name] || (text[name] = Promise.resolve(unzip(name)).then(function (r) { return r.text(); })); };
  /** The unpacked bytes of a pack. */
  window.__packBytes = function (name) { return raw[name] || (raw[name] = Promise.resolve(unzip(name)).then(function (r) { return r.arrayBuffer(); })); };
  /** The bytes of an element that holds plain base64, such as a poster. */
  window.__embedded = bytes;
})();
