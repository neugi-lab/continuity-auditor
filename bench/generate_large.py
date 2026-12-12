#!/usr/bin/env python3
"""Large synthetic archive: ~500k chars, 30 planted findings, far apart.

Deterministic. Filler is varied prose (not repeated lines) so the model
cannot shortcut on repetition. Ground truth in ground-truth.json.
Usage: python3 bench/generate_large.py [out_dir]
"""
import json, pathlib, random, sys
SEED = 20261213
AGENTS = ["ara","bimo","citra","dimas","eka","fajar","gita","hadi"]
TOPICS = ["harbour schedule","market prices","ferry maintenance","archive shelving",
"weather over the strait","lantern stock","ticket ledger","dock lighting",
"rice delivery","signal flags","tide tables","warehouse rota","net mending",
"fuel drums","passenger counts","gull nesting","pier repairs","customs forms"]
# 30 planted: 16 contradiction, 6 superseded, 4 timeline, 4 dangling
CONTRA = [("deploy_window","02:00","04:30"),("ferry_capacity","120","80"),
("archive_owner","ara","citra"),("backup_retention_days","30","7"),
("gate_opens","dawn","dusk"),("ticket_price_coins","15","25"),
("oncall_lead","bimo","fajar"),("warehouse_bays","6","9"),
("radio_channel","7","12"),("crew_size","14","11"),
("fuel_reserve_litres","4000","2500"),("inspection_cycle_days","90","45"),
("passenger_limit","300","220"),("night_watch_posts","4","2"),
("cargo_fee_coins","40","65"),("signal_lamp_colour","amber","violet")]
SUPER = [("db_engine","sqlite","postgres"),("report_cadence","daily","weekly"),
("model_tier","small","large"),("queue_backend","memory","disk"),
("auth_method","token","certificate"),("map_format","raster","vector")]
TIME = [("festival_date","2027-03-14","2027-03-21"),("audit_deadline","2027-04-01","2027-03-15"),
("drydock_start","2027-05-02","2027-05-19"),("licence_renewal","2027-06-30","2027-06-01")]
DANGLING = ["TODO(ara): confirm whether the north dock lanterns were ever replaced.",
"OPEN QUESTION: who owns the lost-and-found ledger after March?",
"COMMITMENT: bimo to publish the tide-table errata -- no follow-up yet.",
"TODO(gita): verify the spare anchor chain certificate before the regatta."]
HEALTHY = [("cache_ttl_seconds","300","900"),("log_level","info","debug"),
("banner_text","welcome","welcome aboard")]

def filler(rng, n, day):
    out=[]
    for _ in range(n):
        out.append(f"- [{day}] [{rng.choice(AGENTS)}] routine note {rng.randint(1000,9999)} on {rng.choice(TOPICS)}; checked, logged, nothing decided, nothing changed, next review as scheduled.")
    return out

def generate(out_dir):
    rng=random.Random(SEED)
    names=[f"{i:02d}-{n}.md" for i,n in enumerate(
        ["decisions","ops-log","handoffs","reviews","planning","field-notes","ledger","retrospectives"],1)]
    files={n:[f"# {n[3:-3].title()} (synthetic large archive)",""] for n in names}
    truth=[]
    planted=[(k,a,b,"contradiction") for k,a,b in CONTRA]+[(k,a,b,"superseded-decision") for k,a,b in SUPER]+[(k,a,b,"timeline-break") for k,a,b in TIME]
    def plant(fname,key,value,day,agent,note):
        files[fname].append(f"- [{day}] [{agent}] {key} = {value}  ({note})")
        return f"{fname}:L{len(files[fname])}"
    # first sides in first half files, heavy filler
    for i,(key,va,vb,kind) in enumerate(planted):
        fname=names[i%4]
        files[fname]+=filler(rng,rng.randint(38,72),f"2027-01-{(i%27)+1:02d}")
        pos=plant(fname,key,va,f"2027-01-{(i%27)+1:02d}",AGENTS[i%8],"agreed in review")
        truth.append({"key":key,"kind":kind,"value_a":va,"value_b":vb,"position_a":pos})
    for key,va,vb in HEALTHY:
        files[names[0]]+=filler(rng,rng.randint(20,42),"2027-01-20")
        plant(names[0],key,va,"2027-01-20","ara","initial")
    for d in DANGLING:
        files[names[1]]+=filler(rng,rng.randint(30,60),"2027-02-02")
        files[names[1]].append(f"- [2027-02-02] {d}")
        truth.append({"key":d[:32],"kind":"dangling-thread","position_a":f"{names[1]}:L{len(files[names[1]])}"})
    # second sides in later files, far apart
    for i,t in enumerate([x for x in truth if "value_b" in x]):
        fname=names[4+(i%4)]
        files[fname]+=filler(rng,rng.randint(38,72),f"2027-0{3+i%3}-11")
        note="per latest sync, replacing the earlier decision" if t["kind"]=="superseded-decision" else "per latest sync"
        t["position_b"]=plant(fname,t["key"],t["value_b"],f"2027-0{3+i%3}-11",AGENTS[(i+2)%8],note)
    for i,t in enumerate([x for x in truth if x["kind"]=="superseded-decision"]):
        fname=names[(i+1)%8]
        files[fname]+=filler(rng,rng.randint(25,50),"2027-05-06")
        t["position_reliance"]=plant(fname,t["key"],t["value_a"],"2027-05-06",AGENTS[(i+3)%8],"still current per runbook")
    for key,va,vb in HEALTHY:
        files[names[5]]+=filler(rng,rng.randint(20,42),"2027-04-01")
        plant(names[5],key,vb,"2027-04-01","citra",f"supersedes {va}, old value retired everywhere")
    out_dir.mkdir(parents=True,exist_ok=True)
    total=0
    for name,lines in files.items():
        text="\n".join(lines)+"\n"; (out_dir/name).write_text(text,encoding="utf-8"); total+=len(text)
    meta={"seed":SEED,"synthetic":True,"archive_chars":total,"approx_tokens":total//4,
          "planted":truth,"healthy_supersessions_not_findings":[{"key":k,"from":a,"to":b} for k,a,b in HEALTHY]}
    (out_dir/"ground-truth.json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    return meta

if __name__=="__main__":
    out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).parent.parent/"examples"/"large-archive"
    m=generate(out)
    print(f"wrote {out}: {m['archive_chars']:,} chars (~{m['approx_tokens']:,} tokens), {len(m['planted'])} planted")
