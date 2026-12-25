"""Write preview/index.html: README.md laid out the way GitHub does it, next to the README it replaced."""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def readme(path):
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    return text.replace('src="images/', 'src="../images/')


def table(m):
    """the one Markdown table of the old README"""
    rows = [r.strip().strip("|").split("|") for r in m[0].strip().split("\n")]

    def cell(c):
        c = re.sub(r"`(.+?)`", r"<code>\1</code>", c.strip())
        c = re.sub(r"\*\*\[(.+?)\]\((.+?)\)\*\*", r'<b><a href="\2">\1</a></b>', c)
        return re.sub(r"\*(.+?)\*", r"<i>\1</i>", c)
    line = lambda tag, r: "<tr>" + "".join(f"<{tag}>{cell(c)}</{tag}>" for c in r) + "</tr>"
    return "<table>" + line("th", rows[0]) + "".join(line("td", r) for r in rows[2:]) + "</table>"


new = readme(ROOT / "README.md").replace("#user-content-", "#")          # GitHub adds that prefix to every anchor
old = readme(HERE / "readme-old.md")
old = re.sub(r'<a name="[^"]*"></a>', "", old)
old = re.sub(r'href="#[^"]*"', "", old)
old = re.sub(r"(^\|.*\n?)+", table, old, flags=re.M)
old = re.sub(r"^(I’m .*)$", lambda m: "<p>" + re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", m[1]) + "</p>", old, flags=re.M)
(HERE.parent / "index.html").write_text('''<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview README Metaphor</title>
<style>
  :root { color-scheme: dark; --bg: #0d1117; --fg: #e6edf3; --line: #30363d; --bar: #010409; --hot: #f0f6fc; --hotfg: #0d1117; --link: #4493f8; }
  body.light { color-scheme: light; --bg: #ffffff; --fg: #1f2328; --line: #d1d9e0; --bar: #f6f8fa; --hot: #1f2328; --hotfg: #ffffff; --link: #0969da; }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.5 -apple-system, "Segoe UI", system-ui, sans-serif; }
  .bar { position: sticky; top: 0; z-index: 2; display: flex; flex-wrap: wrap; gap: 8px 20px; justify-content: center; padding: 10px 16px; background: var(--bar); border-bottom: 1px solid var(--line); }
  .set { display: flex; border: 1px solid var(--line); border-radius: 6px; overflow: hidden; }
  .set button { min-height: 36px; padding: 0 16px; border: 0; background: transparent; color: inherit; font: inherit; font-size: 15px; cursor: pointer; }
  .set button + button { border-left: 1px solid var(--line); }
  .set button[aria-pressed="true"] { background: var(--hot); color: var(--hotfg); font-weight: 600; }
  .set button:focus-visible { outline: 2px solid var(--link); outline-offset: -2px; }
  main { width: min(846px, 100% - 32px); margin: 24px auto 80px; }
  body.phone main { width: 308px; }
  a { color: var(--link); }
  p { margin: 0 0 16px; }
  img { max-width: 100%; }
  details { margin-bottom: 16px; }
  summary { cursor: pointer; }
  table { border-collapse: collapse; display: block; overflow: auto; } th, td { border: 1px solid var(--line); padding: 6px 13px; }
  body:not(.was) .old, body.was .new { display: none; }
</style>
</head>
<body>
<div class="bar">
  <div class="set" role="group" aria-label="Phiên bản"><button type="button" data-k="was" data-v="0" aria-pressed="true">Bản mới</button><button type="button" data-k="was" data-v="1" aria-pressed="false">Bản cũ</button></div>
  <div class="set" role="group" aria-label="Độ rộng"><button type="button" data-k="phone" data-v="0" aria-pressed="true">Desktop</button><button type="button" data-k="phone" data-v="1" aria-pressed="false">Điện thoại</button></div>
  <div class="set" role="group" aria-label="Nền GitHub"><button type="button" data-k="light" data-v="0" aria-pressed="true">Nền tối</button><button type="button" data-k="light" data-v="1" aria-pressed="false">Nền sáng</button></div>
</div>
<main>
<div class="new">
''' + new + '''
</div>
<div class="old">
''' + old + '''
</div>
</main>
<script>
  for (const b of document.querySelectorAll('.set button')) b.onclick = () => {
    document.body.classList.toggle(b.dataset.k, b.dataset.v === '1');
    for (const s of b.parentElement.children) s.setAttribute('aria-pressed', s === b);
  };
</script>
</body>
</html>
''', encoding="utf-8", newline="\n")
