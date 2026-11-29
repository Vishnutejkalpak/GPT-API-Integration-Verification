import argparse, json, os, time, datetime, urllib.request, urllib.error
from pathlib import Path

def execute(case):
    token=os.environ.get("LOCAL_API_TOKEN", "")
    if not token: raise SystemExit("Set LOCAL_API_TOKEN")
    headers={"Content-Type":case["content_type"]}
    if case["auth"]=="valid": headers["Authorization"]="Bearer "+token
    elif case["auth"]=="invalid": headers["Authorization"]="Bearer invalid-"+token
    if case["mode"]: headers["X-Test-Mode"]=case["mode"]
    body=case["body"]
    data=None if body is None else (body if isinstance(body,str) else json.dumps(body)).encode()
    request=urllib.request.Request("http://127.0.0.1:"+os.environ.get("LOCAL_API_PORT","8765")+case["path"],data=data,headers=headers,method=case["method"])
    stamp=datetime.datetime.now(datetime.timezone.utc).isoformat(); start=time.perf_counter()
    try:
        try: response=urllib.request.urlopen(request,timeout=5)
        except urllib.error.HTTPError as exc: response=exc
        with response:
            status=response.code; obj=json.loads(response.read()); retry=response.headers.get("Retry-After")
        elapsed=round((time.perf_counter()-start)*1000,2)
        # Evidence is limited to approved structural metadata; no raw prompts or credentials.
        choice=obj.get("choices",[{}])[0] if obj.get("choices") else {}
        return {"case_id":case["id"],"utc_timestamp":stamp,"http_status":status,"latency_ms":elapsed,"response_category":obj.get("error",{}).get("code",obj.get("object",obj.get("status","unknown"))),"response_keys":sorted(obj),"model":obj.get("model"),"assistant_role":choice.get("message",{}).get("role"),"finish_reason":choice.get("finish_reason"),"usage":obj.get("usage"),"retry_after":retry}
    except (OSError,ValueError) as exc:
        return {"case_id":case["id"],"utc_timestamp":stamp,"http_status":None,"latency_ms":round((time.perf_counter()-start)*1000,2),"response_category":type(exc).__name__}
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("case",help="T01 through T14, or all");parser.add_argument("--out",type=Path);args=parser.parse_args()
    cases=json.loads((Path(__file__).resolve().parent.parent/"API_TEST_DATASET.json").read_text())
    selected=[c for c in cases if args.case in ("all",c["id"])]
    if not selected: parser.error("Unknown case")
    text=json.dumps([execute(c) for c in selected],indent=2)
    if args.out: args.out.write_text(text,encoding="utf-8")
    print(text)
