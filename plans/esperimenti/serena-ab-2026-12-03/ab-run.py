import subprocess, json, sys, os, time
S="/tmp/claude-0/-home-user/88adfcae-2714-5026-9a4d-df63efe9bbaa/scratchpad"
TASKS={
 "T1":"In scripts/ chi chiama la funzione `leggi_context` definita in scripts/misura_contesto.py? Rispondi con file e numeri di riga. Non modificare nulla.",
 "T2":"In scripts/misura_contesto.py aggiungi alla funzione `avvio` un parametro opzionale `timeout: int | None = None` che, se dato, sostituisce TIMEOUT nella chiamata a subprocess.run. Non toccare altro e non lanciare i test.",
 "T4":"Rinomina la funzione `doppie` di scripts/misura_contesto.py in `skill_doppie` e aggiorna tutti i punti del repo che la usano (codice e test). Non lanciare i test.",
 "T3":"Il test `test_aggiorna_tetto_abbassa_e_non_alza_senza_forza` in scripts/tests/test_misura_contesto.py fallisce. Trova la causa nel codice e correggila nel codice, non nel test. Puoi lanciare `python3 -m pytest scripts/tests/test_misura_contesto.py -q`.",
}
arm,task,rep=sys.argv[1:4]
wt=f"{S}/ab-{'A' if arm=='A' else 'B'}"
subprocess.run(["git","checkout","-q","."],cwd=wt)
if task=="T3": subprocess.run(["git","apply",f"{S}/bug.patch"],cwd=wt,check=True)
cmd=["claude","-p",TASKS[task],"--model","sonnet","--output-format","stream-json","--verbose",
     "--permission-mode","acceptEdits","--allowedTools","Read","Grep","Glob","Edit","Bash(python3:*)","ToolSearch","mcp__serena__*"]
if arm in("B","C"): cmd+=["--mcp-config",f"{S}/serena-mcp.json"]
if arm=="C": cmd+=["--append-system-prompt","Per navigare e modificare il codice Python usa Serena (strumento serena_repl, dopo initial_instructions): panorama dei simboli e riferimenti prima di leggere file interi."]
t0=time.time()
r=subprocess.run(cmd,cwd=wt,capture_output=True,text=True,timeout=900)
open(f"{S}/ab-out/{arm}-{task}-{rep}.jsonl","w").write(r.stdout)
res=None; tools={}; rl=None
for l in r.stdout.splitlines():
    try: e=json.loads(l)
    except: continue
    if e.get("type")=="result": res=e
    if e.get("type")=="rate_limit_event": rl=e
    if e.get("type")=="assistant":
        for c in e["message"].get("content",[]):
            if c.get("type")=="tool_use": tools[c["name"]]=tools.get(c["name"],0)+1
u=(res or {}).get("usage",{})
tot=u.get("cache_read_input_tokens",0)+u.get("cache_creation_input_tokens",0)+u.get("output_tokens",0)
diff=subprocess.run(["git","diff","--stat"],cwd=wt,capture_output=True,text=True).stdout.strip().splitlines()[-1:] 
print(json.dumps({"arm":arm,"task":task,"rep":rep,"turns":(res or {}).get("num_turns"),"cache_read":u.get("cache_read_input_tokens"),"cache_write":u.get("cache_creation_input_tokens"),"output":u.get("output_tokens"),"somma":tot,"usd":(res or {}).get("total_cost_usd"),"sec":round(time.time()-t0),"tools":tools,"diff":diff,"err":(res or {}).get("is_error"),"rl":(rl or {}).get("rate_limit_info",{}).get("utilization") if rl else None}))
