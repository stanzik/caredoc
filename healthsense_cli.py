#!/usr/bin/env python3
import os, json, argparse, sys
LLM_JSONL = "healthsense_agent_outputs_llm.jsonl"
BASE_JSONL = "healthsense_agent_outputs.jsonl"
def load_records():
    path = LLM_JSONL if os.path.exists(LLM_JSONL) else BASE_JSONL
    recs=[];
    if os.path.exists(path):
        with open(path,"r") as f:
            for line in f:
                try: recs.append(json.loads(line))
                except: pass
    return recs
def normalize(r):
    if "facts" in r:
        pid = r["facts"].get("patient_id","unknown")
        name = r["facts"].get("name", f"Patient {pid}")
    else:
        pid = r.get("patient_id","unknown")
        name = r.get("name", f"Patient {pid}")
    return pid, name
def find_record(recs, patient_id=None, name=None):
    for r in recs:
        pid, rname = normalize(r)
        if patient_id and str(pid)==str(patient_id): return r
        if name and rname and name.lower() in str(rname).lower(): return r
    return None
def print_record(r, json_out=False):
    if json_out: print(json.dumps(r, indent=2)); return
    pid, name = normalize(r)
    print(f"=== {name} (ID: {pid}) ===")
    print(r.get("summary",""))
    print("\n-- Risks --")
    for i,x in enumerate(r.get("risks",[]),1): print(f"{i}. {x.get('name','')} — {x.get('evidence','')} (sev: {x.get('severity','')})")
    print("\n-- Care Gaps --")
    for i,x in enumerate(r.get("care_gaps",[]),1): print(f"{i}. {x.get('name','')} — {x.get('why','')}")
    print("\n-- Next Best Actions --")
    for i,x in enumerate(r.get("next_best_actions",[]),1): print(f"{i}. {x.get('action','')}  [priority: {x.get('priority','')}, due: {x.get('due','')}]")
    llm = r.get("llm_outputs", {})
    if llm:
        print("\n-- Patient Summary (LLM) --\n" + llm.get("patient_friendly_summary",""))
        print("\n-- Care Manager Note (LLM) --\n" + llm.get("care_manager_note",""))
        print("\n-- Outreach Message (LLM) --\n" + llm.get("outreach_message",""))
def main():
    ap = argparse.ArgumentParser(description="HealthSense CLI — inspect agent outputs by patient")
    ap.add_argument("--patient-id", help="Exact patient_id to view")
    ap.add_argument("--name", help="Substring of patient name to search")
    ap.add_argument("--json", action="store_true", help="Output full JSON")
    args = ap.parse_args()
    recs = load_records()
    if not recs: print("No records found.", file=sys.stderr); sys.exit(1)
    rec = find_record(recs, patient_id=args.patient_id, name=args.name)
    if not rec: print("No matching record found.", file=sys.stderr); sys.exit(2)
    print_record(rec, json_out=args.json)
if __name__ == "__main__": main()
