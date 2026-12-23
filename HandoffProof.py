# v0.4.0
# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }
import json
import re
import genlayer as gl
from genlayer.storage import TreeMap
from datetime import datetime, timezone


def require(ok):
    if not ok:
        raise gl.vm.UserError("Invalid handoff, baseline or observation time")


def observe(rid):
    try:
        def fetch(path):
            r = gl.nondet.web.get("https://api.github.com/"+path, headers={"User-Agent":"HandoffProof/1.0"})
            if r.status != 200:
                raise ValueError()
            d = json.loads(r.body.decode())
            owner = d["owner"]
            name = d["full_name"].lower()
            if (d["private"] is not False or type(d["id"]) is not int or str(d["id"]) != rid
                    or type(owner["id"]) is not int or owner["id"] <= 0
                    or not re.fullmatch(r"[a-z0-9-]+/[a-z0-9_.-]+",name)
                    or name.split("/")[1] in (".","..") or owner["login"].lower()!=name.split("/")[0]):
                raise ValueError()
            return [str(owner["id"]),name]
        first = fetch("repositories/"+rid)
        if fetch("repos/"+first[1]) == first:
            return json.dumps(first)
    except Exception:
        pass
    return "null"


def now():
    return int(datetime.now(timezone.utc).timestamp())


class HandoffProof(gl.contract.Contract):
    history: TreeMap[str,str]
    heads: TreeMap[str,str]

    def __init__(self):
        pass

    @gl.public.write
    def register(self, nonce: str, repository_id: str, target_id: str) -> dict:
        require(re.fullmatch("[a-z0-9]{1,32}",nonce))
        for value in (repository_id,target_id):
            require(re.fullmatch("[1-9][0-9]{0,18}",value))
        key = str(gl.message.sender_address).lower()+"-"+nonce
        require(key not in self.heads)
        obs = json.loads(gl.eq_principle.strict_eq(lambda: observe(repository_id)))
        require(obs and obs[0]!=target_id)
        row = dict(key=key,rid=repository_id,target=target_id,original=obs[0],path=obs[1],
                   observed=obs,ts=now(),index=0,status="REGISTERED")
        self.history[key+":0"] = json.dumps(row)
        self.heads[key] = "0"
        return row

    @gl.public.write
    def review(self, key: str) -> dict:
        require(key in self.heads)
        base = json.loads(self.history[key+":0"])
        last = json.loads(self.history[key+":"+self.heads[key]])
        ts = now()
        require(ts>=last["ts"]+300)
        rid = base["rid"]
        obs = json.loads(gl.eq_principle.strict_eq(lambda: observe(rid)))
        if not obs:
            status = "INSUFFICIENT"
        elif obs[0]==base["target"]:
            status = "CONFIRMED" if last["status"] in ("TARGET_SEEN","CONFIRMED") else "TARGET_SEEN"
        elif obs[0]!=base["original"]:
            status = "OTHER_OWNER"
        else:
            status = "UNCHANGED" if obs[1]==base["path"] else "RENAMED"
        row = dict(base,observed=obs,ts=ts,index=last["index"]+1,status=status)
        index = str(row["index"])
        self.history[key+":"+index] = json.dumps(row)
        self.heads[key] = index
        return row

    @gl.public.view
    def get_case(self, key: str, index: str) -> dict:
        if key not in self.heads:
            return {}
        if index=="latest":
            index = self.heads[key]
        require(re.fullmatch("[0-9]+",index))
        k = key+":"+index
        return json.loads(self.history[k]) if k in self.history else {}
