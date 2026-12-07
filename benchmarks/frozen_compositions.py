"""Evaluate the inspected live additions with a separate hand-worked learner table."""
import gzip
import json
import random
from pathlib import Path
from backend.engine import alphabet
from backend.program import SCOPES
from backend import session
from .fixtures import response
from .summarize import stats

ROOT=Path(__file__).parent/"results/v0.2"
SLICES="v2/assignment_aliasing/nested/slice/inner_b/append_a/ab"
MUTATION="v2/list_mutation/nested/plus/inner_a/return_a/bc"
ROWS={
    SLICES:("[[1, 2], 2]\n[[1, 2]]",{"AL02":"[[1, 2], 2]\n[[1, 2], 2]","AL03":"[[1], 2]\n[[1, 2]]"}),
    MUTATION:("[[1, 2], 3]\nNone",{"MU01":"[[1, 2], 3]\n[[1, 2], 2]","MU02":"[[1], 3]\n[[1], 2]","MU03":"[[1, 2], 3, 2]\nNone"}),
}

def main():
    captured=json.loads((ROOT/"composition-live.json").read_text())
    additions={s:set() for s in SCOPES}
    for row in captured:
        for item in row.get("proposals",[]):
            if item["admitted"]:
                plan=item["plan"]
                f="/".join(["v2",row["expected_scope"],plan["shape"],plan["binding"],*plan["changes"],plan["read"]])
                additions[row["expected_scope"]].add(f)
    assert set.union(*additions.values())==set(ROWS)
    records=[]
    seed=1100000
    for scope,models in SCOPES.items():
        for model in models:
            for noise in (0,.05,.1,.2,.3):
                for _ in range(100):
                    seed+=1
                    for augmented in (False,True):
                        s=session.create("guided",scope=scope)
                        if augmented:
                            s["pool"].update(dict.fromkeys(sorted(additions[scope]),1))
                            session.advance(s)
                        questions=[]
                        while s["phase"]=="DIAGNOSING":
                            q=session.getq(s["current"])
                            family=q["spec"]["family"]
                            if family in ROWS:
                                default,values=ROWS[family]
                                answer=values.get(model,default)
                            else:
                                answer=response(family,model)
                            choices=alphabet(q,s["prior"])
                            assert answer in choices
                            rng=random.Random(f"{seed}/{family}")
                            if rng.random()<noise:
                                answer=rng.choice([c for c in choices if c!=answer])
                            questions.append([family,answer])
                            session.answer(s,q["id"],answer)
                        records.append(dict(seed=seed,rule=model,scope=scope,noise=noise,augmented=augmented,
                                            questions=len(questions),correct=s["model"]==model,model=s["model"],
                                            status=s["result"],observations=questions))
    summary={}
    for enabled in (False,True):
        rows=[r for r in records if r["augmented"]==enabled]
        summary["augmented" if enabled else "fixed"]=dict(n=len(rows),correct=sum(r["correct"] for r in rows),
                    unique=sum(r["model"] is not None for r in rows),mean_questions=sum(r["questions"] for r in rows)/len(rows))
    (ROOT/"composition-paired.json").write_text(json.dumps(summary,indent=2)+"\n")
    with gzip.GzipFile(str(ROOT/"composition-paired.jsonl.gz"),"wb",mtime=0) as out:
        for r in records:
            out.write((json.dumps(r,separators=(",",":"))+"\n").encode())
    print(summary)

if __name__=="__main__":
    main()
