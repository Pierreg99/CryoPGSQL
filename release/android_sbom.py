"""CycloneDX component graph for resolved Gradle configurations."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote

def convert(inventory,variant):
    graph=inventory["variants"][variant]
    refs={}
    components=[]
    for item in graph["components"]:
        key=item["id"]
        ref="urn:sqlom:gradle:"+hashlib.sha256(key.encode()).hexdigest()
        if key in refs:
            raise ValueError("Duplicate component identity")
        refs[key]=ref
        c={"type":"library","bom-ref":ref,"name":item.get("name") or key}
        if item.get("version"):
            c["version"]=item["version"]
        if item.get("group"):
            c["group"]=item["group"]
        if all(item.get(k) for k in ("group","name","version")):
            c["purl"]="pkg:maven/"+quote(item["group"],safe="")+"/"+quote(item["name"],safe="")+"@"+quote(item["version"],safe="")
        components.append(c)
    edges={ref:set() for ref in refs.values()}
    for edge in graph["edges"]:
        edges[refs[edge["from"]]].add(refs[edge["to"]])
    return {"bomFormat":"CycloneDX","specVersion":"1.5","version":1,
            "metadata":{"properties":[{"name":"sqlom:scope","value":"resolved Gradle "+variant}]},
            "components":components,
            "dependencies":[{"ref":ref,"dependsOn":sorted(edges[ref])} for ref in sorted(edges)]}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("inventory")
    p.add_argument("output")
    a=p.parse_args()
    data=json.loads(Path(a.inventory).read_text(encoding="utf-8"))
    out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
    for variant in sorted(data["variants"]):
        (out/(variant+".cdx.json")).write_text(json.dumps(convert(data,variant),indent=2)+"\n",encoding="utf-8")
