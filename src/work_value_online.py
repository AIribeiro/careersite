"""Reader-scoped online assessments. All database calls use the reader's token."""
from __future__ import annotations

import json
import math
import uuid
from work_value_currency import currency_of
from site_cms import _request_json, _rest_url

TABLE = "portfolio_work_value_assessments"
META = "id,title,revision,updated_at"
TABS = ("Overview", "Assessment", "Work allocation", "Value model", "Workshop", "Results")
GATE_FIELDS = (
    "Process and boundary|Customer and outcome|Sponsor / owner|Baseline window and source|Target and guardrails|Benefit mechanism|Investment limit",
    "Step|Input and output|Actor|Touch / wait time|Failure and exception|Control purpose|Evidence / confidence|Proposed disposition",
    "Task|Necessity|Alternatives|Selected mode|Data owner|Action authority|Human review|Exception route|Cost / rationale",
    "Test and cohort|Baseline|Threshold|Result / evidence|Risk owner|Exception / recovery|Release decision|Review date",
    "Benefit ID|Mechanism|Baseline / actual|Attribution|Realization owner|Cash vs capacity|Full cost|Finance evidence|Decision / next review",
)
WORK = set("task necessary mode alternative risk data authority recovery evidence".split())
CALC = set("volume original redesign ai value capture other run investment months".split())
WORKSHOP = set("participants decision action owner due".split())
GATE = set("fields check hard decision decisionOwner evidence due next".split())
MAX_BYTES = 250_000


def _strings(mapping, expected):
    return isinstance(mapping, dict) and set(mapping) == set(expected) and all(
        isinstance(value, str) and len(value) <= 12000 for value in mapping.values()
    )


def validate_assessment(data, *, processing=False):
    if not isinstance(data, dict) or (data.get("example") is True and not processing) or data.get("version") != "1.0":
        raise ValueError("Only personal assessments can be saved online.")
    if set(data) - {"version", "example", "project", "stage", "tab", "gates", "work", "calc", "workshop", "decision_inputs", "currency"}:
        raise ValueError("Unexpected assessment fields.")
    currency_of(data)
    project = data.get("project")
    if not isinstance(project, str) or not (0 if processing else 1) <= len(project.strip()) <= 150:
        raise ValueError("Enter a process or project name (1–150 characters).")
    if type(data.get("stage")) is not int or not 0 <= data["stage"] < 5 or data.get("tab") not in TABS:
        raise ValueError("Invalid assessment navigation.")
    gates = data.get("gates")
    if not isinstance(gates, list) or len(gates) != 5:
        raise ValueError("Five instruments are required.")
    for gate, fields in zip(gates, GATE_FIELDS):
        if not isinstance(gate, dict) or set(gate) != GATE or not _strings(gate["fields"], fields.split("|")):
            raise ValueError("Invalid management instrument.")
        if not isinstance(gate["check"], list) or len(gate["check"]) != 4 or any(type(x) is not bool for x in gate["check"]):
            raise ValueError("Invalid evidence checks.")
        if gate["hard"] not in ("Unknown", "Failed", "Clear") or gate["decision"] not in ("Undecided", "Proceed", "Redesign", "Hold", "Stop"):
            raise ValueError("Invalid decision status.")
        if not all(isinstance(gate[k], str) and len(gate[k]) <= 12000 for k in ("decisionOwner", "evidence", "due", "next")):
            raise ValueError("Invalid decision record.")
    work = data.get("work")
    if not isinstance(work, list) or len(work) > 100 or not all(_strings(row, WORK) for row in work):
        raise ValueError("Invalid work allocation (maximum 100 activities).")
    calc = data.get("calc")
    # Incomplete draft inputs are allowed; negative/non-finite values cannot be saved.
    if not isinstance(calc, dict) or set(calc) != CALC or any(
        x != "" and (type(x) not in (int, float) or not math.isfinite(x) or x < 0 or x > 1e15)
        for x in calc.values()
    ):
        raise ValueError("Invalid financial inputs.")
    if calc["capture"] != "" and calc["capture"] > 100 or calc["months"] != "" and calc["months"] > 12:
        raise ValueError("Capture must be 0–100%; steady-state months 0–12.")
    if not _strings(data.get("workshop"), WORKSHOP):
        raise ValueError("Invalid workshop record.")
    if "decision_inputs" in data:
        d = data["decision_inputs"]
        flags = {"assurance_confirmed", "model_confirmed", "ai_run_attributed", "finance_verified"}
        numbers = {"quality_required", "quality_observed", "unowned_exceptions", "redesign_run", "redesign_investment", "ai_investment", "subgroup_required", "subgroup_observed", "critical_misses"}
        if not isinstance(d, dict) or set(d) - flags - numbers:
            raise ValueError("Invalid decision inputs.")
        for k, v in d.items():
            if k in flags and type(v) is not bool:
                raise ValueError("Invalid confirmation.")
            if k in numbers and v is not None:
                if type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1e15:
                    raise ValueError("Invalid decision measure.")
                if (k.startswith(("quality_", "subgroup_")) and v > 100) or (k in {"unowned_exceptions", "critical_misses"} and v != int(v)):
                    raise ValueError("Quality must be 0–100%; exceptions and critical events must be whole numbers.")
    if len(json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8")) > MAX_BYTES:
        raise ValueError("Assessment exceeds the online storage limit. Export JSON instead.")
    return {**data, "example": data.get("example") is True if processing else False, "project": project.strip()}


def _id(value):
    return str(uuid.UUID(str(value)))


def _revision(value):
    if type(value) is not int or value < 1:
        raise ValueError("Missing or invalid saved revision.")
    return value


def _rows(method, path, token, payload=None):
    if not token:
        raise ValueError("Sign in to use online saving.")
    result = _request_json(method, _rest_url(path), token=token, payload=payload,
                           prefer="return=representation" if method != "GET" else None, timeout=15)
    if not isinstance(result, list):
        raise RuntimeError("Unexpected response from online storage.")
    return result


def perform(token, event):
    """No client-supplied owner ID, no privileged credential, no silent overwrite."""
    action = event.get("action")
    if action in ("process", "retain_result"):
        if event.get("consent") is not True:
            raise ValueError("Confirm the processing notice first.")
        data = validate_assessment(event.get("state"), processing=True)
        if action == "process":
            result = _request_json("POST", _rest_url("rpc/wvl_process_assessment"), token=token,
                                   payload={"p_state": data}, timeout=25)
        else:
            if data.get("example"):
                raise ValueError("The synthetic example cannot be retained in your account.")
            result = _request_json("POST", _rest_url("rpc/wvl_save_result"), token=token,
                                   payload={"p_id": _id(event.get("id")), "p_revision": _revision(event.get("revision")), "p_state": data}, timeout=25)
        if not isinstance(result, dict) or not result.get("engine_version"):
            raise RuntimeError("Processing did not return a confirmed result.")
        return {"outcome": result}
    if action == "result_history":
        ident = _id(event.get("id"))
        return {"results": _rows("GET", "portfolio_work_value_results?assessment_id=eq." + ident + "&select=id,input_revision,engine_version,created_at,outcome&order=created_at.desc&limit=10", token)}
    if action == "list":
        return {"items": _rows("GET", TABLE + "?select=" + META + "&order=updated_at.desc&limit=100", token)}
    if action == "save":
        if event.get("consent") is not True:
            raise ValueError("Confirm the online storage notice first.")
        data = validate_assessment(event.get("state"))
        payload = {"title": data["project"], "assessment": data}
        if event.get("id"):
            ident, revision = _id(event["id"]), _revision(event.get("revision"))
            rows = _rows("PATCH", TABLE + "?id=eq." + ident + "&revision=eq." + str(revision) + "&select=" + META, token, payload)
        else:
            rows = _rows("POST", TABLE + "?select=" + META, token, payload)
        if len(rows) != 1:
            raise ValueError("Save not applied. The assessment may have changed elsewhere. Reopen it or save a new copy.")
        return {"item": rows[0], "message": "Assessment saved online."}
    if action in ("load", "delete"):
        ident = _id(event.get("id"))
        if action == "load":
            rows = _rows("GET", TABLE + "?id=eq." + ident + "&select=" + META + ",assessment", token)
            if len(rows) != 1:
                raise ValueError("Assessment is no longer available.")
            row = rows[0]
            return {"item": {k: row[k] for k in META.split(",")}, "state": validate_assessment(row["assessment"]), "message": "Assessment reopened."}
        if event.get("confirmed") is not True:
            raise ValueError("Confirm deletion first.")
        rows = _rows("DELETE", TABLE + "?id=eq." + ident + "&revision=eq." + str(_revision(event.get("revision"))) + "&select=id", token)
        if len(rows) != 1:
            raise ValueError("Deletion not applied. Refresh your saved assessments.")
        return {"deleted": ident, "message": "Saved assessment deleted."}
    raise ValueError("Unsupported online action.")
