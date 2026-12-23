import hashlib, json
from pathlib import Path

digest = hashlib.sha256(Path("HandoffProof.py").read_bytes()).hexdigest()
hashes = set()
for file, expected in [("studio.json","UNCHANGED"),("rename-evidence.json","RENAMED")]:
    d = json.loads(Path(file).read_text())
    assert d["sha256"] == digest
    assert d["address"] == "0x932d6c5511fAB9C489D15BF1c90978F7A02dC3cf"
    for tx in d["transactions"]:
        assert (tx["state"],tx["outcome"],tx["execution"]) == ("finalized","accepted","FINISHED_WITH_RETURN")
        hashes.add(tx["hash"])
    a,b = d["baseline"],d["review"]
    assert a["key"] == b["key"] == d["key"]
    assert a["rid"] == b["rid"] and a["observed"][0] == b["observed"][0]
    assert a["status"] == "REGISTERED" and b["status"] == expected
    assert b["ts"]-a["ts"] >= 300
    assert (a["observed"][1] != b["observed"][1]) == (expected=="RENAMED")
    print(file, expected, b["ts"]-a["ts"])
assert len(hashes)==5
