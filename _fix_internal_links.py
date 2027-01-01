#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""站内内链整改（视频四步法）：
1) 锚文本统一：指向 catalog.html 的正文链接统一为
   "53-part heavy truck transmission parts catalog"；指向 quality-warranty.html
   的统一为 "quality and warranty policy"（导航/页脚原样保留，不碰）。
2) 给 12 篇 guides 各插入一个 Related Guides 正文段（主题相近、每篇 1~2 条上下文链接），
   给 4 篇单入链孤儿页补入口；catalog.html 正文加 oem-lookup / buyer-concerns 入口。
幂等，可重复运行。"""
import re, pathlib

ROOT = pathlib.Path(__file__).parent
G = ROOT / "guides"

CAT_ANCHOR = "53-part heavy truck transmission parts catalog"
QW_ANCHOR = "quality and warranty policy"
OL_ANCHOR = "OEM part number lookup tool"

GUIDE_TITLES = {
 "buyer-concerns-truck-parts-from-china.html": "14 buyer concerns about sourcing heavy truck parts from China",
 "hard-shifting-air-valve-faults-heavy-truck.html": "how to diagnose hard shifting caused by air valves and solenoids",
 "synchronizer-grinding-diagnosis-heavy-truck.html": "diagnosing synchronizer wear behind 3rd/4th gear grinding",
 "identify-heavy-truck-transmission-before-ordering-parts.html": "how to identify a heavy truck gearbox before ordering parts",
 "import-auto-parts-from-china-checklist.html": "the checklist for importing auto parts from China",
 "kazakhstan-central-asia-zf-truck-parts.html": "the Kazakhstan and Central Asia ZF parts market report",
 "south-east-africa-truck-gearbox-parts.html": "the Southern and East Africa gearbox parts market report",
 "west-africa-heavy-truck-transmission-parts.html": "the West Africa truck transmission parts market report",
 "dubai-uae-heavy-truck-parts-wholesale.html": "the Dubai and GCC wholesale parts market report",
 "turkey-heavy-truck-transmission-parts-wholesale.html": "the Turkey heavy truck transmission parts market report",
 "zf-transmission-parts-supplier.html": "the ZF transmission parts sourcing guide",
 "wholesale-heavy-truck-transmission-parts.html": "the wholesale heavy truck transmission parts guide",
}

def link(href, anchor):
    return f'<a href="{href}">{anchor}</a>'

def rel_section(pairs):
    items = "".join(
        f"<li>{lead} {link(href, anchor)}{tail}</li>"
        for href, anchor, lead, tail in pairs
    )
    return (f'\n  <section class="gp-sec" id="related-guides">\n'
            f'    <h2>Related Guides and Tools</h2>\n    <ul>{items}</ul>\n  </section>\n')

def to_g(name):  # guides 内互链
    return f"{name}"

RELATED = {
 "wholesale-heavy-truck-transmission-parts.html": [(
    to_g("buyer-concerns-truck-parts-from-china.html"),
    GUIDE_TITLES["buyer-concerns-truck-parts-from-china.html"],
    "Before you compare suppliers, it helps to see what experienced importers worry about — start with",
    "and check your own assumptions against the list."),
  ("../catalog.html", CAT_ANCHOR, "When you are ready to shortlist part numbers, browse the", "and send the numbers that match your fleet.")],
 "zf-transmission-parts-supplier.html": [(
    to_g("kazakhstan-central-asia-zf-truck-parts.html"),
    GUIDE_TITLES["kazakhstan-central-ya-zf-truck-parts.html"] if False else GUIDE_TITLES["kazakhstan-central-asia-zf-truck-parts.html"],
    "For demand on the Eurasian corridor, our buyer research covers",
    "including which OEM numbers move in volume there."),
  ("../oem-lookup.html", OL_ANCHOR, "To check whether a specific ZF number is on our list, use the", "— exact-number matches return the part, brand and category instantly.")],
 "identify-heavy-truck-transmission-before-ordering-parts.html": [(
    to_g("hard-shifting-air-valve-faults-heavy-truck.html"),
    GUIDE_TITLES["hard-shifting-air-valve-faults-heavy-truck.html"],
    "If the complaint is hard shifting rather than an unknown gearbox, read",
    "before you order control-side parts."),
  (to_g("synchronizer-grinding-diagnosis-heavy-truck.html"),
   GUIDE_TITLES["synchronizer-grinding-diagnosis-heavy-truck.html"],
   "For grinding on specific gears, see",
   "to confirm whether the synchronizer is the actual culprit.")],
 "import-auto-parts-from-china-checklist.html": [(
    "../quality-warranty.html", QW_ANCHOR,
    "Get the defect terms in writing before paying a deposit — our",
    "states the 12/6-month coverage, claim window and replacement freight in plain language."),
  (to_g("buyer-concerns-truck-parts-from-china.html"),
   GUIDE_TITLES["buyer-concerns-truck-parts-from-china.html"],
   "The checklist answers process questions;",
   "answers the trust and payment questions buyers raise most often.")],
 "buyer-concerns-truck-parts-from-china.html": [(
    "../catalog.html", CAT_ANCHOR,
    "Every concern above is easier to verify against real stock — browse the",
    "to see the exact OEM numbers we list."),
  ("../quality-warranty.html", QW_ANCHOR, "For the defect terms themselves, read the", "before requesting a quotation.")],
 "kazakhstan-central-asia-zf-truck-parts.html": [(
    to_g("zf-transmission-parts-supplier.html"),
    GUIDE_TITLES["zf-transmission-parts-supplier.html"],
    "For the brand-level picture behind this corridor, read",
    "covering grades, authorization scope and documentation."),
  (to_g("turkey-heavy-truck-transmission-parts-wholesale.html"),
   GUIDE_TITLES["turkey-heavy-truck-transmission-parts-wholesale.html"],
   "For the western end of the Eurasian corridor, compare",
   "to see how Turkish wholesale channels differ.")],
 "turkey-heavy-truck-transmission-parts-wholesale.html": [(
    to_g("west-africa-heavy-truck-transmission-parts.html"),
    GUIDE_TITLES["west-africa-heavy-truck-transmission-parts.html"],
    "For another price-sensitive wholesale corridor, see",
    "and how consolidation works there."),
  (to_g("kazakhstan-central-asia-zf-truck-parts.html"),
   GUIDE_TITLES["kazakhstan-central-asia-zf-truck-parts.html"],
   "For the eastern corridor, our report on",
   "covers the ZF numbers that dominate that market.")],
 "dubai-uae-heavy-truck-parts-wholesale.html": [(
    to_g("wholesale-heavy-truck-transmission-parts.html"),
    GUIDE_TITLES["wholesale-heavy-truck-transmission-parts.html"],
    "For the buying mechanics behind any GCC order, start with",
    "then match it to Deira-market realities."),
  (to_g("south-east-africa-truck-gearbox-parts.html"),
   GUIDE_TITLES["south-east-africa-truck-gearbox-parts.html"],
   "For the African routes that transit the Gulf, read the report on",
   "as well."),
 ],
 "west-africa-heavy-truck-transmission-parts.html": [(
    to_g("south-east-africa-truck-gearbox-parts.html"),
    GUIDE_TITLES["south-east-africa-truck-gearbox-parts.html"],
    "For the other side of the continent, compare",
    "to see how ports and demand differ."),
  (to_g("dubai-uae-heavy-truck-parts-wholesale.html"),
   GUIDE_TITLES["dubai-uae-heavy-truck-parts-wholesale.html"],
   "Many West Africa orders consolidate through the Gulf — our report on",
   "explains that routing.")],
 "south-east-africa-truck-gearbox-parts.html": [(
    to_g("west-africa-heavy-truck-transmission-parts.html"),
    GUIDE_TITLES["west-africa-heavy-truck-transmission-parts.html"],
    "For the Atlantic-side corridor, see the report on",
    "and its differences in part mix."),
  (to_g("wholesale-heavy-truck-transmission-parts.html"),
   GUIDE_TITLES["wholesale-heavy-truck-transmission-parts.html"],
   "For the ordering mechanics themselves, read",
   "before comparing regional suppliers.")],
 "hard-shifting-air-valve-faults-heavy-truck.html": [(
    to_g("synchronizer-grinding-diagnosis-heavy-truck.html"),
    GUIDE_TITLES["synchronizer-grinding-diagnosis-heavy-truck.html"],
    "If the symptom is gear grinding rather than slow engagement, check",
    "to rule the synchronizer in or out."),
  (to_g("identify-heavy-truck-transmission-before-ordering-parts.html"),
   GUIDE_TITLES["identify-heavy-truck-transmission-before-ordering-parts.html"],
   "And before ordering any control-side part, confirm the gearbox first — see",
   "to match the number exactly.")],
 "synchronizer-grinding-diagnosis-heavy-truck.html": [(
    to_g("hard-shifting-air-valve-faults-heavy-truck.html"),
    GUIDE_TITLES["hard-shifting-air-valve-faults-heavy-truck.html"],
    "Grinding and hard shifting often travel together — the companion guide on",
    "covers the air-side causes."),
  ("../oem-lookup.html", OL_ANCHOR, "Once the diagnosis points to a synchronizer, confirm availability through the", "by entering its OEM number.")],
}

def unify_anchors(main_html):
    """正文中指向 catalog / quality-warranty 的链接锚文本统一（幂等：统一词已是目标词则不再变）。"""
    def repl_factory(target_href, anchor):
        def repl(m):
            full = m.group(0)
            return f'<a href="{target_href}">{anchor}</a>'
        return repl
    s = main_html
    s = re.sub(r'<a href="(?:\.\./)?catalog\.html"[^>]*>[^<]*(?:catalog|Catalog|CATALOG)[^<]*</a>',
               repl_factory("../catalog.html", CAT_ANCHOR), s)
    s = re.sub(r'<a href="(?:\.\./)?quality-warranty\.html"[^>]*>(?:Warranty &amp; Quality|warranty policy[^<]*|quality[^<]*)</a>',
               repl_factory("../quality-warranty.html", QW_ANCHOR), s)
    return s

changed = []

# 1) guides：插 Related 段 + 锚文本统一
for fname, pairs in RELATED.items():
    f = G / fname
    s = f.read_text(encoding="utf-8")
    if 'id="related-guides"' not in s:
        idx = s.find('<section class="gp-sec gp-next">')
        assert idx != -1, fname
        s = s[:idx] + rel_section(pairs) + s[idx:]
    # 只统一 <main> 内的锚文本
    m0, m1 = s.find("<main"), s.find("</main>")
    s = s[:m0] + unify_anchors(s[m0:m1]) + s[m1:]
    f.write_text(s, encoding="utf-8")
    changed.append(fname)

# 2) catalog.html 正文补工具页与痛点文入口
cf = ROOT / "catalog.html"
s = cf.read_text(encoding="utf-8")
m0, m1 = s.find("<main"), s.find("</main>")
main_html = s[m0:m1]
if "oem-lookup.html" not in main_html:
    anchor_txt = f'<p style="margin-top:10px">Not sure how a number maps to a gearbox? Use the {link("oem-lookup.html", OL_ANCHOR)} to check all 53 listed numbers instantly, and read {link("guides/buyer-concerns-truck-parts-from-china.html", GUIDE_TITLES["buyer-concerns-truck-parts-from-china.html"])} before comparing suppliers.</p>'
    idx = main_html.find("All 53 OEM-Numbered Parts")
    # 插在目录标题所在 section 的开头 <p> 之后：找该 h2 后第一个 </p>
    h2i = main_html.find("<h2>All 53 OEM-Numbered Parts</h2>")
    p_end = main_html.find("</p>", h2i) + 4
    main_html = main_html[:p_end] + anchor_txt + main_html[p_end:]
    s = s[:m0] + main_html + s[m1:]
    cf.write_text(s, encoding="utf-8")
    changed.append("catalog.html (+tool entry)")

print("changed:", changed)
