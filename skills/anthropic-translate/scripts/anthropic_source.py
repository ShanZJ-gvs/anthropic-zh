"""Read the public research team feeds and turn one article into ordered Markdown blocks."""

import json
import re
import subprocess
from html import escape
from urllib.parse import urljoin, urlsplit

SITE = "https://www.anthropic.com"
FEED = SITE + "/engineering"
SLUG = r"[A-Za-z0-9][A-Za-z0-9_-]*"
CATEGORIES = ("engineering", "alignment", "science", "economics",
              "frontier-red-team", "interpretability", "societal-impacts")
FEEDS = {c: SITE + "/research/team/" + c for c in CATEGORIES}
FEEDS["engineering"] = FEED
FEEDS["science"] = SITE + "/science"


def team_category(teams):
    names = {re.sub(r"\s+", "-", t.get("title", "").strip().casefold()) for t in teams or []}
    for category in CATEGORIES:
        if category in names:
            return category
    raise ValueError("官网未标注支持的研究栏目，请人工核对。")


def page_url(value):
    u = urlsplit(value)
    if u.scheme != "https" or u.netloc.lower() not in ("www.anthropic.com", "anthropic.com"):
        raise ValueError("请使用 Anthropic 官网的 HTTPS 链接。")
    path = u.path.rstrip("/")
    if path in ("", "/research"):
        return SITE + "/research"
    for category, feed in FEEDS.items():
        if path in (urlsplit(feed).path, "/research/team/" + category):
            return feed
    match = re.fullmatch(r"/(?:engineering|research)/(" + SLUG + ")", path)
    if not match:
        raise ValueError("只支持已配置的研究栏目及官网研究文章。")
    return SITE + "/research/" + match[1]


def read_page(url):
    # Only the fixed feed, its public pagination and validated article paths are requested.
    command = ["curl", "-q", "--proto", "=https", "-fsS", "--connect-timeout", "12",
               "--max-time", "45", "--retry", "2", "--retry-all-errors", "--", url]
    return subprocess.run(command, check=True, capture_output=True).stdout.decode("utf-8")


def payloads(html):
    """Read JSON from Next's embedded page data. Never run page scripts."""
    chunks = []
    for raw in re.findall(r'<script\b[^>]*>\s*self\.__next_f\.push\((.*?)\);?\s*</script>', html, re.S):
        part = json.loads(raw)
        if part[0] == 1 and isinstance(part[1], str):
            chunks.append(part[1])
    if not chunks:
        raise ValueError("官网页面没有可识别的文章数据，请核对网页或改用可读原文。")
    return "".join(chunks)


def objects(data, key):
    decoder = json.JSONDecoder()
    for match in re.finditer('"' + key + r'":(?=\{)', data):
        try:
            yield decoder.raw_decode(data, match.end())[0]
        except ValueError:
            continue


def catalog(category="engineering"):
    if category not in CATEGORIES:
        raise ValueError("未知栏目。")
    data = payloads(read_page(FEEDS[category]))
    page = next((p for p in objects(data, "initialPage") if p.get("posts")), None)
    if not page:
        raise ValueError("未找到指定栏目目录。")
    total = re.search(r'"articleCount":(\d+),"initialPage":', data)
    articles, linked = {}, set()
    for n in range(1, 51):
        if n > 1:
            page = json.loads(read_page(f"{SITE}/listing/team-{category}/default/{n}"))
        before = len(articles) + len(linked)
        for post in page["posts"]:
            if not post.get("slug") and post.get("linkedUrl"):
                linked.add(post["linkedUrl"])
                continue
            slug = (post.get("slug") or {}).get("current", "")
            if not re.fullmatch(SLUG, slug):
                raise ValueError("无法识别的文章路径。")
            articles[slug.casefold()] = dict(slug=slug, category=category, date=post["publishedOn"][:10],
                                  title=post["title"].strip(), url=SITE + "/research/" + slug)
        if not page["hasNextPage"]:
            break
        if len(articles) + len(linked) == before:
            raise ValueError("目录翻页未得到新文章，请核对官网分页。")
    else:
        raise ValueError("目录翻页异常。")
    count = len(articles) + len(linked)
    if total and count != int(total[1]):
        raise ValueError(f"只取得 {count}/{total[1]} 篇，不能视为完整目录。")
    if linked:
        print(f"{category}：另有 {len(linked)} 个非研究文章链接，已排除并需人工处理。")
    return sorted(articles.values(), key=lambda a: a["date"], reverse=True)


def resolve_text(data, article):
    # React Flight can store long text separately as a byte-length-prefixed record.
    raw = data.encode()
    def resolve(value):
        if isinstance(value, dict):
            return {k: resolve(v) for k, v in value.items()}
        if isinstance(value, list):
            return [resolve(v) for v in value]
        if isinstance(value, str) and value.startswith("$$"):
            return value[1:]
        if isinstance(value, str) and re.fullmatch(r"\$[a-f0-9]+", value):
            match = re.search(rb"(?:^|\n)" + value[1:].encode() + rb":T([0-9a-f]+),", raw)
            if match:
                return raw[match.end():match.end() + int(match[1], 16)].decode()
        return value
    return resolve(article)


def link(url, base):
    url = urljoin(base, url.strip())
    if urlsplit(url).scheme not in ("https", "http", "mailto"):
        raise ValueError("请人工核对不可识别的文章链接。")
    return url.replace(" ", "%20").replace("(", "%28").replace(")", "%29")


def internal_href(entry):
    # Sanity internalLink 注释没有 href，目标由 reference 的栏目和 slug 构成，
    # 或直接指向 fileAsset 中的文件。
    asset = entry.get("fileAsset") or {}
    if isinstance(asset.get("url"), str) and asset["url"].startswith("https://"):
        return asset["url"]
    ref = entry.get("reference") or {}
    url = entry.get("linkedUrl") or ref.get("linkedUrl")
    slug = ref.get("slug")
    if not url and slug and re.fullmatch(SLUG, slug) and ref.get("articleType") in ("research", "engineering"):
        url = f"{SITE}/{ref['articleType']}/{slug}"
    return url


def text_span(block, base):
    defs = {d["_key"]: d for d in block.get("markDefs") or []}
    result = []
    for span in block["children"]:
        if span["_type"] != "span":
            raise ValueError(f"需要核对行内元素 {span['_type']}，未生成不完整译稿。")
        raw = span.get("text", "").replace("\u00a0", " ")
        if not raw.strip():
            result.append(raw)
            continue
        marks = span.get("marks", [])
        if "code" in marks:
            sep = "``" if "`" in raw else "`"
            word = sep + raw.strip() + sep
        else:
            word = escape(raw.strip(), quote=False)
        for mark in marks:
            if mark in defs:
                entry = defs[mark]
                href = entry.get("href") or (
                    internal_href(entry) if entry.get("_type") == "internalLink" else None)
                if not href:
                    raise ValueError(f"需要核对文章注释 {entry.get('_type')}。")
                word = f"[{word}]({link(href, base)})"
            elif mark in ("strong", "em", "strike-through"):
                sign = {"strong": "**", "em": "*", "strike-through": "~~"}[mark]
                word = sign + word + sign
            elif mark in ("sup", "sub", "footnoteSup"):
                mark = "sup" if mark == "footnoteSup" else mark
                word = f"<{mark}>{word}</{mark}>"
            elif mark not in ("code", "underline"):
                raise ValueError(f"需要核对行内标记 {mark}。")
        result.append(raw[:len(raw)-len(raw.lstrip())] + word + raw[len(raw.rstrip()):])
    return "".join(result).strip()


def table_md(table, base):
    lines = []
    width = max(len(row["cells"]) for row in table["rows"])
    for row in table["rows"]:
        cells = []
        for cell in row["cells"]:
            fragments = []
            for b in cell.get("content") or []:
                if b.get("_type") != "block":
                    raise ValueError("表格中有特殊内容，需核对原文。")
                fragments.append(("• " if b.get("listItem") else "") + text_span(b, base))
            cells.append("<br>".join(fragments).replace("\n", "<br>").replace("|", r"\|"))
        cells.extend([""] * (width - len(cells)))
        lines.append("| " + " | ".join(cells) + " |")
    lines.insert(1, "|" + " --- |" * width)
    return "\n".join(lines)


def blocks(article, base):
    items = []
    def add(kind, en, **fields):
        if en and en.strip():
            node = dict(kind=kind, en=en, **fields)
            if kind not in ("image", "code"):
                node["id"] = f"p{len(items):03d}"
            items.append(node)

    def content(rows):
        number = 0
        for b in rows:
            kind = b["_type"]
            number = number + 1 if b.get("listItem") == "number" else 0
            if kind == "block":
                style = b.get("style") or "normal"
                if b.get("listItem"):
                    prefix = (max(1, b.get("level") or 1) - 1) * "    "
                    prefix += f"{number}. " if number else "- "
                    add("list", text_span(b, base), prefix=prefix)
                elif style in ("normal", "blockquote", "footnote", "h1", "h2", "h3", "h4", "h5", "h6"):
                    add(style, text_span(b, base))
                else:
                    raise ValueError(f"正文样式未识别 {style}。")
            elif kind == "codeBlock":
                code = b["code"]
                fence = "`" * max(3, 1 + max(map(len, re.findall("`+", code)), default=0))
                lang = b.get("language") or ""
                if not re.fullmatch(r"[\w.+-]*", lang):
                    lang = ""
                add("code", f"{fence}{lang}\n{code}" + ("" if code.endswith("\n") else "\n") + fence)
            elif kind == "image":
                alt = (b.get("description") or "").strip().replace("]", r"\]").replace("\n", " ")
                add("image", f"![{alt}]({link(b['url'], base)})")
            elif kind == "table":
                add("h4", b.get("title"))
                add("table", table_md(b, base))
            elif kind == "divider":
                add("code", "---")
            else:
                raise ValueError(f"需要核对特殊内容 {kind}，未自动跳过。")
            if kind in ("image", "codeBlock", "table"):
                caption = b.get("caption")
                if b.get("captionLabel"):
                    add("caption", b["captionLabel"])
                if isinstance(caption, list):
                    content(caption)
                elif caption:
                    add("caption", caption)

    add("title", article["title"])
    content(article["body"])
    ack = article.get("acknowledgments") or {}
    for name, rows in (("Acknowledgments", ack.get("acknowledgements")),
                       ("Footnotes", article.get("footnotesBody"))):
        if rows:
            if not any(x["kind"].startswith("h") and x["en"].lower() == name.lower() for x in items):
                add("h2", name)
            content(rows)
    if len(items) < 2 or items[0]["kind"] != "title":
        raise ValueError("没有取得完整正文。")
    return items


def article_metadata(url):
    url = page_url(url)
    data = payloads(read_page(url))
    slug = url.rsplit("/", 1)[1]
    article = next((a for a in objects(data, "article") if a.get("body")
                    and a.get("slug", {}).get("current") == slug), None)
    if not article:
        raise ValueError("没有取得对应文章。请核对官网链接和页面结构。")
    category = team_category(article.get("teams"))
    article = resolve_text(data, article)
    authors = [a.get("name") for a in article.get("authors") or [] if a.get("name")]
    return dict(slug=slug, url=url, category=category, date=article["publishedOn"][:10],
                authors=authors, title=article["title"]), article


def article_source(url):
    metadata, article = article_metadata(url)
    return dict(metadata, blocks=blocks(article, metadata["url"]))
