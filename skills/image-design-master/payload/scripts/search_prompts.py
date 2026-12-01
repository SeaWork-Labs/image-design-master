#!/usr/bin/env python3
"""GPT-Image2 prompt studio — 本地检索工具（仅用标准库）。

用法：
  stats                                          数据概览
  templates [--category KEY] [--style S] [--scene S] [--json]
                                                 列出 22 套模板
  template <id|anchor|中文名> [--lang zh|en]     输出单个模板的正文+元数据
  search <关键词...> [--category C] [--style S] [--scene S]
                  [--limit N] [--full] [--json]  检索 541 个案例
  case <id>                                      输出指定案例的完整 prompt
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "references", "style-library.json")
CASES = os.path.join(ROOT, "references", "cases.json")
TEMPLATES_MD = os.path.join(ROOT, "references", "templates.md")


def load():
    missing = [p for p in (LIB, CASES) if not os.path.exists(p)]
    if missing:
        sys.exit("数据文件缺失：" + "、".join(missing) + "\n请检查 references/ 目录是否完整。")
    with open(LIB, encoding="utf-8") as fh:
        lib = json.load(fh)
    with open(CASES, encoding="utf-8") as fh:
        data = json.load(fh)
    cases = data["cases"] if isinstance(data, dict) else data
    return lib, cases


def pick(value, lang="zh"):
    """双语字段取值：{"en":..., "zh":...} -> 指定语言。"""
    if isinstance(value, dict) and ("zh" in value or "en" in value):
        return value.get(lang) or value.get("zh") or value.get("en") or ""
    return value


def listed(value, lang="zh"):
    v = pick(value, lang)
    if isinstance(v, list):
        return " / ".join(str(x) for x in v)
    return str(v or "")


def alias_map(lib):
    """中英文标签 -> 数据里的英文 value，支持 --category 海报 这类中文输入。"""
    m = {}
    for group in ("categories", "styles", "scenes"):
        for item in lib.get(group, []):
            value = item.get("value") or pick(item.get("title"))
            if not value:
                continue
            keys = [item.get("id"), item.get("value"),
                    pick(item.get("title"), "zh"), pick(item.get("title"), "en")]
            for key in keys:
                if key:
                    m[str(key).strip().lower()] = value
            for kw in item.get("keywords") or []:
                m.setdefault(str(kw).strip().lower(), value)
    return m


def normalize(needle, aliases):
    if not needle:
        return None
    return str(aliases.get(needle.strip().lower(), needle)).lower()


def matches(values, needle, aliases):
    """values 是数据里的英文数组/字符串，needle 可能是中文。"""
    want = normalize(needle, aliases)
    hay = [str(v).lower() for v in (values if isinstance(values, (list, tuple)) else [values])]
    return any(want in h for h in hay)


def template_body(anchor):
    """按 <a name="tpl-xxx"></a> 从 templates.md 抽取正文。"""
    if not os.path.exists(TEMPLATES_MD):
        return ""
    with open(TEMPLATES_MD, encoding="utf-8") as fh:
        text = fh.read()
    marks = [(m.group(1), m.start()) for m in re.finditer(r'<a name="([^"]+)"></a>', text)]
    for i, (name, pos) in enumerate(marks):
        if name == anchor:
            end = marks[i + 1][1] if i + 1 < len(marks) else len(text)
            return text[pos:end].strip()
    return ""


def resolve(needle, templates):
    """按 id / anchor / 中英文标题匹配模板。"""
    key = needle.strip().lower()
    for t in templates:
        if key in (str(t.get("id", "")).lower(), str(t.get("anchor", "")).lower()):
            return t
    for t in templates:
        title = t.get("title") or {}
        hay = " ".join(str(title.get(k, "")) for k in ("zh", "en")).lower()
        if key in hay:
            return t
    for t in templates:
        if key in str(t.get("tags", "")).lower() or key in str(t.get("category", "")).lower():
            return t
    return None


def label(item, lang="zh"):
    """标签展示：中文名与英文 value 不同时并列显示。"""
    zh = pick(item.get("title"), "zh")
    value = item.get("value", "")
    if zh and value and zh != value:
        return f"{zh}({value})"
    return zh or value


def cmd_stats(lib, cases, args):
    print(f"仓库        : {lib.get('repository', '-')}")
    print(f"库版本      : {lib.get('version', '-')}")
    print(f"模板        : {len(lib.get('templates', []))} 套")
    print(f"分类        : {len(lib.get('categories', []))} 个")
    print(f"风格标签    : {len(lib.get('styles', []))} 个")
    print(f"场景标签    : {len(lib.get('scenes', []))} 个")
    print(f"案例        : {len(cases)} 条（均带完整 prompt）")
    print()
    print("分类清单：")
    for c in lib.get("categories", []):
        print(f"  {label(c):<28} → 模板锚点 #{c.get('templateAnchor')}")
    print()
    print("风格标签：" + "、".join(label(s) for s in lib.get("styles", [])))
    print("场景标签：" + "、".join(label(s) for s in lib.get("scenes", [])))


def cmd_templates(lib, cases, args):
    items = lib.get("templates", [])
    aliases = alias_map(lib)
    if args.category:
        items = [t for t in items if matches(t.get("category"), args.category, aliases)]
    if args.style:
        items = [t for t in items if matches(t.get("styles"), args.style, aliases)]
    if args.scene:
        items = [t for t in items if matches(t.get("scenes"), args.scene, aliases)]
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return
    if not items:
        print("没有匹配的模板。用 `templates` 不带条件查看全部。")
        return
    print(f"共 {len(items)} 套模板（`template <id>` 取正文）：\n")
    for t in items:
        title = t.get("title") or {}
        print(f"· {t.get('id')}")
        print(f"  {title.get('zh','')} / {title.get('en','')}")
        print(f"  分类 {t.get('category')} | 风格 {', '.join(t.get('styles', []))}"
              f" | 场景 {', '.join(t.get('scenes', []))}")
        print(f"  标签 {', '.join(t.get('tags', []))} | 案例 {', '.join('#'+str(c) for c in t.get('exampleCases', []))}")
        print(f"  适用 {pick(t.get('useWhen'))}")
        print()


def cmd_template(lib, cases, args):
    t = resolve(args.needle, lib.get("templates", []))
    if not t:
        print(f"没找到模板：{args.needle}", file=sys.stderr)
        sys.exit(1)
    title = t.get("title") or {}
    print(f"# {title.get('zh','')} / {title.get('en','')}")
    print(f"id={t.get('id')}  anchor=#{t.get('anchor')}  分类={t.get('category')}")
    print(f"风格={'、'.join(t.get('styles', []))}  场景={'、'.join(t.get('scenes', []))}")
    print(f"标签={'、'.join(t.get('tags', []))}  案例={', '.join('#'+str(c) for c in t.get('exampleCases', []))}")
    print()
    print(f"适用场景：{pick(t.get('useWhen'))}")
    print()
    print("结构化要点：")
    for g in pick(t.get("guidance")) or []:
        print(f"  - {g}")
    print("避坑：")
    for p in pick(t.get("pitfalls")) or []:
        print(f"  - {p}")
    print()
    body = template_body(t.get("anchor", ""))
    if body:
        print("─" * 60)
        print("templates.md 正文：")
        print()
        print(body)
    print()
    print("─" * 60)
    print("参考案例 prompt（用 `case <id>` 取全文）：")
    for cid in t.get("exampleCases", []):
        hit = next((c for c in cases if c.get("id") == cid), None)
        if hit:
            print(f"  #{cid} {hit.get('title','')}")
            print(f"      {hit.get('prompt','')[:160].replace(chr(10),' ')}…")


def cmd_search(lib, cases, args):
    terms = [w.lower() for w in args.query if w.strip()]
    aliases = alias_map(lib)
    pool = cases
    if args.category:
        pool = [c for c in pool if matches(c.get("category"), args.category, aliases)]
    if args.style:
        pool = [c for c in pool if matches(c.get("styles") or [], args.style, aliases)]
    if args.scene:
        pool = [c for c in pool if matches(c.get("scenes") or [], args.scene, aliases)]

    scored = []
    for c in pool:
        blob = " ".join([str(c.get("title", "")), str(c.get("category", "")),
                         " ".join(c.get("styles") or []), " ".join(c.get("scenes") or []),
                         str(c.get("prompt", ""))]).lower()
        score = 0
        for term in terms:
            n = blob.count(term)
            if not n:
                score = 0
                break
            score += n
            if term in str(c.get("title", "")).lower():
                score += 5
        if terms and not score:
            continue
        scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    top = scored[: args.limit]

    if args.json:
        print(json.dumps([c for _, c in top], ensure_ascii=False, indent=2))
        return
    if not top:
        print("没有命中。试试更宽的关键词，或去掉 --category/--style/--scene 过滤。")
        return
    print(f"命中 {len(scored)} 条，显示前 {len(top)} 条"
          f"（`case <id>` 取完整 prompt）：\n")
    for score, c in top:
        print(f"#{c.get('id')} [{c.get('category')}] {c.get('title','')}")
        print(f"   风格={','.join(c.get('styles') or [])} 场景={','.join(c.get('scenes') or [])}")
        body = c.get("prompt", "")
        print(f"   {(body if args.full else body[:260]).replace(chr(10),' ')}")
        print()


def cmd_case(lib, cases, args):
    c = next((x for x in cases if str(x.get("id")) == str(args.id)), None)
    if not c:
        print(f"没找到案例 #{args.id}", file=sys.stderr)
        sys.exit(1)
    print(f"#{c.get('id')} {c.get('title','')}")
    print(f"分类={c.get('category')} 风格={','.join(c.get('styles') or [])}"
          f" 场景={','.join(c.get('scenes') or [])}")
    print(f"原图={c.get('image','')}")
    print(f"来源={c.get('sourceUrl','')}")
    print()
    print(c.get("prompt", ""))


def main():
    ap = argparse.ArgumentParser(description="GPT-Image2 style library 本地检索")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats").set_defaults(fn=cmd_stats)

    p = sub.add_parser("templates")
    p.add_argument("--category")
    p.add_argument("--style")
    p.add_argument("--scene")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_templates)

    p = sub.add_parser("template")
    p.add_argument("needle")
    p.add_argument("--lang", default="zh", choices=["zh", "en"])
    p.set_defaults(fn=cmd_template)

    p = sub.add_parser("search")
    p.add_argument("query", nargs="*")
    p.add_argument("--category")
    p.add_argument("--style")
    p.add_argument("--scene")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--full", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_search)

    p = sub.add_parser("case")
    p.add_argument("id")
    p.set_defaults(fn=cmd_case)

    args = ap.parse_args()
    lib, cases = load()
    args.fn(lib, cases, args)


if __name__ == "__main__":
    main()
