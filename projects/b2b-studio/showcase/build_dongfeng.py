#!/usr/bin/env python3
"""Dongfeng pitch pages + email drafts (owner 4 Dec 2026).
  dongfeng     Dongfeng Motor international: ONE private page in English with a 中文 version (zh.html), EN | 中文 switch in the nav,
               all 11 model films; email draft in English with a Chinese paragraph, to the official addresses on Dongfeng's own sites.
  dongfeng_mk  ABC Brother DOOEL Skopje (official importer, dongfeng.mk): private page in Macedonian with the 8 models sold in MK.
Same page engine as the other pitches (cut/new_pitches.py -> cut/pitch_v3.build); copy and film titles from dongfeng_pitch.json.
  PITCH_FIN=<dir with <film>_16x9.mp4 and <film>_9x16.mp4> python3 build_dongfeng.py [dongfeng] [dongfeng_mk]
Pages go to /dev/shm/pub/<token>/, emails to <scratchpad>/email_new/. Tokens and recipients never enter the repo; nothing is sent here."""
import os, sys, json, shutil, subprocess, re
sys.path.insert(0, "/a0/usr/projects/vast/projects/b2b-studio/cut")
import new_pitches as N
HERE = os.path.dirname(os.path.abspath(__file__)); S = N.S
D = json.load(open(f"{HERE}/dongfeng_pitch.json", encoding="utf-8")); FILM = {f["id"]: f for f in D["films"]}
FIN = os.environ.get("PITCH_FIN", f"{S}/showcase_cut")
os.environ.setdefault("POSTER_SS", "7")   # posters and email thumbnails on the car shot (shot 1 is landscape), checked on all 22 cuts

# Chinese offer block (prices come from launch/site_work/prices_by_lang.json "zh", the international price list)
N.OFFER_TXT["zh"] = dict(eb="合作方案", pil="试点影片", pild="1部 20–30 秒影片，16:9 + 9:16，配乐、标志、行动号召", hot="最常选择", lan="新车上市",
    land="主影片 45–60 秒 + 3 部广告片 + 10 部社交短片", mon="每月内容", mond="每月 6–8 部新短片，至少 3 个月", mo="月",
    head="适合汽车品牌的方案", terms="交付：关键画面确认后 7–10 天 · 2 轮修改 · 使用权：网站、社交媒体、展厅屏幕与车展（电视与付费投放另议）· 每部影片均标注为AI生成",
    pk=dict(b4=("车型延时影片", "每个项目", "从生产线到交付，您的车型一步步呈现，附贵司标志。"),
            b5=("季度营销活动", "每次活动", "品牌广告片、工厂或产品影片，以及用于车展和新车上市的短片。")))

# Macedonian offer: an automotive card for the importer (the MK base list has no b4 text)
N.OFFER_TXT["mk"] = dict(N.OFFER_TXT["mk"], pk=dict(N.OFFER_TXT["mk"]["pk"], b4=("Филм за нов модел", "по проект",
    "Најава и презентација на нов модел во салонот: главен филм, вертикална верзија и кратки клипови за мрежи.")))

UI = {
 "en": dict(lead="BIG DOGMA · AI STUDIO | MK. Concept films of your cars, made with AI from your official photos, without a shoot.",
            pts=["One concept film for each model", "16:9 for showrooms and the web, 9:16 for social", "The offer as a PDF"],
            nav=[["films", "Films"], ["offer", "Offer"], ["dl", "Download"], ["bd", "BD gallery"]], c_e="Offer",
            h1="Concept films for <em>{c}</em>", sub="Everything on this page is made with AI specially for you.", sub_ns="Everything on this page is made with AI specially for you.",
            f_h="{n} films for {c}", f_p="Every film in 16:9 for showrooms, motor shows and the web, and natively in 9:16 for Reels, TikTok and Stories.",
            f_p_nv="Every film in 16:9 for showrooms, motor shows and the web.", end_p="Online. Tell us what you think and we will show you the same for one of your markets."),
 "zh": dict(lead="BIG DOGMA · AI STUDIO | MK。基于贵司官方图片、借助AI制作的车型概念影片，无需实拍。",
            pts=["每款车型一部概念影片", "16:9 用于展厅与网站，9:16 用于社交媒体", "报价方案 PDF"],
            nav=[["films", "影片"], ["offer", "方案"], ["dl", "下载"], ["bd", "BD 作品"]], c_e="方案",
            h1="为<em>{c}</em>制作的概念影片", sub="本页所有内容均由AI专门为您制作。", sub_ns="本页所有内容均由AI专门为您制作。",
            f_h="为{c}制作的 {n} 部影片", f_p="每部影片均有 16:9 版本（展厅、车展、网站）与原生 9:16 竖屏版本（Reels、TikTok、Stories）。",
            f_p_nv="每部影片均有 16:9 版本，适用于展厅、车展与网站。", end_p="欢迎告诉我们您的想法，我们可为贵司任一市场展示同样的方法。"),
 "mk": dict(lead="BIG DOGMA · AI STUDIO | MK. Концепт-филмови со вашите возила, направени со AI од официјалните фотографии, без снимање.",
            pts=["По еден филм за секој модел", "16:9 за салонот и веб, 9:16 за мрежи", "Понудата како PDF"],
            nav=[["films", "Филмови"], ["offer", "Понуда"], ["dl", "Преземи"], ["bd", "BD галерија"]], c_e="Понуда",
            h1="Концепт-филмови за <em>{c}</em>", sub="Сè на оваа страница е направено со AI специјално за вас.", sub_ns="Сè на оваа страница е направено со AI специјално за вас.",
            f_h="{n} филмови за {c}", f_p="Секој филм во 16:9 за салонот, саеми и веб, и природно во 9:16 за Reels, TikTok и Stories.",
            f_p_nv="Секој филм во 16:9 за салонот, саеми и веб.", end_p="Кажете ни што мислите и ќе ви го покажеме истото со вашиот вистински материјал."),
}
MAIL = {
 "en": dict(greeting="Hello,", cta="Watch the films", role="Founder and creative director", sec="s", voice="music", closing="Best regards,", vw="video"),
 "zh": dict(greeting="您好，", cta="观看影片", role="创始人兼创意总监", sec="秒", voice="配乐", closing="此致敬礼，", vw="视频"),
 "mk": dict(greeting="Почитувани,", cta="Погледнете ги филмовите", role="Основач и креативен директор", sec="сек.", voice="музика", closing="Со почит,", vw="видео"),
}

def register(key, lang, name, films, subject, paras, optout, accent, tags, site, pre, note):
    N.CO[key] = dict(key=key, name=name, lang=lang, accent=accent, cats=["automotive", "product_launch"], tags=tags, site=site, pk=["b4", "b5"], cc=[],
                     dur={f"sc_{f}": 0 for f in films}, films=[(f"{f}_film", f"sc_{f}", FILM[f][f"t_{lang}"], FILM[f][f"l_{lang}"]) for f in films],
                     subject=subject, paras=paras, note=note, optout=optout, pre=pre, **MAIL[lang])

def stage(films):
    st = "/dev/shm/sc_fin"; os.makedirs(st, exist_ok=True)
    for f in films:
        for ar in ("16x9", "9x16"):
            src = f"{FIN}/{f}_{ar}.mp4"
            if os.path.exists(src): shutil.copy(src, f"{st}/sc_{f}_{ar}.mp4")
    os.environ["PITCH_FIN"] = st; return st

def durations(key, films):
    for f in films:
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"/dev/shm/sc_fin/sc_{f}_16x9.mp4"], capture_output=True, text=True).stdout
        N.CO[key]["dur"][f"sc_{f}"] = round(float(d or 0))

def hero(key, first):   # hero loop + poster from the first film, starting on its car shot (shot 2 begins at ~4.5 s)
    T = json.load(open(f"{S}/cut/page_tokens_new.json")); pub = f"/dev/shm/pub/{T[key]}"; h1 = f"{pub}/{first}_film.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "5", "-t", "8", "-i", h1, "-an", "-vf", "scale=1280:-2", "-pix_fmt", "yuv420p", "-c:v", "libx264",
                    "-crf", "27", "-preset", "medium", "-movflags", "+faststart", f"{pub}/hero.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "7", "-i", h1, "-frames:v", "1", "-vf", "scale=1280:-2", f"{pub}/hero.jpg"], check=True)

def pdf(key):
    import importlib.util   # the cut/ offer_pdf (page PDF), not the offer service's module of the same name
    sp = importlib.util.spec_from_file_location("cut_offer_pdf", "/a0/usr/projects/vast/projects/b2b-studio/cut/offer_pdf.py")
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); m.render([key])

_orig_build = N.PV.build
def _build(key, out):   # page copy per language; one-language switch EN | 中文 on the international page; no 4-week plan section
    lang = N.CO[key]["lang"]; f = N.PV.COMPANIES[key]
    extra = dict(ui=UI[lang])
    if key == "dongfeng": extra["lsw"] = ("EN", "中文", "zh.html")
    if key == "dongfeng_zh": extra["lsw"] = ("中文", "EN", "./")
    N.PV.COMPANIES[key] = lambda: dict(f(), **extra)
    r = _orig_build(key, out)
    p = f"{out}/index.html"; h = open(p, encoding="utf-8").read()
    h = re.sub(r'<section id="campaign".*?</section>', "", h, count=1, flags=re.S).replace('<a class="btn b" href="#campaign">', '<a class="btn b" href="#offer">')
    open(p, "w", encoding="utf-8").write(h)
    return r
N.PV.build = _build

def build_intl():
    I = D["dongfeng"]; films = I["films"]; stage(films)
    for key, lang in (("dongfeng", "en"), ("dongfeng_zh", "zh")):
        register(key, lang, I[f"name_{lang}"], films, I[f"subject_{lang}"], [I[f"p1_{lang}"], I[f"p2_{lang}"], I[f"p3_{lang}"]], I[f"optout_{lang}"],
                 I["accent"], I[f"tags_{lang}"], I["cta_site"],
                 pre=dict(en="Eleven short AI films of your cars, made only for Dongfeng. Private page, 3 minutes.", zh="专为东风汽车制作的十一部AI车型短片。私人页面，3分钟。")[lang],
                 note=dict(en="A private page only for Dongfeng, in English and Chinese: the eleven films in 16:9 and 9:16 and the offer as a PDF.",
                           zh="仅供东风汽车查看的私人页面（中英文）：十一部影片的 16:9 与 9:16 版本，以及 PDF 报价方案。")[lang])
        durations(key, films); N.main(key); pdf(key); hero(key, films[0])
    T = json.load(open(f"{S}/cut/page_tokens_new.json"))
    en, zh = f"/dev/shm/pub/{T['dongfeng']}", f"/dev/shm/pub/{T['dongfeng_zh']}"
    shutil.copy(f"{zh}/index.html", f"{en}/zh.html")          # one folder, two languages: the films are the same files
    if os.path.exists(f"{zh}/offer.pdf"): shutil.copy(f"{zh}/offer.pdf", f"{en}/offer_zh.pdf")
    # only the EN folder is deployed: the Chinese email must point at <EN>/zh.html and the EN folder's email thumbnails
    zt, et = T["dongfeng_zh"], T["dongfeng"]; base = "https://pitch.bigdogma.tech/"
    for ext in ("html", "txt"):
        p = f"{S}/email_new/email_dongfeng_zh.{ext}"; m = open(p, encoding="utf-8").read()
        m = m.replace(f"{base}{zt}/email/", f"{base}{et}/email/").replace(f"{base}{zt}/", f"{base}{et}/zh.html")
        open(p, "w", encoding="utf-8").write(m)
    print("intl page:", en.split("/")[-1][:4] + "…", "(index.html EN + zh.html 中文)")

def build_mk():
    M = D["dongfeng_mk"]; films = M["films"]; stage(films)
    register("dongfeng_mk", "mk", M["name"], films, M["subject"], [M["p1"], M["p2"], M["p3"]], M["optout"], M["accent"], M["tags"], M["cta_site"],
             pre="Осум кратки AI филмови со вашите возила, направени само за Dongfeng Македонија. Приватна страница, 3 минути.",
             note="Приватна страница само за Dongfeng Македонија: осумте филмови во 16:9 и 9:16 и понудата како PDF.")
    durations("dongfeng_mk", films); N.main("dongfeng_mk"); pdf("dongfeng_mk"); hero("dongfeng_mk", films[0])

if __name__ == "__main__":
    which = sys.argv[1:] or ["dongfeng", "dongfeng_mk"]
    if "dongfeng" in which: build_intl()
    if "dongfeng_mk" in which: build_mk()
