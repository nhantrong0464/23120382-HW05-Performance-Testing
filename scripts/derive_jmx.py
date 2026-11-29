#!/usr/bin/env python3
"""
Sinh test plan Stress / Spike tu plan LOAD (nguon duy nhat cua workflow) de dam bao
"ca 3 plan cung mot workflow E2E" (yeu cau Task 1). Chi thay:
  - ten TestPlan + comment
  - gia tri mac dinh think-time
  - Thread Group cua workflow (Concurrency TG cho Stress, Ultimate TG cho Spike)
  - loai listener (moi plan 1 loai khac nhau)
  - (Stress) them Thread Group "LP_Lockout_Probe"
Moi sampler / assertion / extractor / CSV cua workflow giu NGUYEN VAN.

  python scripts/derive_jmx.py --scenario stress --mssv 23120382 --date 20261127
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / "test-plans"


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------------------------------------------------------------- Thread Groups
CONCURRENCY_TG = """<com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup guiclass="com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroupGui" testclass="com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup" testname="TG_Stress_Workflow (Concurrency: 70 -&gt; 560, 8 bac)" enabled="true">
        <elementProp name="ThreadGroup.main_controller" elementType="com.blazemeter.jmeter.control.VirtualUserController"/>
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <stringProp name="TargetLevel">${__P(target,560)}</stringProp>
        <stringProp name="RampUp">${__P(rampup,16)}</stringProp>
        <stringProp name="Steps">${__P(steps,8)}</stringProp>
        <stringProp name="Hold">${__P(hold,2)}</stringProp>
        <stringProp name="LogFilename"></stringProp>
        <stringProp name="Iterations"></stringProp>
        <stringProp name="Unit">${__P(unit,M)}</stringProp>
      </com.blazemeter.jmeter.threads.concurrency.ConcurrencyThreadGroup>"""

# Ultimate TG: moi dong = (so thread, delay khoi dong s, ramp-up s, giu s, tat s)
ULTIMATE_TG = """<kg.apc.jmeter.threads.UltimateThreadGroup guiclass="kg.apc.jmeter.threads.UltimateThreadGroupGui" testclass="kg.apc.jmeter.threads.UltimateThreadGroup" testname="TG_Spike_Workflow (Ultimate: 20 -&gt; 300 trong 10s -&gt; 20)" enabled="true">
        <collectionProp name="ultimatethreadgroupdata">
{rows}
        </collectionProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">
          <boolProp name="LoopController.continue_forever">false</boolProp>
          <intProp name="LoopController.loops">-1</intProp>
        </elementProp>
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
      </kg.apc.jmeter.threads.UltimateThreadGroup>"""


def ultimate_rows(rows):
    out = []
    for i, r in enumerate(rows):
        props = "\n".join(f'            <stringProp name="{i}{j}">{v}</stringProp>' for j, v in enumerate(r))
        out.append(f'          <collectionProp name="row{i}">\n{props}\n          </collectionProp>')
    return "\n".join(out)


# ---------------------------------------------------------------- Lockout probe (Stress)
def resp_assert(name, field, test_type, value, ignore_status=False, msg=""):
    return f"""<ResponseAssertion guiclass="AssertionGui" testclass="ResponseAssertion" testname="{esc(name)}" enabled="true">
              <collectionProp name="Asserion.test_strings">
                <stringProp name="0">{esc(value)}</stringProp>
              </collectionProp>
              <stringProp name="Assertion.custom_message">{esc(msg)}</stringProp>
              <stringProp name="Assertion.test_field">{field}</stringProp>
              <boolProp name="Assertion.assume_success">{str(ignore_status).lower()}</boolProp>
              <intProp name="Assertion.test_type">{test_type}</intProp>
            </ResponseAssertion>
            <hashTree/>"""


def login_sampler(label, password_expr, assertions):
    return f"""<HTTPSamplerProxy guiclass="HttpTestSampleGui" testclass="HTTPSamplerProxy" testname="{label}" enabled="true">
          <boolProp name="HTTPSampler.postBodyRaw">true</boolProp>
          <elementProp name="HTTPsampler.Arguments" elementType="Arguments">
            <collectionProp name="Arguments.arguments">
              <elementProp name="" elementType="HTTPArgument">
                <boolProp name="HTTPArgument.always_encode">false</boolProp>
                <stringProp name="Argument.value">{{"email":"${{lockEmail}}","password":"{password_expr}"}}</stringProp>
                <stringProp name="Argument.metadata">=</stringProp>
              </elementProp>
            </collectionProp>
          </elementProp>
          <stringProp name="HTTPSampler.path">/api/login</stringProp>
          <stringProp name="HTTPSampler.method">POST</stringProp>
          <boolProp name="HTTPSampler.follow_redirects">true</boolProp>
          <boolProp name="HTTPSampler.auto_redirects">false</boolProp>
          <boolProp name="HTTPSampler.use_keepalive">true</boolProp>
          <boolProp name="HTTPSampler.DO_MULTIPART_POST">false</boolProp>
        </HTTPSamplerProxy>
        <hashTree>
            {assertions}
        </hashTree>"""


CODE = "Assertion.response_code"
BODY = "Assertion.response_data"
EQUALS, SUBSTRING = 8, 16

PROBE_TG = f"""<ThreadGroup guiclass="ThreadGroupGui" testclass="ThreadGroup" testname="LP_Lockout_Probe (1 VU, tai khoan rieng)" enabled="true">
        <stringProp name="TestPlan.comments">Chung minh co che lockout van dung khi he thong chiu tai. Chu ky: login dung (reset bo dem) -&gt; sai -&gt; sai (bi khoa) -&gt; login dung nhung bi 403. 5 tai khoan x ~40s = ~200s &gt; 180s khoa, nen moi tai khoan da het khoa khi quay lai. Request 401/403 MONG DOI duoc danh dau success nho 'Ignore Status'. Loai cac label LP_* khi tinh error%/p95 cua workflow.</stringProp>
        <stringProp name="ThreadGroup.on_sample_error">continue</stringProp>
        <elementProp name="ThreadGroup.main_controller" elementType="LoopController" guiclass="LoopControlPanel" testclass="LoopController" testname="Loop Controller" enabled="true">
          <boolProp name="LoopController.continue_forever">false</boolProp>
          <intProp name="LoopController.loops">-1</intProp>
        </elementProp>
        <stringProp name="ThreadGroup.num_threads">1</stringProp>
        <stringProp name="ThreadGroup.ramp_time">1</stringProp>
        <boolProp name="ThreadGroup.scheduler">true</boolProp>
        <stringProp name="ThreadGroup.duration">${{__P(probe_duration,1020)}}</stringProp>
        <stringProp name="ThreadGroup.delay">${{__P(probe_delay,60)}}</stringProp>
        <boolProp name="ThreadGroup.same_user_on_next_iteration">true</boolProp>
      </ThreadGroup>
      <hashTree>
        <CSVDataSet guiclass="TestBeanGUI" testclass="CSVDataSet" testname="CSV lockout_users.csv" enabled="true">
          <stringProp name="filename">${{DATA_DIR}}/lockout_users.csv</stringProp>
          <stringProp name="fileEncoding">UTF-8</stringProp>
          <stringProp name="variableNames">lockEmail,lockPassword</stringProp>
          <boolProp name="ignoreFirstLine">true</boolProp>
          <stringProp name="delimiter">,</stringProp>
          <boolProp name="quotedData">false</boolProp>
          <boolProp name="recycle">true</boolProp>
          <boolProp name="stopThread">false</boolProp>
          <stringProp name="shareMode">shareMode.group</stringProp>
        </CSVDataSet>
        <hashTree/>
        {login_sampler("LP_1_Login_OK", "${lockPassword}",
                       resp_assert("Assert code 200 (reset bo dem)", CODE, EQUALS, "200",
                                   msg="Tai khoan probe van dang bi khoa tu chu ky truoc -> tang probe_pace"))}
        {login_sampler("LP_2_Wrong_1", "${lockPassword}_sai",
                       resp_assert("Ignore Status + code 401", CODE, EQUALS, "401", ignore_status=True))}
        {login_sampler("LP_3_Wrong_2", "${lockPassword}_sai",
                       resp_assert("Ignore Status + code 401 (tai khoan bi khoa ngay sau request nay)", CODE, EQUALS, "401", ignore_status=True))}
        {login_sampler("LP_4_Login_Locked", "${lockPassword}",
                       resp_assert("Ignore Status + code 403", CODE, EQUALS, "403", ignore_status=True,
                                   msg="Mat khau dung nhung KHONG bi khoa -&gt; lockout khong kich hoat duoi tai")
                       + "\n            "
                       + resp_assert("Body chua 'bị khóa'", BODY, SUBSTRING, "bị khóa", ignore_status=True))}
        <TestAction guiclass="TestActionGui" testclass="TestAction" testname="LP_Pace (nghi ${{__P(probe_pace,40000)}} ms)" enabled="true">
          <intProp name="ActionProcessor.action">1</intProp>
          <intProp name="ActionProcessor.target">0</intProp>
          <stringProp name="ActionProcessor.duration">${{__P(probe_pace,40000)}}</stringProp>
        </TestAction>
        <hashTree/>
      </hashTree>"""

# ---------------------------------------------------------------- Kich ban
SCENARIOS = {
    "stress": dict(
        name="Stress",
        comment=("HW05 - STRESS test EShop backend. CUNG workflow voi plan Load (sinh bang scripts/derive_jmx.py). "
                 "Concurrency Thread Group 70 -&gt; 560 VU, 8 bac x 2 phut + giu 2 phut (~18 phut; hieu chuan: analysis/calibration.md), think 0,5-1,5s, "
                 "kem LP_Lockout_Probe. Override: -Jtarget= -Jrampup= -Jsteps= -Jhold= -Junit=M|S -Jthink_offset= "
                 "-Jthink_random= -Jprobe_delay= -Jprobe_duration= -Jprobe_pace="),
        think=("500", "1000"),
        tg=CONCURRENCY_TG,
        listener=("StatVisualizer", "Aggregate Report", False),
        probe=True,
    ),
    "spike": dict(
        name="Spike",
        comment=("HW05 - SPIKE test EShop backend. CUNG workflow voi plan Load (sinh bang scripts/derive_jmx.py). "
                 "Ultimate Thread Group: nen 20 VU; +280 VU (dinh 300) sau 120s, ramp 10s, giu 60s, tat 5s; "
                 "~6 phut, think 0,5-1,5s."),
        think=("500", "1000"),
        tg=ULTIMATE_TG.format(rows=ultimate_rows([
            ("${__P(base_threads,20)}", "0", "20", "${__P(base_hold,340)}", "10"),
            ("${__P(spike_threads,280)}", "${__P(spike_delay,120)}", "${__P(spike_ramp,10)}",
             "${__P(spike_hold,60)}", "5"),
        ])),
        listener=("ViewResultsFullVisualizer", "View Results Tree (Errors only)", True),
        probe=False,
    ),
}


def derive(load_xml: str, sc: dict, plan_name: str) -> str:
    x = load_xml

    def sub1(pattern, repl, s, what):
        new, n = re.subn(pattern, lambda m: repl, s, count=1, flags=re.S)
        if n != 1:
            sys.exit(f"Khong tim thay {what} trong plan Load")
        return new

    x = sub1(r'testname="\d+_Load_\d{8}"', f'testname="{plan_name}"', x, "ten TestPlan")
    x = sub1(r'<stringProp name="TestPlan.comments">.*?</stringProp>',
             f'<stringProp name="TestPlan.comments">{sc["comment"]}</stringProp>', x, "comment")
    x = sub1(r"\$\{__P\(think_offset,\d+\)\}", "${__P(think_offset,%s)}" % sc["think"][0], x, "think_offset")
    x = sub1(r"\$\{__P\(think_random,\d+\)\}", "${__P(think_random,%s)}" % sc["think"][1], x, "think_random")
    x = sub1(r'<ThreadGroup guiclass="ThreadGroupGui".*?</ThreadGroup>', sc["tg"], x, "Thread Group workflow")
    gui, title, errors_only = sc["listener"]
    x = sub1(r'<ResultCollector guiclass="SummaryReport" testclass="ResultCollector" testname="Summary Report"',
             f'<ResultCollector guiclass="{gui}" testclass="ResultCollector" testname="{title}"', x, "listener")
    x = sub1(r'<boolProp name="ResultCollector.error_logging">false</boolProp>',
             f'<boolProp name="ResultCollector.error_logging">{str(errors_only).lower()}</boolProp>', x, "error_logging")
    if sc["probe"]:
        tail = "    </hashTree>\n  </hashTree>\n</jmeterTestPlan>"
        if not x.rstrip().endswith(tail.strip()):
            sys.exit("Cau truc cuoi file Load khac du kien")
        x = x.rstrip()[: -len(tail.strip())] + "  " + PROBE_TG + "\n" + tail + "\n"
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=SCENARIOS)
    ap.add_argument("--mssv", required=True)
    ap.add_argument("--date", required=True, help="YYYYMMDD")
    ap.add_argument("--load", help="plan Load nguon (mac dinh test-plans/{mssv}_Load_{date}.jmx)")
    a = ap.parse_args()
    sc = SCENARIOS[a.scenario]
    src = Path(a.load) if a.load else PLANS / f"{a.mssv}_Load_{a.date}.jmx"
    plan_name = f"{a.mssv}_{sc['name']}_{a.date}"
    out = PLANS / f"{plan_name}.jmx"
    out.write_text(derive(src.read_text(encoding="utf-8"), sc, plan_name), encoding="utf-8")
    import xml.dom.minidom
    xml.dom.minidom.parse(str(out))
    print(f"OK: {out.relative_to(ROOT)} (tu {src.name}, XML hop le)")


if __name__ == "__main__":
    main()
