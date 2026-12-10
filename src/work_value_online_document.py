"""Adapt the integrity-checked protected workbench for an isolated online component."""
from __future__ import annotations

import json
import hashlib
import re
from pathlib import Path
from work_value_online import validate_assessment

SCRIPT = Path(__file__).with_name("work_value_component") / "workspace.js"
CSP = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
       "img-src data: blob:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'")


def online_document(workbench: bytes, example: bytes | None, channel: str, view: str) -> str:
    html = workbench.decode("utf-8")
    html = html.replace("<title>Work–Value Loop |", "<title>AI Decision Studio |", 1)
    seed = None
    if example:
        demo = example.decode("utf-8")
        match = re.search(r"const exampleSeed=(\{[\s\S]*?\});let state=JSON\.parse", demo)
        if not match:
            raise ValueError("Missing example data.")
        seed = json.loads(match.group(1))
        if seed.get("example") is not True:
            raise ValueError("Example label missing.")
        validate_assessment({**seed, "example": False})
        # Explicit structured transcription of the reviewed synthetic source;
        # never attach these values to another revision or to personal inputs.
        if hashlib.sha256(example).hexdigest() == "6a5684e19151ea0921ccfab6d48e7bf1958ededf79bc7c3a6e1eb66bbb5617a0":
            seed["decision_inputs"] = {
                "quality_required": 97, "quality_observed": 96, "unowned_exceptions": 2,
                "assurance_confirmed": False, "model_confirmed": True,
                "ai_run_attributed": True, "finance_verified": False,
                "redesign_run": None, "redesign_investment": None, "ai_investment": None,
            }

    initial = {"Workbench":"Overview", "Assessment":"Assessment", "Workshop":"Workshop",
               "Example assessment":"Overview"}.get(view, "Overview")
    if "<head>" not in html or '<button id="export">' not in html or "render();\n</script>" not in html:
        raise ValueError("Unexpected workbench version.")
    html = html.replace("<head>", '<head><meta http-equiv="Content-Security-Policy" content="' + CSP + '">', 1)
    # The surrounding authenticated Reader page provides the actual portfolio chrome.
    # Preserve the original standalone HTML downloads, and retain the methodology note.
    html = re.sub(r"<header>[\s\S]*?</header>", "", html, count=1)
    html = re.sub(r"<footer>([\s\S]*?)</footer>",
                  r'<aside class="wvl-method-note noprint" aria-label="Methodology limitations">\1</aside>', html, count=1)
    html = html.replace("</head>", """<style>
body{background:#fffdf9}
main{max-width:none;padding:0 2px 8px}
.wvl-method-note{font-size:12px;color:#536779;line-height:1.55;border-top:1px solid #ddd7cb;padding:12px 2px;margin:6px 0 0}
.toolbar button,.tabs button{min-height:44px;font:600 13px/1.35 system-ui,sans-serif}
.panel,.box{border-color:#ddd7cb}
[hidden]{display:none!important}
@media(max-width:700px){main{padding:0 2px 8px}.toolbar input{flex-basis:100%;min-width:0}.toolbar button{min-height:44px}.tabs{padding-bottom:8px}}
@media print{body{background:white}.wvl-method-note{display:none!important}}
</style></head>""", 1)
    html = html.replace('<button id="export">', '<button id="exampleToggle">Example</button><button id="export">', 1)
    html = html.replace('<button id="import">', '<button id="onlineOpen" class="primary">Save online</button><button id="import">', 1)
    html = html.replace('<nav class="tabs"', '''
<div id="exampleBanner" hidden class="note" role="note"><b>GUIDED EXAMPLE · SYNTHETIC PROPERTY MAINTENANCE CASE</b><p>All evidence, roles and figures are fictional. The simulated decision is HOLD AI release: 95% overall routing accuracy versus 98%, 90% cohort accuracy versus 95%, one critical missed escalation, three unresolved exceptions and negative incremental AI economics. Explore the instruments, allocation, model and workshop. This copy is separate from your own work and cannot be saved online.</p><button id="exampleRestore">Restore example</button></div>
<section id="onlinePanel" hidden class="panel" aria-labelledby="onlineTitle">
<div class="rowline"><h2 id="onlineTitle">Save online</h2><button id="onlineClose">Close</button></div>
<p>Keep a private assessment under your verified Reader account so you can reopen it from another device. Only explicit saves are stored; this is not automatic synchronization.</p>
<details open><summary><b>Privacy and storage</b></summary><p>Your project name, assessment instruments, evidence text, work allocation, financial assumptions and workshop notes are sent to the portfolio's Supabase database when you save online. Other readers cannot access your records. Authorized database administrators may access stored information for necessary maintenance, security or legal obligations. The content is not shared with Advisory, published or used for marketing by this feature. Use fictional or de-identified data; do not enter personal data, trade secrets or client material without authorization. Saved records remain until you delete them or your account is deleted; backups may persist temporarily under the provider's backup policy. Export JSON if you need an independent copy. Contact privacy@jairribeiro.com for privacy questions.</p></details>
<p id="onlineCurrent" class="small"></p>
<label class="check"><input type="checkbox" id="onlineConsent">I understand what will be stored and confirm I am authorized to save this assessment.</label>
<div class="toolbar"><button id="onlineSave" class="primary">Save current assessment</button><button id="onlineNew">Save as new copy</button><button id="onlineRefresh">Refresh saved assessments</button></div>
<p id="onlineStatus" role="status" aria-live="polite" class="small"></p><div id="onlineList"></div>
</section>
<nav class="tabs"''', 1)
    # Only the online member version gains server processing. Offline copies stay independent.
    html = html.replace("['Overview','Assessment','Work allocation','Value model','Workshop']", "['Overview','Assessment','Work allocation','Value model','Workshop','Results']")
    html = html.replace("if(state.tab==='Value model')calcRender()}", "if(state.tab==='Value model')calcRender();if(state.tab==='Results'&&typeof window.wvlRenderResults==='function')window.wvlRenderResults()}", 1)
    html = html.replace("Edits stay in this workspace until you explicitly save online or export.", "Edits stay in this workspace until you explicitly process, save online or export.")
    # Opaque iframe storage is not reliable. Keep edits in memory; explicit local save
    # downloads a portable JSON if browser-local storage is unavailable.
    old = "function save(quiet=true){try{localStorage.setItem(KEY,JSON.stringify(state));$('status').textContent=quiet?'Changes stored in this browser (export for a portable copy).':'Assessment saved in this browser.'}catch(e){$('status').textContent='Local storage unavailable. Export the assessment before closing.'}}"
    if old not in html:
        raise ValueError("Unexpected local save implementation.")
    html = html.replace(old, "function save(quiet=true){$('status').textContent='Changes are in this workspace. Use Save online or export JSON before leaving.'}", 1)
    html = html.replace("No data is transmitted. Use Export to keep a portable copy.", "Edits stay in this workspace until you explicitly process, save online or export.", 1)
    before, marker, after = html.rpartition("render();\n</script>")
    if not marker:
        raise ValueError("Missing workbench initialization.")
    def js(value):
        return json.dumps(value, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    config = {"channel": channel, "initial": initial, "startExample": view == "Example assessment" and seed is not None, "seed": seed}
    return before + "render();\nconst onlineConfig=" + js(config) + ";\n" + SCRIPT.read_text(encoding="utf-8") + "\n" + SCRIPT.with_name("decision_results.js").read_text(encoding="utf-8") + "\n</script>" + after
