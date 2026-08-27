from pathlib import Path
import ast,builtins,re,sys
import xml.etree.ElementTree as ET
BT=chr(96)
SVG_RE=re.compile(r"<svg\b.*?</svg>",re.S)
UNIT_RE=re.compile(r"^# 知识单元 (\d+)：(.+)——“",re.M)
ANCHOR_RE=re.compile(r"#### 本单元代码锚点\s+说明：.*?\n\n"+BT*3+r"python\n(.*?)\n"+BT*3,re.S)
BUILT=set(dir(builtins))
def check(path):
 text=path.read_text(encoding="utf-8"); errors=[]
 units=UNIT_RE.findall(text); svgs=SVG_RE.findall(text); anchors=ANCHOR_RE.findall(text)
 if len(units)!=10: errors.append(f"units={len(units)}")
 if len(svgs)!=10: errors.append(f"svgs={len(svgs)}")
 if len(anchors)!=10: errors.append(f"anchors={len(anchors)}")
 for i,(unit,svg) in enumerate(zip(units,svgs),1):
  number,title=unit
  if "…" in svg or "..." in svg: errors.append(f"svg{i}:ellipsis")
  if "[:" in svg or ":]" in svg: errors.append(f"svg{i}:slice-marker")
  if "<line " in svg or "<marker " in svg: errors.append(f"svg{i}:unexpected-arrow")
  try: root=ET.fromstring(svg)
  except ET.ParseError as exc:
   errors.append(f"svg{i}:xml:{exc}"); continue
  ns="{http://www.w3.org/2000/svg}"
  tn=root.find(ns+"title"); dn=root.find(ns+"desc")
  if tn is None or (tn.text or "")!=title: errors.append(f"svg{i}:title-not-full")
  if dn is None or title not in (dn.text or ""): errors.append(f"svg{i}:desc-not-full")
  for node in root.findall(".//"+ns+"text"):
   value="".join(node.itertext()).strip()
   if value.endswith(("、","与","和","或","的","为","把")): errors.append(f"svg{i}:half:{value}")
 for i,source in enumerate(anchors,1):
  try: tree=ast.parse(source); compile(source,f"{path.name}:u{i}","exec")
  except SyntaxError as exc:
   errors.append(f"anchor{i}:syntax:{exc}"); continue
  funcs=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
  if len(funcs)!=1: errors.append(f"anchor{i}:functions={len(funcs)}"); continue
  fn=funcs[0]; args={a.arg for a in fn.args.args+fn.args.kwonlyargs}
  loaded={n.id for n in ast.walk(fn) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
  stored={n.id for n in ast.walk(fn) if isinstance(n,ast.Name) and isinstance(n.ctx,(ast.Store,ast.Param))}
  unused=args-loaded; undefined=loaded-stored-args-BUILT
  if unused: errors.append(f"anchor{i}:unused={sorted(unused)}")
  if undefined: errors.append(f"anchor{i}:undefined={sorted(undefined)}")
 print(path.name,{"units":len(units),"svgs":len(svgs),"anchors":len(anchors),"errors":errors})
 return errors
bad=[]
for arg in sys.argv[1:]: bad.extend(check(Path(arg)))
raise SystemExit(bool(bad))
