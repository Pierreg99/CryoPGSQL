"""Build unsigned x64 MSI of Python source + launcher using WiX 4.
Requires Windows, Python 3.10+, WiX CLI on PATH. No bundled Python.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

NS="http://wixtoolset.org/schemas/v4/wxs"
ET.register_namespace("",NS)
def node(parent,tag,**attrs):
    return ET.SubElement(parent,"{"+NS+"}"+tag,attrs)

def build(out):
    root=Path(__file__).resolve().parents[1]
    out=Path(out).resolve()
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        stage=Path(d)
        source=stage/"cryopgsql"
        shutil.copytree(root/"cryopgsql",source,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
        launcher=stage/"cryopgsql.cmd"
        launcher.write_text('@echo off\nset "PYTHONPATH=%~dp0"\npython -m cryopgsql.cli %*\n',encoding="ascii")
        tree=ET.Element("{"+NS+"}Wix")
        package=node(tree,"Package",Name="SQL-OM",Manufacturer="SQL-OM maintainers",Version="0.1.0",UpgradeCode="F45D816D-AFD4-4915-BDC0-CBD35756E508",Scope="perMachine")
        node(package,"MajorUpgrade",DowngradeErrorMessage="A newer SQL-OM is installed.")
        node(package,"MediaTemplate",EmbedCab="yes")
        standard=node(package,"StandardDirectory",Id="ProgramFiles64Folder")
        target=node(standard,"Directory",Id="INSTALLFOLDER",Name="SQL-OM")
        refs=[]
        counter=0
        def add_file(parent,path):
            nonlocal counter
            counter+=1
            cid="C"+str(counter)
            component=node(parent,"Component",Id=cid,Guid="*")
            node(component,"File",Id="F"+str(counter),Source=str(path),KeyPath="yes")
            refs.append(cid)
        def walk(parent,path):
            nonlocal counter
            counter+=1
            child=node(parent,"Directory",Id="D"+str(counter),Name=path.name)
            for item in sorted(path.iterdir()):
                if item.is_dir():
                    walk(child,item)
                else:
                    add_file(child,item)
        walk(target,source)
        add_file(target,launcher)
        feature=node(package,"Feature",Id="Main",Title="SQL-OM",Level="1")
        for cid in refs:
            node(feature,"ComponentRef",Id=cid)
        wxs=stage/"sqlom.wxs"
        ET.ElementTree(tree).write(wxs,encoding="utf-8",xml_declaration=True)
        msi=out/"sqlom-0.1.0-x64.msi"
        subprocess.run(["wix","build","-arch","x64",str(wxs),"-o",str(msi)],check=True)
        print(msi)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",default="dist")
    build(parser.parse_args().out)
