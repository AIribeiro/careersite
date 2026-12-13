"""Online assessment validation, explicit saves, optimistic revisions and toolbar tests."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from work_value_online import validate_assessment, perform, GATE_FIELDS, WORK, CALC, WORKSHOP
from work_value_online_document import online_document

ID = "00000000-0000-4000-8000-000000000001"
def sample():
    return {"version":"1.0", "project":"Synthetic test", "stage":0, "tab":"Overview",
            "gates":[{"fields":dict.fromkeys(f.split("|"),""),"check":[False]*4,
                      "hard":"Unknown","decision":"Undecided","decisionOwner":"","evidence":"","due":"","next":""}
                     for f in GATE_FIELDS],
            "work":[dict.fromkeys(WORK,"")],"calc":dict.fromkeys(CALC,0),
            "workshop":dict.fromkeys(WORKSHOP,"")}


class OnlineTests(unittest.TestCase):
    def test_explicit_save_and_no_example(self):
        for value in ({"action":"save","state":sample()}, {"action":"save","state":{**sample(),"example":True},"consent":True}):
            with patch("work_value_online._request_json") as req:
                with self.assertRaises(ValueError):
                    perform("token",value)
                req.assert_not_called()
        self.assertFalse(validate_assessment(sample())["example"])

    def test_validation(self):
        for mutation in ({"project":""},{"work":[{}]},{"gates":[]},{"calc":{**sample()["calc"],"capture":101}},{"owner_id":"spoof"}):
            with self.assertRaises(ValueError):
                validate_assessment({**sample(),**mutation})

    def test_create_and_update(self):
        meta={"id":ID,"title":"Synthetic test","revision":1,"updated_at":"2026-12-10T12:00:00Z"}
        event={"action":"save","state":sample(),"consent":True}
        with patch("work_value_online._request_json",return_value=[meta]) as req:
            self.assertEqual(perform("reader-token",event)["item"],meta)
            self.assertEqual(req.call_args.args[0],"POST")
            self.assertEqual(req.call_args.kwargs["token"],"reader-token")
            self.assertNotIn("user_id",req.call_args.kwargs["payload"])
        with patch("work_value_online._request_json",return_value=[]) as req:
            with self.assertRaisesRegex(ValueError,"changed elsewhere"):
                perform("reader-token",{**event,"id":ID,"revision":1})
            self.assertEqual(req.call_args.args[0],"PATCH")
            self.assertIn("revision=eq.1",req.call_args.args[1])

    def test_reopen_delete_and_list(self):
        meta={"id":ID,"title":"Synthetic test","revision":1,"updated_at":"2026-12-10T12:00:00Z"}
        with patch("work_value_online._request_json",return_value=[{**meta,"assessment":sample()}]):
            self.assertEqual(perform("token",{"action":"load","id":ID})["state"]["project"],"Synthetic test")
        with patch("work_value_online._request_json",return_value=[meta]) as req:
            self.assertEqual(perform("token",{"action":"list"})["items"],[meta])
            self.assertNotIn(",assessment",req.call_args.args[1])
            with self.assertRaises(ValueError):
                perform("token",{"action":"delete","id":ID,"revision":1})
            self.assertEqual(perform("token",{"action":"delete","id":ID,"revision":1,"confirmed":True})["deleted"],ID)

    def test_process_example_requires_explicit_consent(self):
        state = {**sample(), "example": True, "decision_inputs": {"quality_required": 97, "quality_observed": 96, "unowned_exceptions": 2, "model_confirmed": True}}
        with patch("work_value_online._request_json") as req:
            with self.assertRaises(ValueError):
                perform("reader-token", {"action":"process","state":state})
            req.assert_not_called()
        outcome = {"engine_version":"1.0.0","decision":"HOLD"}
        with patch("work_value_online._request_json", return_value=outcome) as req:
            self.assertEqual(perform("reader-token", {"action":"process","state":state,"consent":True})["outcome"], outcome)
            self.assertIn("rpc/wvl_process_assessment", req.call_args.args[1])
            self.assertEqual(req.call_args.kwargs["token"], "reader-token")
            self.assertTrue(req.call_args.kwargs["payload"]["p_state"]["example"])
        with patch("work_value_online._request_json") as req:
            with self.assertRaises(ValueError):
                perform("reader-token", {"action":"retain_result","state":state,"id":ID,"revision":1,"consent":True})
            req.assert_not_called()

    def test_result_retention_and_history(self):
        state = {**sample(), "decision_inputs":{"quality_observed":None,"finance_verified":False}}
        outcome = {"engine_version":"1.0.0","decision":"HOLD","saved_result_id":ID,"input_revision":2}
        with patch("work_value_online._request_json", return_value=outcome) as req:
            self.assertEqual(perform("reader-token", {"action":"retain_result","state":state,"id":ID,"revision":2,"consent":True})["outcome"], outcome)
            self.assertIn("rpc/wvl_save_result", req.call_args.args[1])
            self.assertEqual(req.call_args.kwargs["payload"]["p_revision"],2)
            self.assertEqual(req.call_args.kwargs["token"],"reader-token")
        with patch("work_value_online._request_json", return_value=[]) as req:
            self.assertEqual(perform("reader-token", {"action":"result_history","id":ID})["results"],[])
            self.assertIn("assessment_id=eq."+ID, req.call_args.args[1])
        for bad in ({"quality_required":101},{"unowned_exceptions":1.5},{"subgroup_required":101},{"subgroup_observed":-1},{"critical_misses":1.5},{"model_confirmed":"true"},{"redesign_run":-1},{"unexpected":1}):
            with self.assertRaises(ValueError):
                validate_assessment({**state,"decision_inputs":bad})

    def test_toolbar_and_no_network(self):
        original = ("<!doctype html><html><head></head><body>"
            '<header><h1>Standalone</h1></header><main><button id="save">Save locally</button><button id="export">Export assessment</button><button id="import">Import</button>'
            '<nav class="tabs"></nav></main><footer>Methodology limitations</footer><script>'
            "function save(quiet=true){try{localStorage.setItem(KEY,JSON.stringify(state));$('status').textContent=quiet?'Changes stored in this browser (export for a portable copy).':'Assessment saved in this browser.'}catch(e){$('status').textContent='Local storage unavailable. Export the assessment before closing.'}}"
            "render();\n</script></body></html>")
        demo = "const exampleSeed="+json.dumps({**sample(),"example":True})+";let state=JSON.parse"
        result = online_document(original.encode(),demo.encode(),"test-channel","Workbench")
        self.assertLess(result.index('id="save"'),result.index('id="exampleToggle"'))
        self.assertLess(result.index('id="exampleToggle"'),result.index('id="export"'))
        self.assertIn('id="onlineOpen"',result)
        self.assertIn("connect-src 'none'",result)
        self.assertIn("Privacy and storage",result)
        self.assertIn("personal=clone(state)",result)
        self.assertNotIn("<header><h1>Standalone",result)
        self.assertNotIn("<footer>",result)
        self.assertIn('class="wvl-method-note noprint"',result)
        self.assertIn("Methodology limitations",result)
        self.assertIn('type:"wvl-height"',result)
        self.assertIn("window.wvlRenderResults",result)
        self.assertIn("Process assessment",result)
        self.assertIn("subgroup_observed",result)
        self.assertIn("combined_full_first_year_net",result)
        self.assertNotIn("Legacy combined illustration:",result)
        self.assertIn("Retain result for saved revision",result)
        self.assertIn("No external model",result)
        fallback = online_document(original.encode(), None, "test-channel", "Example assessment")
        self.assertIn('"seed": null', fallback)
        self.assertIn('"startExample": false', fallback)
        self.assertIn('id="onlineOpen"', fallback)
        self.assertIn('$("exampleToggle").disabled=true', fallback)


    def test_shared_methodology_portfolio_shell(self):
        from site_reader_shell import reader_header, reader_footer
        with patch("site_reader_shell.nav", return_value='<nav class="portfolio-test-menu">Shared navigation</nav>'), patch("site_reader_shell.footer", return_value='<footer class="footer">Shared footer</footer>'):
            header = reader_header(methodology=True)
            foot = reader_footer(methodology=True)
        self.assertIn("portfolio-test-menu", header)
        self.assertIn("wvl-portfolio-hero", header)
        self.assertIn("?page=readers", header)
        self.assertIn("?page=work-value-loop", header)
        self.assertIn("Shared footer", foot)
        self.assertIn("?page=privacy", foot)
        self.assertIn("?page=work-value-demo", foot)
        self.assertNotIn("YOUR PERSONAL READING SPACE", header)

    def test_one_editor_context_retains_channel_across_formal_tabs(self):
        from work_value_online_component import render_online_workspace
        state={}
        session={"access_token":"test-token"}
        user={"id":"test-user","email_confirmed_at":"verified"}
        with patch("work_value_online_component.st.session_state",state), patch("work_value_online_component.online_document",return_value="<html></html>"), patch("work_value_online_component.COMPONENT",return_value=None) as component, patch("work_value_online_component.perform") as perform_call:
            for view in ("Workbench","Assessment","Workshop","Example assessment"):
                render_online_workspace(session,user,b"test",None,view)
                self.assertEqual(state["wvl_online_context"]["view"],"Workbench")
                if view=="Workbench": channel=state["wvl_online_context"]["channel"]
                self.assertEqual(state["wvl_online_context"]["channel"],channel)
            self.assertEqual(len({call.kwargs["key"] for call in component.call_args_list}),1)
            perform_call.assert_not_called()
            state["wvl_follow_formal_id"]={"user":"test-user","id":ID}
            perform_call.return_value={"state":sample(),"item":{"id":ID,"revision":1}}
            render_online_workspace(session,user,b"test",None,"Workbench")
            self.assertNotEqual(state["wvl_online_context"]["channel"],channel)
            self.assertEqual(state["wvl_online_context"]["saved_item"]["id"],ID)

    def test_height_messages_are_isolated_and_bounded(self):
        bridge = (ROOT / "src/work_value_component/index.html").read_text()
        self.assertIn("e.source!==frame.contentWindow", bridge)
        self.assertIn("e.data.channel!==channel", bridge)
        self.assertIn("Math.min(24000,Math.max(300", bridge)
        self.assertIn('host("streamlit:setFrameHeight",{height:currentHeight})', bridge)



if __name__=="__main__":
    unittest.main()
