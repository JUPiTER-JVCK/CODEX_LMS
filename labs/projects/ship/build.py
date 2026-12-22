"""python3 build.py: puts the projects and a front page into the folder site/, ready to be published."""
import html
import json
import pathlib
import shutil

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{about}">
  <link rel="canonical" href="{url}">
  <style>
    :root {{ color-scheme: light dark; }}
    body {{ max-width: 44rem; margin: 3rem auto; padding: 0 1.2rem; font: 18px/1.55 system-ui; }}
    ul {{ list-style: none; padding: 0; }}
    li {{ margin: 1.6rem 0; }}
    a {{ font-weight: 600; }}
  </style>
</head>
<body>
  <main>
    <h1>{title}</h1>
    <p>{about}</p>
    <ul>
{items}
    </ul>
  </main>
</body>
</html>
"""


def build(config="projects.json", out="site"):
    config, out = pathlib.Path(config), pathlib.Path(out)
    c = json.loads(config.read_text())
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    items = []
    for p in c["projects"]:
        shutil.copytree(config.parent / p["folder"], out / p["name"], ignore=shutil.ignore_patterns("__pycache__", ".*", *p.get("leave_out", [])))
        items.append(f'      <li><a href="{html.escape(p["name"])}/">{html.escape(p["title"])}</a><br>{html.escape(p["about"])}</li>')
    text = {k: html.escape(c[k]) for k in ("title", "about", "url")}
    (out / "index.html").write_text(PAGE.format(items="\n".join(items), **text))
    return out


if __name__ == "__main__":
    print("built", build())
