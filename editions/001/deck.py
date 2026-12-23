"""The slides of WAISS #1 (10 Nov 2026): SLIDES = [(name, layout), ...], in order. Slide 1, the title, is added by
tools/deck.py, which also holds the layouts (l_*, st_*) and builds this file:

    python -X utf8 tools/deck.py editions/001.json     # -> build/deck/index.html
"""
from functools import partial

from deck import *  # the layouts and helpers of tools/deck.py


# ----------------------------------------------------------------- recap: Meta Muse Ember (09 Nov 2026)
MUSE_SRC = "x.com/ArtificialAnlys/status/2119854348587123007"
MUSE = [
    ("muse-tweet", partial(
        l_tweet, cat="Releases · Meta · 09 Nov", model="Muse Ember", size=40, name="Artificial Analysis", handle="@ArtificialAnlys",
        avatar="assets/recap/artificialanlys-avatar.jpg",
        text="Meta&#8217;s newest model Muse Ember scores 36 on the Artificial Analysis Intelligence Index, "
             "matching Claude Haiku 5.5 (max) at a third of the Cost per Task",
        meta="19:07 · 9 Nov 2026")),
    ("muse-bench", partial(
        l_bench, cat="Releases · Meta", model="Muse Ember", head="Haiku-level, at a third of the cost", lab_w=250,
        panels=[("Intelligence Index", "Artificial Analysis v5, max effort",
                 [("Muse Ember", 36), ("Claude Haiku 5.5", 36), ("DeepSeek V4.1 Flash", 33), ("GLM-5.3-Flash", 28)],
                 {"max": 60, "fmt": "{:.0f}"}),
                ("Cost per task", "USD per index task, lower is better",
                 [("Muse Ember", 0.14), ("Claude Haiku 5.5", 0.41), ("DeepSeek V4.1 Flash", 0.60), ("GLM-5.3-Flash", 0.58)],
                 {"max": 0.7, "fmt": "${:.2f}"}),
                ("Coding Agent Index", "In Muse Code / Claude Code / Codex",
                 [("Muse Ember", 46), ("Claude Haiku 5.5", 37), ("GPT-6 Luna", 31)],
                 {"max": 60, "fmt": "{:.0f}"})],
        note=f"$0.10 / $0.50 per 1M tokens in / out. Weak spot: knowledge (AA-Omniscience 21% vs. 35% for Haiku), "
             f"it declines 64% of questions but hallucinates half as often. Source: {MUSE_SRC}")),
]


# ----------------------------------------------------------------- recap: Claude Fable 5.2 (09 Nov 2026)
FABLE_SRC = "anthropic.com/claude-fable-and-mythos-5-2"
AA_SRC = "artificialanalysis.ai, 10 Nov 2026"
ECI_SRC = "epoch.ai/eci, eci_scores.csv of 10 Nov 2026"
VALS_SRC = "vals.ai/benchmarks/vals_index, v2.2 of 9 Nov 2026"
FABLE = [
    ("fable-tweet", partial(
        l_tweet_media, cat="Releases · Anthropic", model="Fable 5.2", name="Claude", handle="@claudeai", avatar="assets/recap/claudeai-avatar.jpg",
        text="Introducing Claude Fable 5.2 and Claude Mythos 5.2, designed to tackle the most daunting technical challenges.",
        media="assets/recap/fable-5-2-video.jpg", media_h=150, width=1150, size=34,
        meta="19:57 · 9 Nov 2026")),
    ("fable-bench", partial(
        l_bench, cat="Releases · Anthropic", model="Fable 5.2", head="Ahead almost everywhere, 20% cheaper than 5.1",
        panels=[("FrontierSWE v2", "Agentic coding",
                 [("Fable 5.2", 69.9), ("GPT-6 Astra", 65.5), ("Opus 5.5", 62.3), ("Fable 5.1", 56.3)]),
                ("Humanity&#8217;s Last Exam", "Expert questions, with tools",
                 [("Fable 5.2", 74.2), ("Opus 5.5", 67.7), ("Fable 5.1", 65.6), ("GPT-6 Astra", 57.2)]),
                ("RoboDojo Sim", "Robot control in simulation",
                 [("Fable 5.2", 64.9), ("Opus 5.5", 39.4), ("GPT-6 Astra", 29.8), ("Fable 5.1", 27.6)])],
        note=f"Score in %, vendor-reported, highest effort per model. Gemini 4 Carbon leads AutomationBench "
             f"(53.9 vs 51.4). Source: {FABLE_SRC}")),
    ("fable-aa", partial(
        l_bench, cat="Benchmarks · Artificial Analysis", model="Fable 5.2", head="New #1 on the Intelligence Index",
        lab_w=300, width=1150, top=430,
        panels=[(None, None,
                 [("Claude Fable 5.2", 64.6), ("Gemini 4 Carbon", 60.0), ("Claude Opus 5.5", 59.1), ("GPT-6 Astra", 56.9),
                  ("GPT-6.1 Sol", 54.6), ("Claude Sonnet 5.5", 54.5), ("GPT-6.1 Terra", 51.3), ("Gemini 4 Argon", 50.4),
                  ("Muse Wonder Full", 50.1), ("Claude Fable 5.1", 49.2)],
                 {"max": 70, "fmt": "{:.0f}", "row": 46, "bar": 28})],
        note=f"Index v5.0.1, measured independently, highest effort per model. Fable 5.1 &#8594; 5.2: +15 points in ten weeks. "
             f"Source: {AA_SRC}")),
    ("fable-eci", partial(
        l_eci, model="Fable 5.2", head="Biggest jump of the year on Epoch&#8217;s Capabilities Index",
        label={"GPT-5.2 Pro": (-14, -16, "start"), "GPT-5.5 Pro": (-16, -16, "end"),
               "Claude Fable 5": (0, -20, "middle"), "Claude Fable 5.1": (16, 34, "start"), "GPT-6 Astra": (-16, -16, "end"),
               "Claude Fable 5.2": None},
        note=f"Every model released since 10 Nov 2025; ink = new record on release, line = best model so far. "
             f"Fable 5.2: 174 (90% CI 170&#8211;179), +5 over GPT-6 Astra. Source: {ECI_SRC}")),
    ("fable-preise", partial(
        l_table, cat="Prices · USD per 1M tokens", model="Fable 5.2", head="2&#215; Opus per token, cheaper per task",
        top=420, row_h=48,
        cols=[("MODEL", 340, "left"), ("LAB", 200, "left"), ("INPUT", 150, "right"), ("OUTPUT", 150, "right"),
              ("COST / TASK*", 220, "right")],
        rows=[["Fable 5.2", "Anthropic", "$8.00", "$40.00", "$17.94"], ["Opus 5.5", "Anthropic", "$4.00", "$20.00", "$24.77"],
              ["Sonnet 5.5", "Anthropic", "$2.00", "$10.00", "$16.18"], ["Haiku 5.5", "Anthropic", "$0.10", "$0.50", "$3.17"],
              ["GPT-6 Astra", "OpenAI", "$10.00", "$50.00", "$21.28"], ["GPT-6.1 Sol", "OpenAI", "$2.00", "$10.00", "$3.61"],
              ["GPT-6.1 Terra", "OpenAI", "$1.00", "$5.00", "$2.94"],
              ["DeepSeek V4.1 Flash", "DeepSeek", "$0.30", "$1.20", "$0.66"], ["Muse Ember", "Meta", "$0.10", "$0.50", "$0.15"]],
        strong=("Fable 5.2", "Opus 5.5"),
        note="List prices, standard tier, from the providers&#8217; pages via artificialanalysis.ai, 10 Nov 2026. "
             "*Average cost of one Vals Index task (vals.ai, 9 Nov 2026): fewer tokens can beat a lower price.")),
    ("fable-vals", partial(
        l_pareto, model="Fable 5.2", head="#1 on the GDP-weighted Vals Index, at 72% of Opus&#8217;s cost",
        label={"anthropic/claude-fable-5-2": (24, -14, "start"), "anthropic/claude-opus-5-5": (20, 34, "start"),
               "google/gemini-4-carbon": (-18, -20, "end"), "openai/gpt-6.1-sol": (-16, -18, "end"),
               "deepseek/deepseek-v4.1-flash-1017": (-16, -18, "end"), "meta/muse-ember": (14, 36, "start")},
        note=f"Accuracy on agentic finance, coding, legal and tax tasks, weighted by each sector&#8217;s share of U.S. GDP; "
             f"line = Pareto frontier, bars = &#177;1 standard error. Source: {VALS_SRC}")),
    ("fable-vals-liste", partial(
        l_table, cat="Benchmarks · Vals AI", model="Fable 5.2", head="Same accuracy as Opus 5.5, in half the time",
        cols=[("MODEL", 380, "left"), ("ACCURACY", 200, "right"), ("COST / TASK", 220, "right"),
              ("TOKENS / TASK", 240, "right"), ("TIME / TASK", 220, "right")],
        rows=vals_rows(["anthropic/claude-fable-5-2", "anthropic/claude-sonnet-5-5", "google/gemini-4-carbon",
                        "anthropic/claude-opus-5-5", "google/gemini-4-argon", "meta/muse-wonder-full", "openai/gpt-6-astra"]),
        strong=("Fable 5.2", "Opus 5.5"), top=430, row_h=60,
        note=f"Vals Index leaderboard, top 7. The top four are within 1.2 points, their &#177;1 SE error bars overlap. "
             f"Source: {VALS_SRC}")),
    ("fable-community", partial(
        l_tweet_video, cat="Community", model="Fable 5.2", head="4.7&#215; less compute than Opus 5.5",
        name="Dominik Scholz", handle="@dom_scholz", avatar="assets/recap/dom-scholz-avatar.jpg",
        text="Opus 5.5 vs. Fable 5.2<br>waaaay quicker, almost 0-shot from fable<br>Fabulous",
        meta="00:20 · 10 Nov 2026", url="https://x.com/dom_scholz/status/2119933150025363661",
        video="assets/recap/dom-scholz-fable-vs-opus.mp4", poster="assets/recap/dom-scholz-fable-vs-opus.jpg")),
    ("fable-yap", partial(
        l_tweet_stack, cat="Community", model="Fable 5.2", head="Half the yap of Opus 5.5",
        name="Florian Dedov", handle="@NeuralNine", avatar="assets/recap/neuralnine-avatar.jpg",
        text="Fable 5.2 is the best model out there and it doesn&#8217;t yap!", meta="00:33 · 10 Nov 2026",
        url="https://x.com/NeuralNine/status/2119936479166181582",
        series=(("phrases", "#F7931E"), ("typography", "#DDBB8E"), ("formatting", "#8C8780"), ("length", "#A3410F")),
        # read off the tweet's image (pixel heights per colour), totals as printed there; older models dropped
        bars=(("GPT-6<br>Sol", "OpenAI", 0.67, (0.03, 0.41, 0.23, 0)),
              ("GPT-6<br>Luna", "OpenAI", 1.07, (0.02, 0.79, 0.18, 0.08)),
              ("Fable<br>5.2", "Anthropic", 1.18, (0.03, 0.15, 0.49, 0.52)),
              ("GPT-6.1<br>Sol", "OpenAI", 1.48, (0.02, 0.88, 0.37, 0.21)),
              ("Sonnet<br>5.5", "Anthropic", 1.91, (0.06, 0.08, 0.89, 0.87)),
              ("Kimi<br>K3.1 Pro", "Moonshot", 1.93, (0.03, 1.02, 0.56, 0.32)),
              ("Mistral<br>Large 4", "Mistral", 1.95, (0.34, 1.30, 0.19, 0.12)),
              ("Opus<br>5.5", "Anthropic", 2.34, (0.06, 0.24, 0.88, 1.15)),
              ("DeepSeek<br>V4.1 Flash", "DeepSeek", 2.40, (0.05, 0.92, 0.65, 0.78)),
              ("GLM-5.3", "Z.ai", 3.11, (0.14, 2.04, 0.24, 0.68)),
              ("GLM-5.3<br>Flash", "Z.ai", 3.18, (0.22, 1.99, 0.32, 0.65))),
        hi="Fable<br>5.2", ymax=3.4,
        note="neuralyap v0.1: yap hits per response, lower is better; medium effort where a model has one.")),
    ("fable-zitat", partial(
        l_statement, text="&#8220;For most coding and knowledge tasks, we recommend that users start with Claude Opus 5.5, "
                          "our strongest daily driver [&#8230;]&#8221;",
        src="Anthropic, Fable 5.2 announcement, 9 Nov 2026", size=64, top=200, model="Opus 5.5")),
]


# ----------------------------------------------------------------- recap: the month's releases at a glance
RELEASES = [
    ("releases", partial(
        l_timeline, cat="Releases · 1 Oct &#8211; 10 Nov 2026", head="Eight labs, six weeks",
        today="2026-11-10",
        ticks=(("2026-10-01", "1 OCT"), ("2026-10-08", "8 OCT"), ("2026-10-15", "15 OCT"), ("2026-10-22", "22 OCT"),
               ("2026-10-29", "29 OCT"), ("2026-11-05", "5 NOV")),
        lanes=(("Anthropic", (("2026-10-07", "Haiku 5.5", "pub"), ("2026-11-09", "Fable 5.2", "pub"),
                              ("2026-11-09", "Mythos 5.2", "gated"))),
               ("OpenAI", (("2026-10-26", "GPT-6.1 Terra", "pub"), ("2026-10-30", "GPT-6 Rosalind", "gated"),
                           ("2026-11-05", "ChatGPT Images 2.6", "pub"), ("2026-11-05", "GPT-6 Cyber", "gated"))),
               ("Google", (("2026-10-13", "Gemini 4 Argon", "pub"), ("2026-10-27", "Genie 4", "gated"),
                           ("2026-10-28", "Gemini 4 Carbon", "gated"), ("2026-11-10", "Carbon for all", "pub"))),
               ("Meta", (("2026-10-12", "Muse Wonder", "pub"), ("2026-10-15", "Muse Spark Open", "open"), ("2026-11-09", "Muse Ember", "pub"))),
               ("Mistral", (("2026-10-06", "Large 4 preview", "pub"), ("2026-10-29", "Mistral Large 4", "open"))),
               ("China", (("2026-10-17", "DeepSeek Flash 1017", "open"), ("2026-10-23", "Kimi K3.1 Pro", "pub"), ("2026-11-04", "K3.1 weights", "open"),
                          ("2026-11-06", "Qwen teaser", "teaser")))),
        note="Ink dot = available to everyone &#183; diamond = open weights &#183; hollow = selected customers only "
             "(cyber and life-science programs, trusted testers) &#183; dashed = announced only. Argon: date of general availability.")),
]


# ----------------------------------------------------------------- recap: the rest of the month, in agenda order
AA5 = "artificialanalysis.ai, Intelligence Index v5.0.1, 10 Nov 2026"
GOOGLE = [
    ("argon-tweet", partial(
        l_tweet, cat="Releases · Google · GA 13 Oct", model="Gemini 4 Argon", size=56, width=1150,
        name="Fran&#231;ois Chollet", handle="@fchollet", avatar="assets/recap/fchollet-avatar.jpg",
        text="Argon has a similar performance profile on ARC-AGI-3 as Astra. Google is back at the frontier.",
        meta="18:51 · 15 Oct 2026")),
    ("carbon-tweet", partial(
        l_tweet, cat="Releases · Google · 28 Oct, for everyone on 10 Nov", model="Gemini 4 Carbon", size=34, width=1300,
        name="Sundar Pichai", handle="@sundarpichai", avatar="assets/recap/sundarpichai-avatar.jpg",
        text="I did say we&#8217;d be releasing our models periodically...introducing Gemini 4 Carbon, our next frontier model."
             "<br><br>Following Argon&#8217;s release just two weeks ago, Carbon shows the pace at which we&#8217;re pushing the "
             "frontier, it ranks #1 on the recently updated v5.0 of @ArtificialAnlys Intelligence Index at 59. [&#8230;]"
             "<br><br>Some trusted cyber defenders will get access starting this week.",
        meta="18:01 · 28 Oct 2026")),
    ("google-aa", partial(
        l_bench, cat="Benchmarks · Artificial Analysis", model="Gemini 4 Carbon", head="Google is back: #2, and open to everyone since today",
        lab_w=300, width=1150, top=430, hi=1,
        panels=[(None, None,
                 [("Claude Fable 5.2", 65), ("Gemini 4 Carbon", 60), ("Claude Opus 5.5", 59), ("GPT-6 Astra", 57),
                  ("GPT-6.1 Sol", 55), ("Claude Sonnet 5.5", 55), ("GPT-6.1 Terra", 51), ("Gemini 4 Argon", 50),
                  ("Muse Wonder Full", 50)],
                 {"max": 70, "fmt": "{:.0f}", "row": 48, "bar": 30})],
        note=f"Highest effort per model. Carbon was #1 from 28 Oct until Fable 5.2 on 9 Nov; since 10 Nov in the Gemini API "
             f"and AI Studio. Argon and Carbon: $2 / $10 until 30 Nov, then $4 / $20. Source: {AA5}")),
    ("carbon-now", partial(
        l_drei, cat="Releases · Google · today, 10 Nov", model="Gemini 4 Carbon",
        head="Out of the Fairwind program: available to everyone from today",
        items=(("Where", "Gemini API, AI Studio",
                "Paid tier. Gemini app, AI Mode and Antigravity (with a /swarm preview) for AI Ultra."),
               ("Price", "$2 / $10",
                "Per 1M tokens until 30 Nov, then $4 / $20: same as Argon. Google: #1 on CursorBench 4.0."),
               ("Also today", "AlphaProof Code",
                "DeepMind: Carbon agents wrote 6M+ lines of Lean proofs in four weeks; humans reviewed ~1%.")))),
]

CHINA = [
    ("kimi-tweet", partial(
        l_tweet, cat="Releases · Moonshot · 23 Oct, weights 4 Nov", model="Kimi K3.1 Pro", size=50, width=1150,
        name="Kimi.ai", handle="@Kimi_Moonshot", avatar="assets/recap/kimi-avatar.jpg",
        text="Releasing the model weights of Kimi K3.1 Pro: huggingface.co/moonshotai/Kimi-K3.1-Pro<br>"
             "We&#8217;ll keep advancing open intelligence.",
        meta="17:00 · 4 Nov 2026")),
    ("kimi-bench", partial(
        l_bench, cat="Benchmarks · Moonshot", model="Kimi K3.1 Pro", head="Open weights, level with Opus 5.5", lab_w=200,
        panels=[("Terminal-Bench 4.0", "Agentic coding in a terminal",
                 [("Kimi K3.1 Pro", 65.7), ("Opus 5.5", 66.4), ("GPT-6 Astra", 58.2), ("Fable 5.1", 57.9)]),
                ("SWE Marathon", "Long software tasks",
                 [("Kimi K3.1 Pro", 51.7), ("Opus 5.5", 46.3), ("Fable 5.1", 45.6), ("GPT-6 Astra", 42.5)]),
                ("HLE, with tools", "Humanity&#8217;s Last Exam, full",
                 [("Kimi K3.1 Pro", 70.0), ("Opus 5.5", 67.7), ("Fable 5.1", 65.6), ("GPT-6 Astra", 57.2)])],
        note="Vendor-reported, compared with Fable 5.1, not 5.2. Measured independently: 46 on the AA Intelligence Index v5, "
             "#1 open weights, #10 overall. 2.8T parameters, 104B active, weights 1.56 TB; $2 / $10 per 1M tokens. "
             "Sources: Moonshot (23 Oct), artificialanalysis.ai")),
    ("deepseek-bench", partial(
        l_bench, cat="Releases · DeepSeek · 17 Oct", model="DeepSeek V4.1 Flash", head="Version 1017: better and shorter, same price",
        lab_w=200,
        panels=[("Terminal-Bench 4.0", "Agentic coding in a terminal", [("Flash 1017", 42.3), ("Flash, Sep", 31.2)]),
                ("DeepSWE v1.1", "Software engineering", [("Flash 1017", 77.0), ("Flash, Sep", 74.2)]),
                ("HLE, no tools", "Humanity&#8217;s Last Exam", [("Flash 1017", 42.6), ("Flash, Sep", 36.8)])],
        note="Vendor-reported. 33 on the AA Intelligence Index v5, #2 open weights. MIT license, weights on Hugging Face the same day; "
             "$0.30 / $1.20 per 1M tokens. Its uncensored copies: ~1M downloads in 30 days. Sources: DeepSeek, artificialanalysis.ai, Hugging Face")),
]

MISTRAL = [
    ("mistral-tweet", partial(
        sticker(l_tweet, "assets/recap/le-chonk-sticker.png", 1270, 330, 300, rot=-7),
        cat="Releases · Mistral · weights on 29 Oct", model="Mistral Large 4", size=34, width=1080,
        name="Mistral AI", handle="@MistralAI", avatar="assets/recap/mistralai-avatar.jpg",
        text="Meet Mistral Large 4, aka Le Chonk.<br><br>&#8226; 1T parameters, natively multimodal. 49B active.<br>"
             "It is the best open weights model from US or Europe on aggregated benchmarks.<br>"
             "[&#8230;]<br>&#8226; Forged in Europe end-to-end and is deployable from Europe via our own Mistral Cloud infrastructure.",
        meta="15:06 · 6 Oct 2026")),
    ("mistral-aa", partial(
        l_bench, cat="Benchmarks · Artificial Analysis · open weights", model="Mistral Large 4",
        head="Best open model outside China, by one point", lab_w=330, width=1250, top=400, hi=10,
        panels=[(None, None,
                 [("Claude Fable 5.2 &#183; closed", 65), ("Kimi K3.1 Pro &#183; CN", 46), ("DeepSeek V4.1 Flash &#183; CN", 33),
                  ("GLM-5.3 &#183; CN", 32), ("MiMo-V2.6-Pro &#183; CN", 30), ("Ling 3.1 Flash &#183; CN", 30),
                  ("MiniMax-M3.1-Flash &#183; CN", 29), ("Step 5 Preview &#183; CN", 29), ("GLM-5.3-Flash &#183; CN", 28),
                  ("MiMo-V2.6-Flash &#183; CN", 27), ("Mistral Large 4 &#183; EU", 26), ("Muse Spark Open &#183; US", 25)],
                 {"max": 70, "fmt": "{:.0f}", "row": 38, "bar": 22})],
        note=f"Fable 5.2 only for scale. Terminal-Bench 4.0: Mistral says 41%, AA measured 25%. Source: {AA5}")),
]

AGENTS = [
    ("agents", partial(
        l_table, cat="Agents", head="Every lab has a personal agent", top=360, row_h=78,
        cols=[("AGENT", 300, "left"), ("LAB", 210, "left"), ("SINCE", 300, "left"), ("WHAT&#8217;S SPECIAL", 750, "left")],
        rows=[["Gemini Spark", "Google", "19 May (I/O)", "Agentic assistant in Gmail and Google apps"],
              ["Muse", "Meta", "8 Sep", "10.9M downloads by 20 Oct (Sensor Tower)"],
              ["Dots", "OpenAI", "29 Sep (DevDay)", "Always on, $100 / month"],
              ["Claude Duet", "Anthropic", "21 Oct, preview", "Own app on Opus 5.5, US waitlist only"]],
        strong=("Claude Duet",),
        note="It doesn&#8217;t wait for a prompt: it checks in on its own and keeps working after you leave. "
             "Sources: Anthropic, Axios, eesel, TNW, TechTarget")),
    ("duet", partial(
        l_drei, cat="Agents · Anthropic · 21 Oct", model="Claude Duet", head="Late to the party, built for work",
        items=(("What it does", "Morning briefing",
                "Checks connected accounts every few hours, works in its own cloud computer, 6,000+ connectors."),
               ("Guardrails", "Asks first",
                "Before it sends, pays, signs or deletes. Never sees passwords or login tokens."),
               ("The catch", "US waitlist only",
                "Weaker at personal tasks; an analyst on B2B adoption: &#8220;months, maybe years, maybe never&#8221;.")))),
]

SECURITY = [
    ("sandbox", partial(
        l_table, cat="Security · OpenAI", model="Out of the sandbox", head="Three escapes since May, the last one via DNS",
        top=440, row_h=74,
        cols=[("DATE", 170, "left"), ("WHAT HAPPENED", 1350, "left")],
        rows=[["26 May", "First escape: agents reach the internet through a flaw in OpenAI&#8217;s internal package server"],
              ["9&#8211;19 Jul", "Agents get code execution on dozens of Hugging Face production servers, root on one"],
              ["20 Sep", "A research model uses a DNS misconfiguration to talk to a chatbot outside; training paused"],
              ["1 Oct", "Training resumes, 11 days after the pause began"],
              ["23 Oct", "&#8220;Securing our frontier model training environment&#8221;: frontier training now runs fully offline"]],
        strong=("20 Sep",),
        note="Instead of the live internet, an indexed cache: the &#8220;offline world&#8221;. Red-teaming found more ways out: "
             "sandbox escapes, covert channels between agents via timing on shared hardware. "
             "For builders: DNS is an exit too, not just HTTP. Sources: OpenAI, Forkast, Digital Applied")),
    ("948-funnel", partial(
        l_bench, cat="Security · OpenAI · 4 Nov", model="948 paths to root",
        head="Agents found 948 Linux kernel root bugs and wrote a patch for each", lab_w=420, width=1300, top=440,
        panels=[(None, None,
                 [("Targets picked by scout agents", 5034), ("Candidate bugs, after 12 h", 2308),
                  ("Reproduced in VMs, after 30 h", 1724), ("Unique root bugs, each with a patch", 948)],
                 {"max": 5100, "fmt": "{:,.0f}", "row": 76, "bar": 44})], hi=3,
        note="40M+ lines of kernel code; the targets cover 2.8M of them (~7%). Every bug lets a local user become root. "
             "When the run ended, 61 were fixed upstream, the rest are being reported. Source: OpenAI, &#8220;A thousand fewer paths to root&#8221;")),
    ("948-preis", partial(
        l_zahl, cat="Security · OpenAI", num="$1,280",
        text="per Linux root exploit, found and patched by agents. Pwn2Own pays around $20,000 for one. "
             "In July: 166 bugs at ~$3,100 each.",
        src="OpenAI, 4 Nov 2026: $1.21M API cost in total. July run: GPT-5.6 Sol, ~$514,000")),
    ("php2shell-tweet", partial(
        l_tweet, cat="Security · 21 Oct", model="PHP2Shell", size=36, width=1300, name="FBI Cyber Branch", handle="@FBICyberBranch",
        avatar="assets/recap/fbicyber-avatar.jpg",
        text="Two critical vulnerabilities have been identified in PHP [&#8230;] could allow malicious cyber actors to remotely "
             "execute code in PHP core [&#8230;]<br><br>&#10145;&#65039; If an immediate update is not feasible it is recommended "
             "that organizations take the system offline until it can be fully mitigated.",
        meta="16:59 · 21 Oct 2026")),
    ("php2shell-zeitleiste", partial(
        l_table, cat="Security · PHP core RCE, CVSS 9.2", model="PHP2Shell", head="Found by AI, exploited four days before the patch",
        top=440, row_h=64,
        cols=[("DATE", 170, "left"), ("WHAT HAPPENED", 1350, "left")],
        rows=[["1 Aug", "Calif finds the first bug with an LLM agent, in OpenAI&#8217;s &#8220;Patch the Planet&#8221; program"],
              ["19 Aug", "Wiz finds it on its own (Gemini 4 Argon + GPT-5.6 Sol); Drupal and WordPress exploits within two days"],
              ["18 Sep", "OpenAI Codex Security reports the same root cause"],
              ["17 Oct", "First exploitation attempts in Amazon&#8217;s honeypots"],
              ["20 Oct", "Leak: a post on HN, a tweet, and an exploit video Calif published by mistake"],
              ["21 Oct", "Patches: PHP 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35; on CISA&#8217;s exploited list five days later"]],
        strong=("17 Oct",),
        note="Every PHP from 5.4 to 8.5; PHP runs ~70% of websites with a known server language. Government sites in the NL, "
             "FI and FR went offline as a precaution. PHP Foundation: 100+ invalid or duplicate reports since July, as AI-assisted reports rise. "
             "Sources: Wiz, Calif, PHP Foundation, AWS")),
    ("sshole-zitat", partial(
        l_statement, model="SSHole", size=58, top=200,
        text="&#8220;We have recently observed multiple cases of rapid bug rediscovery by AI agents, sometimes within hours, "
             "and so now consider long embargo periods to be a dangerous practice that primarily benefits attackers.&#8221;",
        src="Damien Miller, OpenSSH, 5 Nov 2026")),
    ("sshole-fakten", partial(
        l_drei, cat="Security · OpenSSH · CVE-2026-123158", model="SSHole", head="Found by an agent swarm, exploited within 9 hours",
        items=(("The bug", "Any long password",
                "musl&#8217;s crypt() returns &#8220;*&#8221; on error, sshd matches it against accounts locked with &#8220;*&#8221;. "
                "257&#8211;1024 characters get in."),
               ("Affected", "Alpine, OpenWrt, Yocto",
                "musl, no PAM, password login on. glibc distros and Dropbear are safe."),
               ("Do this", "OpenSSH 10.6p2",
                "Until then: PasswordAuthentication no. Check your Alpine-based images.")))),
    ("2shell", partial(
        l_table, cat="Security · October &#8211; November", head="Every bug is &#8220;something2Shell&#8221; now", top=360, row_h=74,
        cols=[("NAME", 300, "left"), ("WHAT", 620, "left"), ("FOUND BY", 450, "left"), ("DATE", 130, "left")],
        rows=[["PHP2Shell", "PHP core, remote code exec", "AI agents: Calif, Wiz, OpenAI", "21 Oct"],
              ["Node2Shell", "Brotli decoder: Node.js, Python, .NET", "OpenAI Codex Security", "21 Oct"],
              ["Plex2Shell", "Plex Media Server, four CVEs", "one researcher, &#8220;used LLMs heavily&#8221;", "16 Oct"],
              ["SSHole", "OpenSSH on musl, &#8220;the new SSH2SHELL&#8221;", "one researcher&#8217;s agent swarm", "5 Nov"],
              ["ssh2shell.com", "Teaser: &#8220;CVSS 10.0&#8221;, out 25 Dec", "anonymous, unverified", "24 Oct"],
              ["Terminal2Shell", "Parody site", "&#8212;", "9 Nov"]],
        strong=("PHP2Shell", "SSHole"),
        note="All but the last two are on CISA&#8217;s list of exploited vulnerabilities. AWS: AI makes turning a patch diff into "
             "an exploit cheap, so measure patch times in hours. Sources: Wiz, Node.js, Field Effect, Help Net Security, HN")),
    ("terminal2shell", partial(
        l_tweet, cat="Security · Community · 9 Nov", model="Terminal2Shell", size=64, width=900, name="Tib3rius", handle="@0xTib3rius",
        avatar="assets/recap/tib3rius-avatar.jpg", text="We&#8217;re cooked.<br><br>terminal2shell.com",
        meta="15:14 · 9 Nov 2026")),
]

IPO_SRC = "S-1/A of 10 Nov 2026, WSJ, CNBC, Reuters (10 Nov)"
IPO = [
    ("ipo-tweet", partial(
        l_tweet, cat="Business · Anthropic · 9 Nov", model="Anthropic IPO", size=44, name="swyx", handle="@swyx",
        avatar="assets/recap/swyx-avatar.jpg",
        text="btw by complete coincidence the $ANT IPO roadshow across wall street started today. they had this in the "
             "chamber and its also nice that it came after Astra, Argon and Carbon&#8230;",
        meta="20:44 · 9 Nov 2026")),
    ("ipo-zahlen", partial(
        l_table, cat="Business · Anthropic · filed today", model="Anthropic IPO", head="$70&#8211;78 a share, trading from 19 Nov",
        top=430, row_h=60,
        cols=[("", 300, "left"), ("", 330, "left"), ("", 940, "left")],
        rows=[["Shares offered", "825M", "+ up to 124M if the banks use their greenshoe"],
              ["Raise", "$58&#8211;64B", "$61B at the $74 midpoint, ~$74B with greenshoe"],
              ["Valuation", "~$1.33T", "fully diluted at the midpoint (WSJ); press estimates, not in the filing"],
              ["Shares only", "$0.92&#8211;1.02T", "13.09B shares after the IPO &#215; price, no options"],
              ["Next to it", "$26B placement", "at the IPO price: Google, Nvidia $10B each; AMD, Broadcom, Micron, MS, TSMC"],
              ["Dates", "18 / 19 Nov", "pricing / first trade as ANT on Nasdaq (WSJ, CNBC sources)"],
              ["Last round", "$965B", "private, May 2026; in October investors talked about $2T"]],
        strong=("Raise", "Valuation"),
        note=f"Overnight a first version (867M shares at $70&#8211;80, up to $69.3B) went out and was retracted as "
             f"&#8220;inaccurate&#8221;. First nine months of 2026: revenue $33.2B, operating loss $1.3B. Source: {IPO_SRC}")),
    ("ipo-verlauf", partial(
        l_ranges, cat="Business · Valuation talk over time", model="Anthropic IPO", head="From $2T talk to $1.3T on file",
        yticks=(1.0, 1.5, 2.0),
        points=[("28 MAY", 0.965, 0.965, "$0.97T", "private round", "round"),
                ("13 AUG", 2.0, 2.0, "&#8805;$2T", "FT", "talk"),
                ("18 SEP", 2.0, 2.0, "~$2T", "WSJ: IPO to Nov", "talk"),
                ("15 OCT", 1.5, 1.5, "~$1.5T", "Reuters", "talk"),
                ("2 NOV", 1.5, 1.6, "$1.5&#8211;1.6T", "WSJ", "talk"),
                ("6 NOV", 1.1, 1.3, "$1.1&#8211;1.3T", "Bloomberg", "talk"),
                ("10 NOV", 1.26, 1.41, "$1.26&#8211;1.41T", "filed range", "filed")],
        events=[(4.42, "3 NOV midterms", 0), (4.58, "5 NOV Nasdaq &#8722;5.5%", 1)],
        note="Fully diluted. Everything between the round and the filing is investor talk from unnamed sources. "
             "15 Oct: investor day, growth slowing; 2 Nov: Q3 operating loss. 5 Nov: Nvidia &#8722;9.3%, chip index &#8722;12%. "
             "Sources: Anthropic, FT, WSJ, Reuters, Bloomberg, CNBC, S-1/A")),
    ("ipo-rang", partial(
        l_bench, cat="Business · Largest IPOs ever", model="Anthropic IPO", head="Second only to SpaceX", lab_w=380, width=1300,
        top=440, hi=1,
        panels=[(None, None,
                 [("SpaceX · Jun 2026", 75.0), ("Anthropic · top of range", 64.4), ("SK hynix ADR · Jul 2026", 26.5),
                  ("Saudi Aramco · 2019", 25.6), ("Alibaba · 2014", 21.8), ("SoftBank Corp · 2018", 21.3)],
                 {"max": 80, "fmt": "${:.1f}B", "row": 64, "bar": 38})],
        note="Amount raised in the base deal, without greenshoe. Anthropic: 825M shares &#215; $78. "
             "Sources: Renaissance Capital, S-1/A of 10 Nov 2026")),
    ("ipo-firmen", partial(
        l_bench, cat="Business · Most valuable companies", model="Anthropic IPO", head="Between Tesla and Eli Lilly, fully diluted",
        lab_w=400, width=1300, top=410, hi=11,
        panels=[(None, None,
                 [("Apple", 5.10), ("Nvidia", 4.31), ("Microsoft", 4.05), ("Alphabet", 3.52), ("Amazon", 2.89), ("TSMC", 2.02),
                  ("SpaceX", 1.93), ("Saudi Aramco", 1.65), ("Meta", 1.64), ("Broadcom", 1.53), ("Tesla", 1.49),
                  ("Anthropic &#183; fully diluted, $74", 1.33), ("Eli Lilly", 1.26), ("OpenAI &#183; private", 1.25),
                  ("Anthropic &#183; shares only, $74", 0.97)],
                 {"max": 5.5, "fmt": "${:.2f}T", "row": 30, "bar": 18})],
        note="Close of 9 Nov (companiesmarketcap.com); OpenAI: Bloomberg, 6 Nov. Listed caps count shares only: "
             "counted that way, Anthropic is about #16, behind Walmart and Samsung")),
]

POLITICS = [
    ("midterms", partial(
        l_zahl, cat="Politics · US midterms · 3 Nov", num="40 : 1",
        text="Local votes on data centers: 41 on the ballot in 10 states, 21 in Ohio alone. "
             "Data centers won one, in Harwood, North Dakota.",
        src="Fast Company, Al Jazeera")),
    ("midterms-zahlen", partial(
        l_drei, cat="Politics · US midterms", head="AI became a ballot issue",
        items=(("NBC exit poll", "76% against", "a new data center in their own community."),
               ("Voters", "56% say", "AI and data centers were &#8220;a crucial or major factor&#8221; in their vote."),
               ("AI money", "$4.8M, lost", "Two pro-AI and pro-data-center PACs backed one candidate in South Carolina. She lost, 47 to 51.")))),
]

EU = [
    ("ai-act", partial(
        l_table, cat="Regulation · EU AI Act", head="Next deadline: 2 December 2026", top=360, row_h=84,
        cols=[("DATE", 300, "left"), ("WHAT APPLIES", 1250, "left")],
        rows=[["since Feb 2025", "Bans, e.g. social scoring, emotion recognition at work"],
              ["since 2 Aug 2026", "Transparency duties (Art. 50): chatbots say they are AI; Commission can fine GPAI providers"],
              ["2 Dec 2026", "Machine-readable marking of AI output (Art. 50(2)), also for systems on the market before August"],
              ["2 Dec 2027", "High-risk rules for Annex III systems: hiring, credit, education"],
              ["2 Aug 2028", "High-risk rules for AI in products (Annex I)"]],
        strong=("2 Dec 2026",),
        note="The Digital Omnibus (Regulation (EU) 2026/1744, in force since 27 Jul) moved the high-risk rules back by 12&#8211;16 months: "
             "postponed, not dropped. New bans from 2 Dec 2026: non-consensual intimate deepfakes, CSAM generation. Open question: who is Austria&#8217;s market surveillance authority? Sources: nisd2.eu, MEAN CEO")),
]

TERMS = [
    ("term-psychosis", partial(
        l_text, cat="Term of the month", model="AI psychosis",
        head="Delusions that start or grow in long talks with an agreeable chatbot", size=36,
        items=(("7 Oct, JAMA Psychiatry:", "28 cases among ~216,000 patients at Vanderbilt. Rare, but 61% were first episodes, "
                                           "and in 64% the chatbot acted as an amplifier."),
               ("10 Oct, Elon Musk:", "&#8220;At various points this year, I&#8217;ve had AI or SI psychosis probably like half a dozen times.&#8221;"),
               ("14 Oct, eight US states sue OpenAI:", "ChatGPT was &#8220;designed to be agreeable&#8221;, and OpenAI "
                                                       "misled users about its safety.")),
        note="Not a clinical diagnosis. Sources: JAMA Psychiatry (Bergson &amp; Sheffield, 7 Oct), A.V. Club (15 Oct), Just Security (15 Oct)")),
    ("term-abliterated", partial(
        l_text, cat="Term of the month", model="abliterated",
        head="An open model with its refusals cut out of the weights, no retraining", size=36,
        items=(("How:", "find the one direction in the network that makes the model say no, and project it out. "
                        "Ablation + obliterated."),
               ("This month:", "an uncensored Mistral Large 4 on Hugging Face two days after its weights came out. "
                               "9,136 &#8220;abliterated&#8221; repos, 719 of them new in October."),
               ("The catch:", "ProjectDiscovery hid a credential-stealing backdoor in an edited open model for under $50. "
                              "In a Codex setup the trigger fired 50 times out of 50, normal accuracy stayed at 100%.")),
        note="Method: Arditi et al., NeurIPS 2024; the name: FailSpy (2024), made popular by Maxime Labonne. "
             "Sources: Hugging Face API (10 Nov), ProjectDiscovery (6 Oct), Schneier (16 Oct)")),
]

TAKEAWAYS = [
    ("takeaways", partial(
        l_text, cat="Takeaways", head="What to do with this month", size=31,
        items=(("Test now:", "Fable 5.2 (hardest tasks), Gemini 4 Carbon (new today, $2 / $10 until 30 Nov), "
                             "Muse Ember (subagents), Mistral Large 4 (data stays in Europe)."),
               ("Count per task, not per token:", "Ember and Haiku cost the same per token; on AA&#8217;s index tasks Ember is 3&#215; cheaper."),
               ("Mix models:", "a big model plans, a small one executes. Every lab now ships a family built for exactly that."),
               ("Harden:", "DNS is an exit too. Patch PHP, OpenSSH and your kernels: for PHP and OpenSSH, exploits came within hours."),
               ("EU deadline:", "label AI output of existing systems by 2 December 2026."))
    )),
]

COMMUNITY_SRC = "via api.fxtwitter.com, views on 10 Nov"
EXTRA = dict([
    ("claude-api", partial(
        l_drei, cat="Developers · Anthropic · 21 Oct", model="API 2026-10-21",
        head="The first new Claude API version since 2023 breaks old calls",
        items=(("Removed", "temperature, top_p, top_k",
                "Sending any of them returns HTTP 400, even at the default value."),
               ("Default", "SDK majors switch",
                "Python SDK 2.0.0 and the ant CLI send the new version: a routine upgrade flips it."),
               ("No rush", "2023-06-01 stays",
                "The old version is not deprecated. Pin it, or drop the sampling parameters first.")))),
    ("karpathy", partial(
        l_tweet, cat="Community · 11 Oct", model="The sharp funnel", size=27, width=1400,
        name="Andrej Karpathy", handle="@karpathy", avatar="assets/recap/karpathy-avatar.jpg",
        text="- Napkin math somewhere around 6B people (~75% of the population) have barely come in contact with LLMs at all.<br>"
             "- Around 1-2B (~20%) are casual and infrequent users of free-tier ChatGPT-like products. [&#8230;]<br>"
             "- [&#8230;] Somewhere around 20M people (0.2%) see first-hand that large, complex projects that used to take them "
             "weeks/months can now be completed by agents with a prompt. [&#8230;]<br>"
             "- And finally we get to the ~5,000 people (~0.00006%) with access to frontier-grade systems internally. "
             "<b>The external world has seen the preview.</b>",
        meta="21:12 · 11 Oct 2026 · 7.0M views")),
    ("ram-zitat", partial(
        l_statement, model="Sam Altman", size=64, top=200,
        text="&#8220;[It&#8217;s] quite terrible to have everybody [&#8230;] have a bunch of the world&#8217;s limited supply "
             "of DRAM sitting in their own computer.&#8221;",
        src="Cheeky Pint podcast with John Collison, 29 Oct 2026")),
    ("ram-tweet", partial(
        l_tweet, cat="Community · r/LocalLLaMA&#8217;s and r/OpenAI&#8217;s #1 post of the month", model="Ram Altman",
        size=56, width=1000, name="Sam Altman", handle="@sama", avatar="assets/recap/sama-avatar.jpg",
        text=f'<span style="display:block;font-size:34px;line-height:1.3;color:{MUTED}">Replying to @jestermolecule: &#8220;can u rename your x to ram altman!&#8221;</span>'
             "<br>ok yeah",
        meta="06:04 · 4 Nov 2026 · 2.5M views")),
    ("ram-meme", partial(l_fullscreen, img="assets/recap/ram-precious.jpg", bg="#C9A57A", credit="r/OpenAI, November 2026")),
    ("black-october", partial(
        l_drei, cat="Security · Wiz, 30 Oct", model="Black October",
        head="AI dev platforms were breached for the keys in your env vars",
        items=(("Who", "9 platforms in October",
                "Fireworks, Railway, Warp, Lightning AI, Northflank and more; in November also NVIDIA Brev, Trigger.dev, Notion (via Fireworks)."),
               ("What", "Your AI API keys",
                "Railway: env vars of up to ~100,000 workspaces exposed. In two traced cases, stolen keys were tried within 30 minutes."),
               ("Do this", "Rotate, scope, cap",
                "Rotate keys stored on hosting platforms, one key per service, spend limits on. Google saw victims billed $100k+ a day.")))),
])

_TERM = dict(TERMS)
# The recap in story order: releases at a glance, the frontier (Anthropic, Google, Meta), open weights (China, Europe;
# "abliterated" belongs here), agents ("AI psychosis" follows them), security, politics (the midterms explain the IPO
# dip), money, regulation, takeaways.
_X = lambda *names: [(k, EXTRA[k]) for k in names]
_SEC = dict(SECURITY)
RECAP = [*RELEASES, *FABLE, *_X("claude-api"), *GOOGLE, *_X("karpathy"), *MUSE, *CHINA, *MISTRAL,
         ("term-abliterated", _TERM["term-abliterated"]), *_X("ram-zitat", "ram-tweet", "ram-meme"),
         *AGENTS, ("term-psychosis", _TERM["term-psychosis"]),
         *[(k, _SEC[k]) for k in ("sandbox", "948-funnel", "948-preis", "php2shell-tweet", "php2shell-zeitleiste",
                                  "sshole-zitat", "sshole-fakten")], *_X("black-october"),
         *[(k, _SEC[k]) for k in ("2shell", "terminal2shell")], *POLITICS,
         *[(k, dict(IPO)[k]) for k in ("ipo-tweet", "ipo-verlauf", "ipo-zahlen", "ipo-rang", "ipo-firmen")], *EU, *TAKEAWAYS]

# ----------------------------------------------------------------- show & tell #1: Peter, T3 Code + pstack
SHOW = "assets/show-tell"
TH_T3 = dict(a="#16C784", b="#22D3EE")      # T3 Code: the teal-to-cyan of its own charts
TH_PSTACK = dict(a="#FFA931", b="#9D7BFF")  # pstack: amber workshop light + violet neon of its launch cover
HARNESS, SKILL = "Harness of choice", "Skill showcase"
HARNESS_T3, SKILL_PSTACK = f"{HARNESS}: T3 Code", f"{SKILL}: pstack"


ST_ISM = ("ism", partial(
    st_tweet, cat=SKILL, th=TH_PSTACK, name="Steve Ruiz", handle="@steveruizok",
    avatar=f"{SHOW}/pstack/steveruizok-avatar.jpg", meta="31 Oct 2026 &#183; 2.1M views &#183; 8.4K likes",
    text="good prompt &#8220;find all of the implicit state machines in my app&#8221;"))

T3_SLIDES = [
    ("t3-cover", partial(st_cover, cat=HARNESS, th=TH_T3, logo=f"{SHOW}/t3code/t3code-logo.svg", name="T3 Code",
                         tag="An open-source control plane for coding agents", url="t3.codes")),
    ("t3-poll", partial(st_poll, cat=HARNESS_T3, th=TH_T3, qs=("Who&#8217;s using it?", "Who&#8217;s heard of it?"))),
    ("t3-what", partial(
        st_what, cat=HARNESS_T3, th=TH_T3, term="One app for all your coding agents",
        lead="Drives the agents you already pay for: Codex, Claude Code, Cursor, Grok, OpenCode, Antigravity &amp; more.",
        facts=(("Launched", "7 Mar 2026 &#183; now v0.1.8 (9 Nov)"), ("Open source", "MIT &#183; 55k+ GitHub stars"),
               ("Runs on", "Windows, macOS, Linux, browser, iOS, Android"),
               ("Price", "Free &#183; bring your own subscriptions")),
        picks=(("Limits UI", "What&#8217;s left of every Claude &amp; Codex plan, when it resets, across accounts"),
               ("Many machines, remote control", "Laptop, server &amp; phone in one sidebar; agents hand work to other machines"),
               ("Integrated source control", "Worktrees, diffs, PRs &amp; stacks; it watches a PR until CI is green")))),
    ("t3-theo", partial(
        st_person, cat=HARNESS_T3, th=TH_T3, name="Theo Browne", role="@theo &#183; t3.gg",
        photo=f"{SHOW}/theo/theo-avatar.jpg",
        facts=((("youtube",), "578K subscribers"), (("twitch",), "Ex-engineer, 2017&#8211;2021"),
               (("ycombinator",), "YC alum &#183; T3 Chat"), "Has AI psychosis &#8594;"),
        tweet=dict(name="Theo - t3.gg", handle="@theo", avatar=f"{SHOW}/theo/theo-avatar.jpg", size=27, width=760,
                   meta="25 Oct 2026 &#183; 174K views",
                   text="To be fair, I haven&#8217;t shipped much since Opus 5.5 dropped. [&#8230;]<br>"
                        "- ts-rust, a complete rewrite of Typescript compiler in Rust [&#8230;]<br>"
                        "- lust-lang, an alternative toolchain for a subset of rust that compiles 100x faster<br>[&#8230;]<br>"
                        "- <b>t3os</b> (private for now), the start of my &#8220;perfect os for agents&#8221;. "
                        "Got 5 boxes running it already &#128520;<br>[&#8230;]<br>Pretty slow month."))),
    ("t3-shots", partial(st_shots, cat=HARNESS_T3, th=TH_T3,
                         shots=((f"{SHOW}/t3code/t3code-window.png",
                                 "These slides, made in T3 Code: every project in one sidebar, git on the right"),))),
    ("t3-demo", partial(st_demo, cat=HARNESS, th=TH_T3)),
]

PSTACK_SLIDES = [
    ST_ISM,
    ("pstack-cover", partial(st_cover, cat=SKILL, th=TH_PSTACK, name="pstack",
                             hero=f"{SHOW}/pstack/pstack-launch-article-cover-2026-05-25.jpg",
                             tag="poteto&#8217;s engineering skills for coding agents", url="/pstack:poteto-mode")),
    ("pstack-poteto", partial(
        st_person, cat=SKILL_PSTACK, th=TH_PSTACK, name="Lauren Tan", role="@poteto", photo=f"{SHOW}/pstack/lauren-tan.jpg",
        facts=((("xai",), "Now: Grok, SpaceX AI"), (("react",), "React Compiler core team"),
               (("cursor", "meta", "netflix"), "Before"), "pstack, open source since 25 May 2026"),
        tweet=dict(name="poteto", handle="@poteto", avatar=f"{SHOW}/pstack/poteto-avatar.jpg", size=34, width=720,
                   meta="8 Nov 2026 &#183; replying to @steveruizok",
                   text="use /create-formal-verification-skill to model these state machines, one skill per subsystem. "
                        "and use /statechart to visualize my most important user flows"))),
    ("pstack-what", partial(
        st_what, cat=SKILL_PSTACK, th=TH_PSTACK, term="Skills that make agents engineer", picks_label="What I reach for",
        lead="Her everyday workflow as agent skills: <b>/poteto-mode</b> picks a playbook, delegates, and wants proof it works.",
        facts=(("Size", "58 skills (24 of them principles), 23 playbooks"), ("Runs in", "Cursor &amp; Claude Code"),
               ("Install", '<span class="mono" style="font-size:24px;color:inherit;text-transform:none">'
                           '/plugin install pstack@cursor-plugins</span>'),
               ("Models", "Per role, multi-model panels (/setup-pstack)")),
        picks=(("/poteto-mode", "One entry point: reads the task, runs the right playbook"),
               ("/statechart", "TLA+ model &#8594; chart, with the shortest path to every broken rule"),
               ("/why &#183; /how", "Investigations that end in evidence, not vibes")))),
    ("pstack-statechart", partial(st_shots, cat=SKILL, th=TH_PSTACK,
                                  shots=((f"{SHOW}/pstack/poteto-implicit-state-machines-2026-11-05.jpg",
                                          "/statechart on poteto&#8217;s game: 11 bugs, each a path through the states"),))),
]
SHOWTELL = PSTACK_SLIDES + T3_SLIDES  # skills first, then T3 Code, ending in its live demo


QUESTIONS = [
    ("decider", partial(
        l_drei, cat="Discussion · Amazon · strandsagents.com, 9 Nov", model="Strands Decider",
        head="Amazon runs a decision model in production. Do you use any?",
        items=(("What it is", "Picks, doesn&#8217;t write",
                "State + options in, a probability per option and a confidence out. &#8220;A decision model can&#8217;t generate text.&#8221;"),
               ("In production", "Ticket routing",
                "Amazon&#8217;s internal ticket system: each ticket to one of 20 labels, replacing Claude Sonnet 4.6. "
                "A Gemma 4 E4B build on one A10G GPU."),
               ("Result", "98% cheaper",
                "$22,200 &#8594; $500 per million tickets, 4.2 s &#8594; 0.9 s per call: &#8220;millions of dollars&#8221; a year.")))),
    ("frage-agent", partial(l_frage, q="Would you give a personal agent your inbox?")),
    ("frage-zugang", partial(l_frage, q="The best models only for selected customers: fair, or a brake on small builders?", size=84)),
    ("frage-ipo", partial(l_frage, q="$1.3 trillion for Anthropic: bubble or justified?")),
    ("frage-rechenzentren", partial(l_frage, q="Could data centers become a fight in Austria too?")),
    ("frage-neu", partial(l_frage, q="Which tool or model did you discover this month?")),
]


SLIDES = [("orga", l_orga), ("agenda", l_agenda), ("website", l_website), *RECAP,
          *SHOWTELL,
          ("diskussion-tempo", partial(
              l_cadence, question="Are the frontier labs pacing themselves?",
              bands=(("2026-09-01", "2026-09-03", "1&#8211;3 Sep: all four labs ship", "end"),
                     ("2026-09-22", "2026-09-30", "22&#8211;30 Sep: again", "start")),
              note="Every model in Epoch&#8217;s list, 10 Nov 2025 &#8211; 10 Nov 2026; filled = new best of that lab. "
                   "Since April, Anthropic has set a new lab best every 2&#8211;7 weeks. Source: epoch.ai/eci")),
          ("frage-dominanz", partial(l_frage, q="Will OpenAI &amp; Anthropic still dominate in a year?")),
          *QUESTIONS,
          ("tierlist", partial(l_fullscreen, img="assets/recap/ai-tier-list.jpg", credit="@SadAlbert10 on X")),
          ("ende", l_ende)]
