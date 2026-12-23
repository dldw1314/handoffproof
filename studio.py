from pathlib import Path
import json, hashlib, sys
from genlayer_py import create_client, create_account
from genlayer_py.chains import studionet

src=Path("HandoffProof.py").read_bytes()
file=Path("studio.json")
account=create_account()
c=create_client(chain=studionet,account=account)
digest=hashlib.sha256(src).hexdigest()
log=json.loads(file.read_text()) if file.exists() else dict(sha256=digest,transactions=[])
assert log["sha256"]==digest

def save():
    file.write_text(json.dumps(log,indent=2))

def finish(row):
    r=c.wait_for_transaction_receipt(row["hash"],wait_until="finalized",interval=4000,retries=100)
    row.update(state=r["lifecycle"]["state"],outcome=r["lifecycle"]["outcome"],execution=r["txExecutionResultName"])
    if row["method"]=="deploy" and row["execution"]=="FINISHED_WITH_RETURN":
        log["address"]=r["data"]["contract_address"]
    save()
    print(row["state"],row["outcome"],row["execution"],log.get("address"))
    if (row["state"],row["outcome"],row["execution"])!=("finalized","accepted","FINISHED_WITH_RETURN"):
        raise RuntimeError("Inspect receipt before proceeding")

import time

def send(method,args):
    est=c.estimate_transaction_fees()
    fees={k:est[k] for k in ("distribution","feeValue","messageAllocations") if k in est}
    if method=="deploy":
        h=c.deploy_contract(code=src,args=[],fees=fees)
    else:
        h=c.write_contract(address=log["address"],function_name=method,args=args,fees=fees)
    row=dict(method=method,args=args,hash=h,sender=account.address)
    log["transactions"].append(row)
    save()
    print(method,h)
    finish(row)

def read(index):
    return c.read_contract(address=log["address"],function_name="get_case",args=[log["key"],index])

def audit():
    a,b,current=read("0"),read("1"),read("latest")
    print(a,b,current==b)
    assert a["status"]=="REGISTERED" and a["observed"]==["79586131","dldw1314/dependencyguard"]
    assert b==current and b["observed"]==a["observed"] and b["status"]=="UNCHANGED" and b["ts"]-a["ts"]>=300
    assert log["baseline"]==a
    log["review"]=b
    save()

if __name__=="__main__":
    if sys.argv[1:]==["run"]:
        assert not file.exists()
        c.fund_account(account.address,10**18)
        send("deploy",[])
        log["key"]=account.address.lower()+"-readonlydemo"
        send("register",["readonlydemo","1506676291","999"])
        log["baseline"]=read("0")
        save()
        print(log["baseline"])
        time.sleep(305)
        send("review",[log["key"]])
        audit()
    elif sys.argv[1:]==["audit"]:
        audit()
