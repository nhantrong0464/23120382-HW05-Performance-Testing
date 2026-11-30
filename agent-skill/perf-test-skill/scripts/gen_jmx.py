#!/usr/bin/env python3
"""
Sinh 3 test plan JMeter (Load / Stress / Spike) tu MOT file workflow.json.
Ca 3 plan dung chung 1 workflow (cung sampler/assertion/extractor/CSV), chi khac Thread Group + listener.

  python gen_jmx.py --workflow workflow.json --mssv 23120382 --date 20261129 --out <thu muc test-plans>

Ten file: {MSSV}_{Scenario}_{DATE}.jmx  (Scenario = Load | Stress | Spike)
Listener: Load = Summary Report, Stress = Aggregate Report, Spike = View Results Tree (chi loi).
Moi tham so co the override luc chay: -Jthreads -Jrampup -Jduration (Load); -Jtarget -Jsteps -Jhold
-Jstep_unit (Stress); -Jbase_threads -Jspike_threads ... (Spike); -Jthink_offset -Jthink_random -Jhost -Jport -Jdata_dir.

Dinh dang workflow.json: xem ../templates/workflow.schema.md
"""
import argparse
import json
import sys
from pathlib import Path


def esc(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def sp(name, value):
    return f'<stringProp name="{name}">{esc(value)}</stringProp>'


def bp(name, value):
    return f'<boolProp name="{name}">{"true" if value else "false"}</boolProp>'


def node(xml, children=""):
    """Phan tu JMeter + hashTree cua no."""
    return f"{xml}\n<hashTree>{children}</hashTree>\n" if children else f"{xml}\n<hashTree/>\n"


# ------------------------------------------------------------------ elements
def udv(vars_):
    items = "".join(
        f'<elementProp name="{esc(k)}" elementType="Argument">{sp("Argument.name", k)}{sp("Argument.value", v)}'
        f'{sp("Argument.metadata", "=")}</elementProp>' for k, v in vars_.items())
    return (f'<elementProp name="TestPlan.user_defined_variables" elementType="Arguments" guiclass="ArgumentsPanel" '
            f'testclass="Arguments" testname="User Defined Variables" enabled="true">'
            f'<collectionProp name="Arguments.arguments">{items}</collectionProp></elementProp>')


def http_defaults():
    return node('<ConfigTestElement guiclass="HttpDefaultsGui" testclass="ConfigTestElement" testname="HTTP Request Defaults" enabled="true">'
                '<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" testname="User Defined Variables" enabled="true"><collectionProp name="Arguments.arguments"/></elementProp>'
                + sp("HTTPSampler.protocol", "http") + sp("HTTPSampler.domain", "${HOST}") + sp("HTTPSampler.port", "${PORT}")
                + sp("HTTPSampler.contentEncoding", "UTF-8") + sp("HTTPSampler.connect_timeout", "5000")
                + sp("HTTPSampler.response_timeout", "30000") + "</ConfigTestElement>")


def header_manager(name, headers):
    hs = "".join(f'<elementProp name="" elementType="Header">{sp("Header.name", k)}{sp("Header.value", v)}</elementProp>'
                 for k, v in headers.items())
    return node(f'<HeaderManager guiclass="HeaderPanel" testclass="HeaderManager" testname="{esc(name)}" enabled="true">'
                f'<collectionProp name="HeaderManager.headers">{hs}</collectionProp></HeaderManager>')


def csv_dataset(c):
    per_vu = c.get("per_vu", False)
    return node(f'<CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="CSV {esc(c["file"])}{" (1 dong / VU)" if per_vu else ""}" enabled="true">'
                + sp("filename", "${DATA_DIR}/" + c["file"]) + sp("fileEncoding", "UTF-8") + sp("variableNames", c["vars"])
                + bp("ignoreFirstLine", True) + sp("delimiter", ",") + bp("quotedData", c.get("quoted", True))
                + bp("recycle", not per_vu) + bp("stopThread", per_vu) + sp("shareMode", "shareMode.all") + "</CSVDataSet>")


def counter():
    return node('<CounterConfig guiclass="CounterConfigGui" testclass="CounterConfig" testname="Counter iter (per user)" enabled="true">'
                + sp("CounterConfig.start", "0") + sp("CounterConfig.end", "") + sp("CounterConfig.incr", "1")
                + sp("CounterConfig.name", "iter") + sp("CounterConfig.format", "") + bp("CounterConfig.per_user", True)
                + bp("CounterConfig.reset_on_tg_iteration", False) + "</CounterConfig>")


def think_timer(label):
    return node(f'<UniformRandomTimer guiclass="UniformRandomTimerGui" testclass="UniformRandomTimer" testname="Think truoc {esc(label)}" enabled="true">'
                + sp("ConstantTimer.delay", "${THINK_OFFSET}") + sp("RandomTimer.range", "${THINK_RANDOM}") + "</UniformRandomTimer>")


def assert_code(expect):
    # Ignore Status + so khop dung ma mong doi -> 400/404 "mong doi" la success, ma khac la loi
    return node(f'<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Assert code == {esc(expect)}" enabled="true">'
                f'<collectionProp name="Asserion.test_strings">{sp("0", expect)}</collectionProp>'
                + sp("Assertion.custom_message", f"Ma phan hoi khac {expect}") + sp("Assertion.test_field", "Assertion.response_code")
                + bp("Assertion.assume_success", True) + '<intProp name="Assertion.test_type">8</intProp></ResponseAssertion>')


def json_assert(path, expected=None):
    return node(f'<JSONPathAssertion guiclass="JSONPathAssertionGui" testclass="JSONPathAssertion" testname="Assert {esc(path)}{" == " + esc(expected) if expected is not None else " ton tai"}" enabled="true">'
                + sp("JSON_PATH", path) + sp("EXPECTED_VALUE", "" if expected is None else expected)
                + bp("JSONVALIDATION", expected is not None) + bp("EXPECT_NULL", False) + bp("INVERT", False) + bp("ISREGEX", False)
                + "</JSONPathAssertion>")


def json_extract(var, path, match="1"):
    # match: "1" = phan tu dau, "0" = ngau nhien, "-1" = tat ca
    return node(f'<JSONPostProcessor guiclass="JSONPostProcessorGui" testclass="JSONPostProcessor" testname="Extract {esc(var)}" enabled="true">'
                + sp("JSONPostProcessor.referenceNames", var) + sp("JSONPostProcessor.jsonPathExprs", path)
                + sp("JSONPostProcessor.match_numbers", match) + sp("JSONPostProcessor.defaultValues", "NOT_FOUND") + "</JSONPostProcessor>")


def groovy_assert(name, script):
    return node(f'<JSR223Assertion guiclass="TestBeanGUI" testclass="JSR223Assertion" testname="{esc(name)}" enabled="true">'
                + sp("scriptLanguage", "groovy") + sp("parameters", "") + sp("filename", "") + sp("cacheKey", "true")
                + sp("script", script) + "</JSR223Assertion>")


def groovy_post(name, script):
    return node(f'<JSR223PostProcessor guiclass="TestBeanGUI" testclass="JSR223PostProcessor" testname="{esc(name)}" enabled="true">'
                + sp("scriptLanguage", "groovy") + sp("parameters", "") + sp("filename", "") + sp("cacheKey", "true")
                + sp("script", script) + "</JSR223PostProcessor>")


def assert_json_content_type():
    return node('<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="Assert Content-Type JSON (all samplers)" enabled="true">'
                f'<collectionProp name="Asserion.test_strings">{sp("0", "application/json")}</collectionProp>'
                + sp("Assertion.custom_message", "Response khong phai JSON (co the la trang loi HTML)")
                + sp("Assertion.test_field", "Assertion.response_headers") + bp("Assertion.assume_success", False)
                + '<intProp name="Assertion.test_type">16</intProp></ResponseAssertion>')


def result_action_next_loop(label):
    return node(f'<ResultAction guiclass="ResultActionGui" testclass="ResultAction" testname="{esc(label)} loi -&gt; Start Next Thread Loop" enabled="true">'
                '<intProp name="OnError.action">4</intProp></ResultAction>')


def if_controller(name, cond, children):
    return node(f'<IfController guiclass="IfControllerPanel" testclass="IfController" testname="{esc(name)}" enabled="true">'
                + sp("IfController.condition", "${__jexl3(" + cond + ")}") + bp("IfController.evaluateAll", False)
                + bp("IfController.useExpression", True) + "</IfController>", children)


def sampler(step):
    body = step.get("body")
    if isinstance(body, (dict, list)):
        body = json.dumps(body, ensure_ascii=False, separators=(",", ":"))
    args = ""
    if body is not None:
        args = (f'{bp("HTTPSampler.postBodyRaw", True)}<elementProp name="HTTPsampler.Arguments" elementType="Arguments">'
                f'<collectionProp name="Arguments.arguments"><elementProp name="" elementType="HTTPArgument">'
                f'{bp("HTTPArgument.always_encode", False)}{sp("Argument.value", body)}{sp("Argument.metadata", "=")}'
                f'</elementProp></collectionProp></elementProp>')
    else:
        args = ('<elementProp name="HTTPsampler.Arguments" elementType="Arguments" guiclass="HTTPArgumentsPanel" testclass="Arguments" enabled="true">'
                '<collectionProp name="Arguments.arguments"/></elementProp>')
    xml = (f'<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{esc(step["label"])}" enabled="true">'
           + args + sp("HTTPSampler.path", step["path"]) + sp("HTTPSampler.method", step["method"].upper())
           + bp("HTTPSampler.follow_redirects", True) + bp("HTTPSampler.auto_redirects", False)
           + bp("HTTPSampler.use_keepalive", True) + bp("HTTPSampler.DO_MULTIPART_POST", False) + "</HTTPSamplerProxy>")
    ch = ""
    if step.get("think", True):
        ch += think_timer(step["label"])
    if step.get("auth"):
        ch += header_manager("Authorization: Bearer ${token}", {"Authorization": "Bearer ${token}"})
    for var, path in step.get("extract", {}).items():
        ch += json_extract(var, path[0], str(path[1])) if isinstance(path, list) else json_extract(var, path)
    if step.get("post_groovy"):
        ch += groovy_post(f"Xu ly sau {step['label']}", step["post_groovy"])
    ch += assert_code(str(step.get("expect", "200")))
    for item in step.get("json_asserts", []):
        ch += json_assert(item[0], item[1] if len(item) > 1 else None)
    if step.get("groovy"):
        ch += groovy_assert(f"Business rule {step['label']}", step["groovy"])
    if step.get("login") or step.get("next_loop_on_error"):
        ch += result_action_next_loop(step["label"])
    return node(xml, ch)


def workflow_tree(wf):
    t = ""
    per_vu = [c for c in wf["csv"] if c.get("per_vu")]
    for c in wf["csv"]:
        if not c.get("per_vu"):
            t += csv_dataset(c)
    t += counter()
    if wf.get("assert_json_content_type"):
        t += assert_json_content_type()
    if per_vu:
        once = "".join(csv_dataset(c) for c in per_vu)
        once += node('<TestAction guiclass="TestActionGui" testclass="TestAction" testname="00_Load_User" enabled="true">'
                     '<intProp name="ActionProcessor.action">1</intProp><intProp name="ActionProcessor.target">0</intProp>'
                     + sp("ActionProcessor.duration", "0") + "</TestAction>")
        t += node('<OnceOnlyController guiclass="OnceOnlyControllerGui" testclass="OnceOnlyController" testname="00_Once_Per_VU" enabled="true"/>', once)
    for st in wf["steps"]:
        s = sampler(st)
        if st.get("login"):
            s = if_controller("IF iter % RELOGIN_EVERY == 0 OR token == NOT_FOUND",
                              '${iter} % ${RELOGIN_EVERY} == 0 || "${token}" == "NOT_FOUND"', s)
        elif st.get("when"):
            s = if_controller(f"IF {st['when']}", st["when"], s)
        t += s
    return t


def thread_group(scenario, tg_cfg, wf_children, group):
    if scenario == "Load":
        c = tg_cfg
        xml = (f'<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="TG_{esc(group)}_Load" enabled="true">'
               + sp("ThreadGroup.on_sample_error", "continue")
               + '<elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">'
               + bp("LoopController.continue_forever", False) + '<intProp name="LoopController.loops">-1</intProp></elementProp>'
               + sp("ThreadGroup.num_threads", f"${{__P(threads,{c['threads']})}}") + sp("ThreadGroup.ramp_time", f"${{__P(rampup,{c['rampup']})}}")
               + bp("ThreadGroup.scheduler", True) + sp("ThreadGroup.duration", f"${{__P(duration,{c['duration']})}}")
               + sp("ThreadGroup.delay", "0") + bp("ThreadGroup.same_user_on_next_iteration", True) + "</ThreadGroup>")
    elif scenario == "Stress":
        c = tg_cfg
        xml = (f'<com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup guiclass="com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroupGui" '
               f'testclass="com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup" testname="TG_{esc(group)}_Stress (Concurrency, {c["steps"]} bac den {c["target"]})" enabled="true">'
               '<elementProp name="ThreadGroup.main_controller" elementType="com.blazemeter.jmeter.control.VirtualUserController"/>'
               + sp("ThreadGroup.on_sample_error", "continue") + sp("TargetLevel", f"${{__P(target,{c['target']})}}")
               + sp("RampUp", f"${{__P(rampup,{c['rampup']})}}") + sp("Steps", f"${{__P(steps,{c['steps']})}}")
               + sp("Hold", f"${{__P(hold,{c['hold']})}}") + sp("LogFilename", "") + sp("Iterations", "")
               + sp("Unit", f"${{__P(step_unit,{c.get('unit', 'M')})}}")
               + "</com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup>")
    else:  # Spike
        c = tg_cfg
        P = lambda k, d: f"${{__P({k},{d})}}"
        # moi dong Ultimate TG: (so thread, delay bat dau s, ramp-up s, giu s, tat s)
        rows = [[P("base_threads", c["base"]), "0", P("base_ramp", c.get("base_ramp", 10)), P("base_hold", c["base_hold"]), "5"],
                [P("spike_threads", c["spike"]), P("spike_delay", c["spike_delay"]), P("spike_ramp", c["spike_ramp"]),
                 P("spike_hold", c["spike_hold"]), "5"]]
        coll = ""
        for i, vals in enumerate(rows):
            props = "".join(sp(f"{i}{j}", v) for j, v in enumerate(vals))
            coll += f'<collectionProp name="row{i}">{props}</collectionProp>'
        xml = (f'<kg.apc.jmeter.threads.UltimateThreadGroup guiclass="kg.apc.jmeter.threads.UltimateThreadGroupGui" testclass="kg.apc.jmeter.threads.UltimateThreadGroup" '
               f'testname="TG_{esc(group)}_Spike (Ultimate: {c["base"]} -&gt; {c["base"] + c["spike"]})" enabled="true">'
               f'<collectionProp name="ultimatethreadgroupdata">{coll}</collectionProp>'
               '<elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">'
               + bp("LoopController.continue_forever", False) + '<intProp name="LoopController.loops">-1</intProp></elementProp>'
               + sp("ThreadGroup.on_sample_error", "continue") + "</kg.apc.jmeter.threads.UltimateThreadGroup>")
    return node(xml, wf_children)


LISTENERS = {"Load": ("SummaryReport", "Summary Report", False),
             "Stress": ("StatVisualizer", "Aggregate Report", False),
             "Spike": ("ViewResultsFullVisualizer", "View Results Tree (Errors only)", True)}

SAVE_CFG = ("<time>true</time><latency>true</latency><timestamp>true</timestamp><success>true</success><label>true</label>"
            "<code>true</code><message>true</message><threadName>true</threadName><dataType>true</dataType><encoding>false</encoding>"
            "<assertions>true</assertions><subresults>true</subresults><responseData>false</responseData><samplerData>false</samplerData>"
            "<xml>false</xml><fieldNames>true</fieldNames><responseHeaders>false</responseHeaders><requestHeaders>false</requestHeaders>"
            "<responseDataOnError>false</responseDataOnError><saveAssertionResultsFailureMessage>true</saveAssertionResultsFailureMessage>"
            "<assertionsResultsToSave>0</assertionsResultsToSave><bytes>true</bytes><sentBytes>true</sentBytes><url>true</url>"
            "<threadCounts>true</threadCounts><idleTime>true</idleTime><connectTime>true</connectTime>")


def listener(scenario):
    gui, name, errors_only = LISTENERS[scenario]
    return node(f'<ResultCollector guiclass="{gui}" testclass="ResultCollector" testname="{name}" enabled="true">'
                + bp("ResultCollector.error_logging", errors_only)
                + f'<objProp><name>saveConfig</name><value class="SampleSaveConfiguration">{SAVE_CFG}</value></objProp>'
                + sp("filename", "") + "</ResultCollector>")


def build(wf, scenario, plan_name):
    think = wf.get("think_ms", {}).get(scenario.lower(), wf.get("think_ms", {}).get("default", {"offset": 1000, "random": 2000}))
    vars_ = {"HOST": f"${{__P(host,{wf['base']['host']})}}", "PORT": f"${{__P(port,{wf['base']['port']})}}",
             "RELOGIN_EVERY": f"${{__P(RELOGIN_EVERY,{wf.get('relogin_every', 3)})}}",
             "THINK_OFFSET": f"${{__P(think_offset,{think['offset']})}}", "THINK_RANDOM": f"${{__P(think_random,{think['random']})}}",
             "DATA_DIR": f"${{__P(data_dir,{wf.get('data_dir', '../data')})}}"}
    comment = (f"{plan_name} - {scenario} test nhom endpoint '{wf['group']}'. Sinh boi perf-test-skill/gen_jmx.py tu workflow.json. "
               f"{wf.get('description', '')}")
    plan = (f'<TestPlan guiclass="TestPlanGui" testclass="TestPlan" testname="{esc(plan_name)}" enabled="true">'
            + sp("TestPlan.comments", comment) + bp("TestPlan.functional_mode", False) + bp("TestPlan.tearDown_on_shutdown", True)
            + bp("TestPlan.serialize_threadgroups", False) + udv(vars_) + "</TestPlan>")
    tg = thread_group(scenario, wf["scenarios"][scenario.lower()], workflow_tree(wf) + listener(scenario), wf["group"])
    inner = http_defaults() + header_manager("HTTP Header Manager - JSON", {"Content-Type": "application/json", "Accept": "application/json"}) + tg
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<jmeterTestPlan version="1.2" properties="5.0" jmeter="5.6.3">\n<hashTree>\n'
            + node(plan, inner) + "</hashTree>\n</jmeterTestPlan>\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows cp1252 + duong dan tieng Viet
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--mssv", required=True)
    ap.add_argument("--date", required=True, help="YYYYMMDD")
    ap.add_argument("--out", required=True)
    ap.add_argument("--scenarios", default="Load,Stress,Spike")
    a = ap.parse_args()
    wf = json.loads(Path(a.workflow).read_text(encoding="utf-8"))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    import xml.dom.minidom as md
    for sc in [s.strip() for s in a.scenarios.split(",")]:
        name = f"{a.mssv}_{sc}_{a.date}"
        xml = build(wf, sc, name)
        md.parseString(xml.encode("utf-8"))  # kiem tra XML hop le truoc khi ghi
        (out / f"{name}.jmx").write_text(xml, encoding="utf-8")
        print(f"-> {out / (name + '.jmx')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
