"""Embedded vector art and story text for CPU Quest (no external files)."""
import base64

C, V, D, INK, G, R = "#22D3EE", "#A78BFA", "#151F33", "#0B1120", "#34D399", "#FB7185"
ZONES = [("The Starting Point", C), ("The Efficiency Lab", G), ("The Time Reactor", "#60A5FA"),
         ("The Quantum Arena", V), ("The Command Center", "#FBBF24"), ("The Defense Zone", R),
         ("The Final Core", "#F472B6")]
INTRO = ["Operator, I'm NOVA. Processes are lining up. Serve them in the order they arrive.",
         "The lab is overloaded. Clear the short jobs first.",
         "The reactor is unstable. Watch the remaining time every time someone arrives.",
         "Welcome to the arena. Everyone gets a turn, but only for one quantum.",
         "You're in command. The smallest priority number wins.",
         "Defend the CPU. A more urgent newcomer takes over at once.",
         "The Final Core. Priority decides, and equals take turns."]
_ghost = ("The Starvation Ghost", "ghost", "Low-priority processes may wait a very long time.")
_time = ("The Time Keeper", "keeper", "When the quantum ends, the process goes to the back.")
ENEMY = {1: ("The Overloader", "over", "Long jobs pile up waiting behind each other."),
         3: _time, 4: _ghost, 5: _ghost, 6: _time}


def _eyes(mood, y, x1, x2, col):
    if mood == "happy":
        return "".join(f'<path d="M{x-6} {y+2}q6-9 12 0" fill="none" stroke="{col}" stroke-width="4"/>' for x in (x1, x2))
    if mood == "sad":
        return "".join(f'<path d="M{x-6} {y-2}q6 7 12 0" fill="none" stroke="{col}" stroke-width="4"/>' for x in (x1, x2))
    return "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{col}"/>' for x in (x1, x2))


def _nova(m):
    mouth = {"happy": "M50 72q10 10 20 0", "sad": "M52 77q8-7 16 0"}.get(m, "M52 73q8 5 16 0")
    return (f'<ellipse cx="60" cy="142" rx="44" ry="6" fill="{C}" opacity=".35"/>'
            f'<path d="M22 92Q10 8 60 10T98 92L82 80H38Z" fill="{V}"/>'
            f'<path d="M24 138q4-44 36-44t36 44Z" fill="{D}" stroke="{C}" stroke-width="3"/>'
            f'<path d="M50 96l10 18 10-18" fill="none" stroke="{V}" stroke-width="3"/>'
            f'<ellipse cx="60" cy="57" rx="27" ry="33" fill="#c9f4fb"/>'
            f'<path d="M31 56Q28 16 64 19q30 5 26 40Q72 50 67 32Q56 52 31 56Z" fill="{V}"/>'
            f'{_eyes(m, 61, 48, 72, INK)}<path d="{mouth}" fill="none" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="90" cy="62" r="6" fill="{C}"/>')


def _byte(m):
    col = {"happy": G, "sad": R}.get(m, C)
    return (f'<ellipse cx="60" cy="140" rx="28" ry="5" fill="{col}" opacity=".35"/>'
            f'<path d="M60 36V18" stroke="{V}" stroke-width="4"/><circle cx="60" cy="16" r="7" fill="{col}"/>'
            f'<rect x="24" y="36" width="72" height="66" rx="28" fill="{D}" stroke="{col}" stroke-width="4"/>'
            f'<rect x="35" y="50" width="50" height="32" rx="14" fill="{INK}"/>{_eyes(m, 66, 48, 72, col)}'
            f'<path d="M22 66L6 80M98 66l16 14M48 108l-4 14M72 108l4 14" stroke="{V}" stroke-width="7" stroke-linecap="round"/>')


def _enemy(kind):
    if kind == "ghost":
        return (f'<path d="M22 132V62a38 40 0 0 1 76 0v70l-13-12-12 12-13-12-13 12-12-12Z" fill="{V}" opacity=".65"/>'
                + _eyes("", 62, 46, 74, INK))
    if kind == "keeper":
        return (f'<circle cx="60" cy="76" r="48" fill="{D}" stroke="#FBBF24" stroke-width="6"/>'
                f'<path d="M60 76V40M60 76l24 14" stroke="#FBBF24" stroke-width="5"/>{_eyes("", 98, 46, 74, C)}')
    return (f'<path d="M14 132l8-70 22 14 16-52 16 52 22-14 8 70Z" fill="{D}" stroke="{R}" stroke-width="5"/>'
            f'<path d="M36 90l18 8M84 90l-18 8M42 118h36" stroke="{R}" stroke-width="6"/>')


def art(who, width=100, mood=""):
    body = _nova(mood) if who == "nova" else _byte(mood) if who == "byte" else _enemy(who)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 150">{body}</svg>'
    return (f'<img class="hover" width="{width}" alt="{who}" '
            f'src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}">')


def say(text, mood="", tone=C, name="NOVA", who="nova", cls=""):
    return (f'<div class="scene {cls}" style="--z:{tone}">{art(who, 92, mood)}'
            f'<div class="talk"><b>{name}</b><br>{text}</div></div>')


CSS = """
.stApp{background:radial-gradient(circle at 10% 0,#22d3ee1c,transparent 40%),radial-gradient(circle at 90% 10%,#a78bfa22,transparent 40%),#0B1120}
.scene{display:flex;gap:16px;align-items:center;padding:14px 18px;margin:8px 0;border:1px solid var(--z);border-radius:18px;background:linear-gradient(transparent 60%,color-mix(in srgb,var(--z) 14%,transparent)),repeating-linear-gradient(90deg,transparent 0 39px,#ffffff08 39px 40px),#151F33}
.talk{flex:1;font-size:17px}.talk b{color:var(--z);font-family:'Chakra Petch',sans-serif}
.hover{animation:hover 3s ease-in-out infinite;flex-shrink:0}@keyframes hover{50%{transform:translateY(-6px)}}
.win{animation:win .7s ease-out;text-align:center;justify-content:center;box-shadow:0 0 40px #34d39966}@keyframes win{from{transform:scale(.6);opacity:0}}
.shake{animation:shake .4s}@keyframes shake{25%{transform:translateX(-9px)}75%{transform:translateX(9px)}}
.level{border-top:4px solid var(--z);background:linear-gradient(color-mix(in srgb,var(--z) 18%,transparent),transparent),#151F33;min-height:178px}
.level .zone{font-size:12px;min-height:38px;color:var(--z)}
.queue .pid{border-radius:999px;box-shadow:0 0 12px var(--c)}
.seg{box-shadow:0 0 10px color-mix(in srgb,var(--c,transparent) 60%,transparent)}
.xp{height:14px;background:#0B1120;border:1px solid #263449;border-radius:9px;overflow:hidden;margin:6px 0 14px}.xp i{display:block;height:100%;background:linear-gradient(90deg,#22D3EE,#A78BFA)}
@media(prefers-reduced-motion:reduce){.hover,.win,.shake{animation:none}}
"""
