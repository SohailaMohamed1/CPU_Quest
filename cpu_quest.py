"""CPU Quest: CPU scheduling levels game."""
import base64
import streamlit as st

from cpu_art import CSS as RPG_CSS, ENEMY, INTRO, ZONES, art, say

NAMES = ["FCFS", "SJF", "SRTF", "Round Robin", "Priority",
         "Preemptive Priority", "Priority + RR"]
COLORS = ["#22D3EE", "#A78BFA", "#34D399", "#FBBF24", "#F472B6", "#60A5FA", "#FB7185"]
BG, CARD, CYAN, VIOLET = "#0B1120", "#151F33", "#22D3EE", "#A78BFA"
OK, WARN, BAD, TEXT, MUTED, LINE = "#34D399", "#FBBF24", "#FB7185", "#E2E8F0", "#94A3B8", "#263449"


# ---------- Scheduling logic (one time unit per loop) ----------
def run(alg, planes, q, aging):
    p = [dict(id=f"P{i+1}", i=i, at=a, bt=b, pr=c, rem=b, first=None, ct=0, wait=0)
         for i, (a, b, c) in enumerate(planes)]
    uses_pr = alg >= 4
    rr = alg in (3, 6)
    preemptive = alg in (2, 5, 6)

    def key(x):  # smaller value wins
        if alg == 1:
            return x["bt"]
        if alg == 2:
            return x["rem"]
        return x["pr"] if uses_pr else 0

    queue, line, choices = [], [], {}
    cur, used, t, done, switches, last = None, 0, 0, 0, 0, None
    while done < len(p):
        queue += [x for x in p if x["at"] == t]              # 1) arrivals
        if cur and rr and used >= q:                          # 2) quantum ended
            queue.append(cur)
            cur = None
        if cur and preemptive and queue and min(map(key, queue)) < key(cur):
            queue.append(cur)                                 # 3) preemption
            cur = None
        if not cur and queue:                                 # 4) choose next
            if not rr:
                queue.sort(key=lambda x: (x["at"], x["i"]))   # ties: FCFS
            cur = min(queue, key=key)
            choices[t] = [x["i"] for x in queue]              # used by the game
            queue.remove(cur)
            used = 0
            if last is not None and last != cur["i"]:
                switches += 1
        line.append(cur["i"] if cur else -1)
        for x in queue:
            x["wait"] += 1
            if aging and uses_pr and x["wait"] % 2 == 0 and x["pr"] > 0:
                x["pr"] -= 1                                  # aging
        if cur:
            if cur["first"] is None:
                cur["first"] = t
            last = cur["i"]
            cur["rem"] -= 1
            used += 1
            if cur["rem"] == 0:
                cur["ct"] = t + 1
                done += 1
                cur = None
        t += 1
    for x in p:
        x["tat"] = x["ct"] - x["at"]
        x["wt"] = x["tat"] - x["bt"]
        x["rt"] = x["first"] - x["at"]
    avg = lambda k: sum(x[k] for x in p) / len(p)
    return dict(p=p, line=line, choices=choices, switches=switches,
                wt=avg("wt"), tat=avg("tat"), rt=avg("rt"),
                util=100 * sum(x["bt"] for x in p) / t, thr=len(p) / t)


WHY = ["it arrived first", "it has the shortest burst", "it has the shortest remaining time",
       "it is next in the queue", "it has the highest priority", "it has the highest priority",
       "highest priority (equal ones take turns)"]


# ---------- Screen ----------
for name, value in [("base", "dark"), ("primaryColor", CYAN), ("backgroundColor", BG),
                    ("secondaryBackgroundColor", CARD), ("textColor", TEXT)]:
    st._config.set_option(f"theme.{name}", value)
st.set_page_config(page_title="CPU Quest", page_icon="🎮", layout="wide")

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;700&display=swap');
.stApp{background:var(--bg);color:var(--text);font-family:'IBM Plex Sans',sans-serif}
.stApp p,.stApp label,.stApp li{color:var(--text)}
.stApp h1,.stApp h2,.stApp h3,.big,.name,.title{font-family:'Chakra Petch',sans-serif;color:var(--text)}
.stApp h3{border-left:4px solid var(--cyan);padding:2px 0 2px 12px;margin-top:14px}
[data-testid="stHeader"]{background:transparent}
[data-testid="stCaptionContainer"] p,small,.muted{color:var(--muted)!important}
.panel,.card,.hero,[data-testid="stMetric"]{background:var(--card);border:1px solid var(--line);border-radius:14px}
.hero{padding:24px 30px;margin-bottom:14px;border-top:2px solid var(--cyan);box-shadow:0 -6px 30px -12px var(--cyan)}
.title{font-size:clamp(40px,6vw,64px);font-weight:700;line-height:1.1;width:fit-content;background:linear-gradient(90deg,var(--cyan),var(--violet));-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}
.start{text-align:center;padding:54px 20px}.start .title{margin:18px auto 6px}
.panel{padding:14px 18px;margin-bottom:10px}
.panel.lesson{border-left:4px solid var(--violet)}
.card{padding:14px;margin-bottom:8px;text-align:center}.card b{font-size:24px;font-family:'Chakra Petch',sans-serif}
.stElementContainer:has(.stButton),.stButton,.stButton>div,.stButton [data-testid="stTooltipIcon"],.stButton [data-testid="stTooltipHoverTarget"]{width:100%!important}
.stButton button{width:100%;border-radius:10px;border:1px solid var(--cyan);background:transparent;font-weight:700;transition:.15s}
.stButton button:hover{background:#22d3ee22;box-shadow:0 0 14px #22d3ee55;border-color:var(--cyan)}
.stButton button:focus-visible{outline:2px solid var(--violet);outline-offset:2px}
.stButton button:disabled{border-color:var(--line);background:var(--card);opacity:.55;box-shadow:none}
.stButton button:disabled p{color:var(--muted)}
.level{background:var(--card);border:1px solid var(--line);border-radius:14px;text-align:center;padding:12px 6px;min-height:142px}
.level .num{font:700 34px 'Chakra Petch',sans-serif;color:var(--muted)}
.level .name{font-size:14px;font-weight:600;min-height:42px}
.level small{font-weight:700}
.level.done{border-color:var(--ok)}.level.done .num,.level.done small{color:var(--ok)!important}
.level.next{border-color:var(--violet);box-shadow:0 0 14px #a78bfa44}.level.next .num,.level.next small{color:var(--violet)!important}
.level.playing{border-color:var(--cyan);box-shadow:0 0 18px #22d3ee66;background:#132a40}
.level.playing .num,.level.playing small{color:var(--cyan)!important}
.level.locked{border-style:dashed;opacity:.6}
.hud{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;align-items:center}
.hud b{font:700 24px 'Chakra Petch',sans-serif;color:var(--cyan)}
.life{display:inline-block;font-size:28px;margin-left:6px;color:var(--bad);text-shadow:0 0 12px var(--bad)}
.life.lost{color:var(--line);text-shadow:none}
.board{display:grid;grid-template-columns:260px 1fr;gap:18px;margin:10px 0}
@media(max-width:700px){.board{grid-template-columns:1fr}}
.cpu{padding:12px;border-radius:22px;background:repeating-linear-gradient(90deg,var(--line) 0 6px,transparent 6px 18px),var(--bg)}
.core{height:196px;border-radius:14px;background:var(--card);border:2px solid var(--line);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
.core.on{border-color:var(--cyan);box-shadow:0 0 24px #22d3ee55,inset 0 0 24px #22d3ee22}
.big{font-size:46px;font-weight:700;line-height:1.2}.core.on .big{color:var(--cyan)}
.bar{width:150px;height:9px;background:var(--line);border-radius:9px;overflow:hidden}
.bar i{display:block;height:100%;background:var(--cyan)}
.pid{display:inline-block;padding:2px 14px;border-radius:8px;border:1px solid var(--c);border-left-width:5px;background:color-mix(in srgb,var(--c) 16%,transparent);color:var(--text);font-weight:700}
.queue .pid{font-size:22px;padding:10px 20px;margin:10px 8px 0 0}
.gantt{display:flex;gap:3px;overflow-x:auto;padding:12px}
.tick{flex:1 0 40px;max-width:72px}
.seg{height:48px;border-radius:7px;display:flex;align-items:center;justify-content:center;font-weight:700;color:var(--bg);background:var(--c)}
.seg.idle{background:transparent;border:1px dashed var(--muted);color:var(--muted)}
.time{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin-top:4px}
.note{border-radius:12px;padding:12px 18px;margin:8px 0;font-weight:700;border:1px solid var(--c);border-left-width:6px;background:color-mix(in srgb,var(--c) 14%,var(--card))}
.wrap{overflow-x:auto;margin:10px 0;border:1px solid var(--line);border-radius:12px}
table.nice{width:100%;border-collapse:collapse;background:var(--card);margin:0}
table.nice th{background:#101a2c;color:var(--cyan);padding:11px;text-align:center;border:0;border-bottom:2px solid var(--line)}
table.nice td{color:var(--text);padding:9px;text-align:center;border:0;border-top:1px solid var(--line);font-variant-numeric:tabular-nums}
table.nice tr:hover td{background:#22d3ee12}
.stTextArea textarea,.stNumberInput input,[data-baseweb="select"]>div{background:var(--card)!important;color:var(--text)!important}
[data-baseweb="textarea"],[data-baseweb="select"]>div,[data-testid="stNumberInputContainer"]{border-color:var(--line)!important}
.stTextArea textarea{font-family:Consolas,monospace;font-size:18px;caret-color:var(--cyan)}
[data-baseweb="popover"] ul,[data-baseweb="popover"] li{background:var(--card);color:var(--text)!important}
[data-baseweb="popover"] li:hover{background:#22d3ee22}
[data-testid="stMetric"]{padding:12px 18px;border-top:2px solid var(--violet)}
[data-testid="stMetricValue"]{color:var(--cyan);font-family:'Chakra Petch',sans-serif}
button[data-baseweb="tab"] p{font-size:19px;font-weight:700}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--cyan)}
[data-testid="stAlert"]>div{border-radius:12px;border:1px solid var(--line)}
.chart{min-height:300px}.row{display:grid;grid-template-columns:104px 1fr 52px;gap:8px;align-items:center;margin-top:10px;font-size:12px}
.track{height:12px;background:var(--bg);border-radius:6px;overflow:hidden}.track i{display:block;height:100%;border-radius:6px}
code{color:var(--cyan)!important;background:var(--bg)!important}
"""
ROOT = (f":root{{--bg:{BG};--card:{CARD};--cyan:{CYAN};--violet:{VIOLET};--ok:{OK};--warn:{WARN};"
        f"--bad:{BAD};--text:{TEXT};--muted:{MUTED};--line:{LINE}}}")
st.markdown("<style>" + CSS + ROOT + RPG_CSS + "</style>", unsafe_allow_html=True)

LEVEL_PLANES = [(0, 5, 3), (1, 3, 1), (2, 8, 4), (3, 2, 2), (4, 4, 2)]

# Levels 5 and 6 use the same workload to make the difference clear:
# Level 5: Non-preemptive Priority
# Level 6: Preemptive Priority
PRIORITY_LEVEL_PLANES = [
    (0, 6, 3),  # P1: arrives first, medium priority
    (2, 2, 1),  # P2: arrives later, highest priority
    (3, 1, 2),  # P3: second-highest priority
    (4, 2, 4),  # P4: lowest priority
    (5, 1, 1)   # P5: highest priority; ties with P2 are resolved by FCFS
]

# Level numbers in the game are zero-based internally.
LEVEL_EXAMPLES = {
    4: PRIORITY_LEVEL_PLANES,  # Level 5
    5: PRIORITY_LEVEL_PLANES   # Level 6
}
QUANTUM = 3
# Each level teaches the concept, the selection mechanism, and the reason
# a process is selected. Keep these explanations visible in the game itself.
LESSONS = [
    {
        "concept": "FCFS serves processes in the order they arrive. It is non-preemptive.",
        "how": "Whenever the CPU becomes free, it selects the process that has been waiting the longest. Once selected, that process keeps the CPU until it finishes.",
        "why": "The selected process has the earliest arrival time among the ready processes. If arrival times are equal, the earlier input order is used."
    },
    {
        "concept": "SJF (Shortest Job First) is a non-preemptive algorithm that favors short processes.",
        "how": "Whenever the CPU becomes free, it compares the burst times of all ready processes and selects the one with the smallest burst time. It does not interrupt a running process.",
        "why": "The selected process has the smallest burst time among the processes that have already arrived. Ties are resolved by FCFS."
    },
    {
        "concept": "SRTF (Shortest Remaining Time First) is the preemptive version of SJF.",
        "how": "The scheduler keeps checking the remaining time. If a newly arrived process has a shorter remaining time than the running process, the running process is interrupted.",
        "why": "The selected process has the smallest remaining execution time among all ready processes, including the process that was already running."
    },
    {
        "concept": "Round Robin gives each ready process a fair turn using a fixed time quantum.",
        "how": f"Each process runs for at most {QUANTUM} time units in this game. If it is not finished when its quantum ends, it moves to the back of the ready queue.",
        "why": "The selected process is at the front of the ready queue. After using its quantum, it gives the next waiting process a turn."
    },
    {
        "concept": "Priority Scheduling chooses processes according to their priority. A smaller number means a higher priority.",
        "how": "Whenever the CPU becomes free, the scheduler checks the ready processes and chooses the one with the highest priority. This version is non-preemptive.",
        "why": "The selected process has the smallest priority number among the ready processes. If priorities are equal, FCFS is used."
    },
    {
        "concept": "Preemptive Priority Scheduling lets a higher-priority process interrupt the running process.",
        "how": "When a process arrives, its priority is compared with the running process. If its priority is higher, the current process is preempted and the new process gets the CPU.",
        "why": "The selected process has the highest priority (the smallest priority number) among the ready processes. A newly arrived higher-priority process can take over immediately."
    },
    {
        "concept": "Priority + Round Robin combines priority scheduling with time-sharing between equal-priority processes.",
        "how": f"The scheduler serves the highest-priority ready processes first. Processes with the same priority take turns using a quantum of {QUANTUM} time units; unfinished processes return to the back of their priority group.",
        "why": "The selected process belongs to the highest-priority ready group. Within that group, the ready-queue order decides whose turn comes next."
    }
]

s = st.session_state
s.setdefault("unlocked", 0)
s.setdefault("stars", {})


def start(level):
    planes = LEVEL_EXAMPLES.get(level, LEVEL_PLANES)
    s.level, s.res, s.t, s.lives, s.note = level, run(level, planes, QUANTUM, False), 0, 3, ""
    skip()


def skip():  # move forward while there is only one possible choice
    while s.t < len(s.res["line"]) and len(s.res["choices"].get(s.t, [])) < 2:
        s.t += 1
    if s.t == len(s.res["line"]):
        s.unlocked = max(s.unlocked, s.level + 1)
        s.stars[s.level] = max(s.stars.get(s.level, 0), s.lives)  # one star per life left


def new_game():
    s.unlocked, s.stars = 0, {}
    for k in ("level", "celebrated", "challenge"):
        s.pop(k, None)


def victory():
    if not s.get("celebrated"):
        st.balloons()
        s.celebrated = True
    st.markdown('<div class="hero start">' + art("nova", 170, "happy") + art("byte", 110, "happy") +
                f'<div class="title">City Saved!</div><p>All 7 zones secured · 700 XP · {sum(s.stars.values())}/21 stars<br>'
                'You are now a Master Scheduler.</p></div>', unsafe_allow_html=True)
    st.subheader("Final challenge")
    planes = [(0, 6, 2), (1, 2, 3), (2, 8, 1), (3, 3, 4)]
    st.write("Which algorithm gives the lowest average waiting time? (arrival, burst): "
             "P1 (0, 6) · P2 (1, 2) · P3 (2, 8) · P4 (3, 3). Round Robin quantum = 3.")
    waits = {NAMES[a]: run(a, planes, QUANTUM, False)["wt"] for a in range(4)}
    answer = st.radio("Your answer", list(waits), index=None, key="challenge")
    if answer:
        best = min(waits, key=waits.get)
        if answer == best:
            st.success(f"Correct! {best}: average waiting time {waits[best]:.2f}")
        else:
            st.error("Not the lowest. Think about which one can interrupt a long job.")
    st.button("Play again", on_click=new_game)


def pick(i):
    right = s.res["line"][s.t]
    if i == right:
        s.note = f"✅ Correct! P{i+1} runs because {WHY[s.level]}."
        s.t += 1
        skip()
    else:
        s.lives -= 1
        s.note = f"❌ Not P{i+1}. Read the rule again."


def color(i):
    return COLORS[i % len(COLORS)]


def chip(i):
    return f'<span class="pid" style="--c:{color(i)}">P{i+1}</span>'


def table(rows):
    head = "".join(f"<th>{k}</th>" for k in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{chip(int(v[1:]) - 1) if k == 'Process' else v}</td>"
                                    for k, v in row.items()) + "</tr>" for row in rows)
    st.markdown(f'<div class="wrap"><table class="nice"><tr>{head}</tr>{body}</table></div>', unsafe_allow_html=True)


def example(value):
    s.data = value


def gantt(line):
    cells = ""
    for t, i in enumerate(line):
        seg = f'<div class="seg" style="--c:{color(i)}">P{i+1}</div>' if i >= 0 else '<div class="seg idle">-</div>'
        end = t + 1 if t == len(line) - 1 else ""
        cells += f'<div class="tick">{seg}<div class="time"><span>{t}</span><span>{end}</span></div></div>'
    st.markdown(f'<div class="panel gantt">{cells or "Waiting to start"}</div>', unsafe_allow_html=True)


def results(r):
    a, b, c, d = st.columns(4)
    a.metric("Avg waiting", f"{r['wt']:.2f}")
    b.metric("Avg turnaround", f"{r['tat']:.2f}")
    c.metric("Avg response", f"{r['rt']:.2f}")
    d.metric("Context switches", r["switches"])
    table([{"Process": x["id"], "Arrival": x["at"], "Burst": x["bt"], "CT": x["ct"],
               "TAT": x["tat"], "WT": x["wt"], "Response": x["rt"]} for x in r["p"]])
    st.caption(f"CPU utilization {r['util']:.1f}% · Throughput {r['thr']:.3f}")


if not s.get("started"):
    st.markdown('<div class="hero start">' + art("nova", 170, "happy") + art("byte", 110) +
                '<div class="title">CPU Quest</div><h3 style="border:0">A Cyber RPG about CPU scheduling</h3>'
                '<p>Operating Systems Project<br>7 algorithms · 7 zones · Who gets the CPU next?</p></div>', unsafe_allow_html=True)
    st.markdown(say("Welcome, Operator. The city's CPU needs you. BYTE and I will guide you through seven zones."), unsafe_allow_html=True)
    st.columns([2, 1, 2])[1].button("▶ Start", on_click=lambda: s.update(started=True))
    st.stop()


def level_map():
    for k, col in enumerate(st.columns(7)):
        done, locked = k < s.unlocked, k > s.unlocked
        state = "done" if done else "locked" if locked else "next"
        label = "Cleared" if done else "Locked" if locked else "Current"
        if s.get("level") == k:
            state, label = state + " playing", "Playing"
        zone, tone = ZONES[k]
        col.markdown(f'<div class="level {state}" style="--z:{tone}"><div class="zone">{zone}</div><div class="num">{k+1}</div><div class="name">{NAMES[k]}</div>'
                     f'<small>{label}{" " + "★" * s.stars.get(k, 0) if done else ""}</small></div>', unsafe_allow_html=True)
        col.button("⭐ Replay" if done else "🔒" if locked else "▶ Play", key=f"lv{k}", help=NAMES[k],
                   disabled=locked, on_click=start, args=(k,))


def cpu_board(r):
    ran = r["line"][:s.t]
    i = ran[-1] if ran else -1
    if i >= 0:
        x = r["p"][i]
        left = x["bt"] - ran.count(i)
        inside = (f'<small>Last on CPU</small><div class="big">P{i+1}</div>{chip(i)}'
                  f'<div class="bar"><i style="width:{100 * ran.count(i) / x["bt"]}%"></i></div>'
                  f'<small>{"finished" if not left else f"{left} left"}</small>')
    else:
        inside = '<small>CPU</small><div class="big">?</div><small>free</small>'
    queue = "".join(chip(k) for k in r["choices"].get(s.t, []))
    st.markdown(f'<div class="board"><div class="cpu"><div class="core {"on" if i >= 0 else ""}">{inside}</div></div>'
                f'<div class="panel queue" style="margin:0"><div style="float:right;text-align:center">'
                f'{art("byte", 100, "happy" if i >= 0 else "")}<br><small>BYTE: {f"tracking P{i+1}" if i >= 0 else "CPU idle"}</small></div><b>Ready queue</b><br>{queue or "Empty"}</div></div>',
                unsafe_allow_html=True)


def chart(title, values, tone):
    top = max(values) or 1
    rows = "".join(f'<div class="row"><span>{n}</span><div class="track"><i style="width:{100 * v / top}%;'
                   f'background:{tone}"></i></div><b>{round(v, 2)}</b></div>' for n, v in zip(NAMES, values))
    st.markdown(f'<div class="panel chart"><b>{title}</b>{rows}</div>', unsafe_allow_html=True)


st.markdown('<div class="hero"><div class="title">CPU Quest</div>You are the operating system. Clear 7 levels.</div>',
            unsafe_allow_html=True)
game, sim = st.tabs(["🗺️ Levels", "📊 Simulator"])

with game:
    st.progress(s.unlocked / 7, text=f"{s.unlocked} of 7 levels cleared")
    st.markdown(f'<b>XP {s.unlocked * 100} / 700</b><div class="xp"><i style="width:{s.unlocked / 7 * 100}%"></i></div>',
                unsafe_allow_html=True)
    level_map()
    if "level" not in s:
        st.info("Press level 1 to start.")
    else:
        r = s.res
        zone, tone = ZONES[s.level]
        st.subheader(f"Level {s.level+1}: {NAMES[s.level]}")
        st.markdown(say(f"<small>Mission: {zone}</small><br>{INTRO[s.level]}", tone=tone), unsafe_allow_html=True)
        if s.level in ENEMY:
            name, who, line = ENEMY[s.level]
            st.markdown(say(line, tone=BAD, name=name, who=who), unsafe_allow_html=True)
        lesson = LESSONS[s.level]
        st.markdown(
            '<div class="panel lesson">'
            '<div style="color:var(--violet);font-weight:700;font-size:17px;margin-bottom:5px">📘 What is the algorithm?</div>'
            f'<p>{lesson["concept"]}</p>'
            '<div style="color:var(--cyan);font-weight:700;font-size:17px;margin:12px 0 5px">⚙️ How does it work?</div>'
            f'<p>{lesson["how"]}</p>'
            '<div style="color:var(--ok);font-weight:700;font-size:17px;margin:12px 0 5px">💡 Why this process?</div>'
            f'<p>{lesson["why"]}</p>'
            '</div>',
            unsafe_allow_html=True
        )
        if s.level in (4, 5):
            st.markdown(
                '<div class="panel lesson" style="margin-top:12px">'
                '<div style="color:var(--cyan);font-weight:700;font-size:18px">🧠 What happens when a process is interrupted?</div>'
                '<p><b>Preemption happens only in Level 6.</b> The interrupted process does not start over and does not lose the CPU time it already used.</p>'
                '<ol>'
                '<li>It leaves the CPU and returns to the <b>Ready Queue</b>.</li>'
                '<li>Its remaining burst time is saved (Burst Time minus the time already executed).</li>'
                '<li>The higher-priority ready process runs.</li>'
                '<li>When selected again, the interrupted process resumes from its remaining time.</li>'
                '</ol>'
                '<p><b>Important:</b> In Level 5 (Non-preemptive Priority), a running process is never interrupted. '
                'A higher-priority process must wait until the current process finishes.</p>'
                '<div style="color:var(--violet);font-weight:700;margin-top:12px">📍 Example used in both levels</div>'
                '<p>P1: (Arrival 0, Burst 6, Priority 3) · P2: (2, 2, 1) · P3: (3, 1, 2) · '
                'P4: (4, 2, 4) · P5: (5, 1, 1)</p>'
                '<p><b>Smaller priority number = higher priority.</b> If priorities are equal, FCFS decides.</p>'
                '</div>',
                unsafe_allow_html=True
            )
            if s.level == 4:
                st.markdown(
                    '<div class="panel lesson" style="margin-top:10px">'
                    '<b style="color:var(--ok)">Level 5 example — Non-preemptive</b>'
                    '<p>P1 keeps the CPU from 0 to 6, even though P2 arrives at time 2 with a higher priority. '
                    'At time 6, the ready processes are compared. P2 runs before P5 because P2 arrived first '
                    '(same priority 1). Then P5, P3, and P4 run.</p>'
                    '<p><b>Order:</b> P1 → P2 → P5 → P3 → P4</p>'
                    '</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    '<div class="panel lesson" style="margin-top:10px">'
                    '<b style="color:var(--ok)">Level 6 example — Preemptive</b>'
                    '<p>0–2: P1 runs. At time 2, P2 arrives with higher priority, so P1 is interrupted '
                    'and returns to the Ready Queue with 4 time units remaining.</p>'
                    '<p>2–4: P2 runs. 4–5: P3 runs. 5–6: P5 runs. '
                    '6–10: P1 resumes and finishes its remaining 4 units. 10–12: P4 runs.</p>'
                    '<p><b>Order:</b> P1 → P2 → P3 → P5 → P1 → P4</p>'
                    '<p><b>Remember:</b> P1 resumes with 4 units left; it does not restart from 6.</p>'
                    '</div>',
                    unsafe_allow_html=True
                )
        hearts = "".join(f'<span class="life{"" if n < s.lives else " lost"}">♥</span>' for n in range(3))
        st.markdown(f'<div class="panel hud"><b>Time {s.t}</b><div>Lives {s.lives}/3 {hearts}</div></div>',
                    unsafe_allow_html=True)
        cpu_board(r)
        gantt(r["line"][:s.t])
        if s.note:
            tone = OK if s.note.startswith("✅") else BAD
            good = s.note.startswith("✅")
            st.markdown(say(s.note, "happy" if good else "sad", OK if good else BAD, cls="" if good else "shake"),
                        unsafe_allow_html=True)
        if s.lives == 0:
            st.markdown(say("The system crashed, but you can reboot this mission.", "sad", BAD), unsafe_allow_html=True)
            st.error("Game over")
            st.button("Try again", on_click=start, args=(s.level,))
        elif s.t == len(r["line"]):
            st.markdown(say(f"🏆 Zone secured: {ZONES[s.level][0]}! Total XP: {s.unlocked * 100}", "happy", OK, cls="win"),
                        unsafe_allow_html=True)
            if s.level == 6:
                victory()
            else:
                st.success("Level cleared! The next level is open.")
            results(r)
        else:
            st.write("**Who gets the CPU now?**")
            waiting = sorted(r["choices"][s.t])
            for i, col in zip(waiting, st.columns(len(waiting))):
                x = r["p"][i]
                left = x["bt"] - r["line"][:s.t].count(i)
                col.markdown(f'<div class="card" style="border-top:4px solid {color(i)}"><b>P{i+1}</b><br>'
                             f'Arrival {x["at"]}<br>Burst {x["bt"]} · Left {left}<br>Priority {x["pr"]}</div>',
                             unsafe_allow_html=True)
                col.button(f"Run P{i+1}", key=f"run{i}", on_click=pick, args=(i,))

with sim:
    st.markdown(say("This is the simulation deck. Enter your own processes and compare all seven algorithms.", tone=VIOLET),
                unsafe_allow_html=True)
    st.markdown('<div class="panel"><b>How to use</b><br>1. Write one process per line: arrival, burst, priority. '
                'Example: <code>0 24 3</code><br>2. Click outside the box (or Ctrl + Enter).<br>'
                '3. Choose an algorithm. The chart and tables update by themselves.</div>', unsafe_allow_html=True)
    s.setdefault("data", "0 24 3\n0 3 1\n0 3 2")
    e1, e2, e3, e4 = st.columns(4)
    e1.button("Lecture: convoy", on_click=example, args=("0 24 3\n0 3 1\n0 3 2",))
    e4.button("Convoy: short first", on_click=example, args=("0 3 1\n0 3 2\n0 24 3",))
    e2.button("Different arrivals", on_click=example, args=("0 8 3\n1 4 1\n2 9 4\n3 5 2",))
    e3.button("Starvation (try Aging)", on_click=example, args=("0 4 1\n0 3 5\n2 4 1\n5 4 1\n8 4 1",))
    text = st.text_area("Processes, one per line: arrival burst priority", key="data")
    one, two, three = st.columns(3)
    alg = one.selectbox("Algorithm", NAMES)
    q = two.number_input("Quantum", 1, 50, 4)
    aging = three.checkbox("Aging")
    try:
        planes = [tuple(map(int, l.split())) for l in text.split("\n") if l.strip()]
        ok = planes and all(len(x) == 3 and 0 <= x[0] <= 200 and 1 <= x[1] <= 200 and x[2] >= 0 for x in planes)
    except ValueError:
        ok = False
    if not ok:
        st.error("Each line needs 3 whole numbers. Burst is 1 to 200.")
    else:
        r = run(NAMES.index(alg), planes, q, aging)
        if NAMES.index(alg) in (3, 6):
            if q >= max(x[1] for x in planes):
                st.warning("Large quantum: Round Robin now behaves like FCFS.")
            elif q <= 1:
                st.warning("Very small quantum: too much time is lost in context switches.")
        st.subheader("Step by step")
        total = len(r["line"])
        step = st.slider("Move the time forward", 0, total, total, key=f"step-{alg}-{text}-{q}-{aging}")
        gantt(r["line"][:step])
        for t, ids in r["choices"].items():
            if step - 4 <= t < step:
                i = r["line"][t]
                st.write(f"t={t}: P{i+1} gets the CPU. {LESSONS[NAMES.index(alg)]['why']}")
        table([{"Process": x["id"], "Burst": x["bt"], "Remaining": x["bt"] - r["line"][:step].count(x["i"]),
                "State": "not arrived" if x["at"] > step else "finished" if x["ct"] <= step else "running or waiting"}
               for x in r["p"]])
        st.subheader("Final results")
        results(r)
        st.subheader("Starvation and Aging (Priority)")
        before, after = run(4, planes, q, False), run(4, planes, q, True)
        table([{"Process": a["id"], "Priority": a["pr"], "Waiting without aging": b["wt"], "Waiting with aging": c["wt"]}
               for a, b, c in zip([dict(id=f"P{k+1}", pr=x[2]) for k, x in enumerate(planes)], before["p"], after["p"])])
        st.caption("Aging: every 2 time units of waiting, the priority number drops by 1.")
        st.subheader("Compare all algorithms (average waiting time)")
        every = [run(a, planes, q, aging) for a in range(7)]
        for col, (title, key), tone in zip(st.columns(3), [("Avg WT", "wt"), ("Avg TAT", "tat"),
                                           ("Context switches", "switches")], [CYAN, VIOLET, OK]):
            with col:
                chart(title, [x[key] for x in every], tone)
        table([{"Algorithm": NAMES[a], "Avg WT": round(x["wt"], 2), "Avg TAT": round(x["tat"], 2),
                   "Switches": x["switches"]} for a, x in enumerate(every)])

    st.subheader("Test cases from the lecture (Chapter 5)")
    convoy = [(0, 24, 3), (0, 3, 1), (0, 3, 2)]
    # (name, algorithm, processes (arrival, burst, priority), quantum, avg WT, avg TAT) from Chapter 5
    lecture = [
        ("FCFS: P1, P2, P3 (p.8)", 0, convoy, 4, 17, 27),
        ("FCFS: P2, P3, P1 (p.10)", 0, [(0, 3, 1), (0, 3, 2), (0, 24, 3)], 4, 3, 13),
        ("SJF: four processes (p.13)", 1, [(0, 6, 0), (0, 8, 0), (0, 7, 0), (0, 3, 0)], 4, 7, 13),
        ("SJF with arrivals (p.16)", 1, [(0, 1, 0), (1, 4, 0), (2, 7, 0), (3, 5, 0)], 4, 2.5, 6.75),
        ("SRTF (p.18)", 2, [(0, 8, 0), (1, 4, 0), (2, 9, 0), (3, 5, 0)], 4, 6.5, 13),
        ("Priority (p.21)", 4, [(0, 10, 3), (0, 1, 1), (0, 2, 4), (0, 1, 5), (0, 5, 2)], 4, 8.2, 12),
        ("Round Robin, q=4 (p.24)", 3, convoy, 4, 5.67, 15.67)]
    # Chapter 5 has no worked example for these two, so they were calculated by hand
    extra = [("Preemptive Priority", 5, [(0, 8, 3), (1, 4, 1), (2, 9, 4), (3, 5, 2)], 4, 6.5, 13),
             ("Priority + RR, q=3", 6, [(0, 4, 1), (0, 5, 1), (0, 3, 2)], 3, 5.33, 9.33)]

    def check(cases):
        rows = []
        for name, a, data, quantum, wt, tat in cases:
            r = run(a, data, quantum, False)
            got_wt, got_tat = round(r["wt"], 2), round(r["tat"], 2)
            rows.append({"Case": name, "Expected WT": wt, "Program WT": f"{got_wt:.2f}",
                         "Expected TAT": tat, "Program TAT": f"{got_tat:.2f}",
                         "Result": "✅ Pass" if (got_wt, got_tat) == (wt, tat) else "❌ Fail"})
        table(rows)

    check(lecture)
    st.subheader("Extra cases (not in the lecture)")
    check(extra)
