from __future__ import annotations
import ast,builtins,json,re,sys,unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

BT=chr(96)
SVG_RE=re.compile(r'<svg\b.*?</svg>',re.S)
UNIT_RE=re.compile(r'^# 知识单元 (\d+)：(.+)——“',re.M)
ANCHOR_RE=re.compile(r'#### 本单元代码锚点\s+.*?\n\n'+BT*3+r'python\n(.*?)\n'+BT*3,re.S)
BUILT=set(dir(builtins))
HALF=('、','与','和','或','的','为','把','到','及','→','/')
NO_ARROW={'compare','matrix','stack'}

def width_of(text,font):
    return sum(1.0 if unicodedata.east_asian_width(ch) in {'W','F'} else .56 for ch in text)*font

def split_units(text):
    ms=list(re.finditer(r'^# 知识单元 (\d+)：',text,re.M)); out=[]
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else text.find('# 速查卡',m.start())
        out.append((int(m.group(1)),text[m.start():end]))
    return out

def validate(path):
    text=path.read_text(encoding='utf-8'); errors=[]; units=split_units(text)
    if [n for n,_ in units] != list(range(1,11)): errors.append('unit_numbers')
    for number,body in units:
        for suffix,title in (('0','运行验证'),('1','开篇点题'),('2','逐行拆解'),('3','知识点总结'),('4','Java 对照表'),('5','动手实验')):
            if f'## {number}.{suffix} {title}' not in body: errors.append(f'U{number}:section:{suffix}')
        if body.count('### 简单案例')!=1 or body.count('### 中等案例')!=1 or body.count('### 困难案例')!=1: errors.append(f'U{number}:cases')
        if body.count('**这一段想教会我什么**')!=3: errors.append(f'U{number}:takeaways')
        if '| 概念 | Python | Java |' not in body: errors.append(f'U{number}:java')
        if '**正常/边界实验：**' not in body or '**破坏实验：**' not in body: errors.append(f'U{number}:experiments')
        anchor=re.search(r'#### 本单元代码锚点\s+.*?'+BT*3+r'python\n(.*?)\n'+BT*3+r'\s+#### 逐行代码讲解',body,re.S)
        table=re.search(r'#### 逐行代码讲解\s+(.*?)\n### 简单案例',body,re.S)
        if not anchor or not table: errors.append(f'U{number}:anchor_or_table'); continue
        code_lines=[line for line in anchor.group(1).splitlines() if line.strip()]
        table_rows=re.findall(r'^\|\s*(\d+)\s*\|',table.group(1),re.M)
        if table_rows != [str(i) for i in range(1,len(code_lines)+1)]: errors.append(f'U{number}:line_coverage:{len(table_rows)}/{len(code_lines)}')
    anchors=ANCHOR_RE.findall(text)
    if len(anchors)!=10: errors.append(f'anchors={len(anchors)}')
    for index,source in enumerate(anchors,1):
        try:
            tree=ast.parse(source); compile(source,f'{path.name}:U{index}','exec')
        except SyntaxError as exc:
            errors.append(f'U{index}:syntax:{exc}'); continue
        funcs=[node for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))]
        if len(funcs)!=1: errors.append(f'U{index}:function_count'); continue
        fn=funcs[0]; args={arg.arg for arg in fn.args.args+fn.args.kwonlyargs}
        loaded={node.id for node in ast.walk(fn) if isinstance(node,ast.Name) and isinstance(node.ctx,ast.Load)}
        stored={node.id for node in ast.walk(fn) if isinstance(node,ast.Name) and isinstance(node.ctx,(ast.Store,ast.Param))}
        unused=args-loaded; undefined=loaded-stored-args-BUILT
        if unused: errors.append(f'U{index}:unused:{sorted(unused)}')
        if undefined: errors.append(f'U{index}:undefined:{sorted(undefined)}')
        if any(name in {'gate_ok','runtime_raw','physical_raw','health_ok','breaker_ok'} or name.endswith('_ok') for name in args): errors.append(f'U{index}:opaque_arg')
        if fn.name.endswith('gate') and any(isinstance(node,ast.Return) and isinstance(node.value,(ast.Name,ast.Constant)) for node in ast.walk(fn)): errors.append(f'U{index}:opaque_gate_return')
    svgs=SVG_RE.findall(text)
    if len(svgs)!=10: errors.append(f'svgs={len(svgs)}')
    descs=[]
    titles=[title for _,title in UNIT_RE.findall(text)]
    for index,raw in enumerate(svgs,1):
        if '…' in raw or '...' in raw: errors.append(f'svg{index}:ellipsis')
        try: root=ET.fromstring(raw)
        except ET.ParseError as exc: errors.append(f'svg{index}:xml:{exc}'); continue
        ns='{http://www.w3.org/2000/svg}'
        title=root.find(ns+'title'); desc=root.find(ns+'desc')
        if title is None or (title.text or '') != titles[index-1]: errors.append(f'svg{index}:title')
        if desc is None or titles[index-1] not in (desc.text or ''): errors.append(f'svg{index}:desc')
        else: descs.append(desc.text or '')
        visible=[]
        for node in root.iter():
            tag=node.tag.rsplit('}',1)[-1]
            if tag=='rect':
                x=float(node.attrib['x']);y=float(node.attrib['y']);w=float(node.attrib['width']);h=float(node.attrib['height'])
                if x<0 or y<0 or x+w>680 or y+h>300: errors.append(f'svg{index}:bounds')
            if tag=='text':
                value=''.join(node.itertext()).strip(); visible.append(value)
                if value.endswith(HALF): errors.append(f'svg{index}:half:{value}')
                x=float(node.attrib.get('x',0)); font=float(node.attrib.get('font-size',11)); width=width_of(value,font)
                left=x-width/2 if node.attrib.get('text-anchor')=='middle' else x
                if left<6 or left+width>674: errors.append(f'svg{index}:overflow:{value}')
        if len(visible)!=len(set(visible)): errors.append(f'svg{index}:duplicate_visible_text')
    if len(descs)!=len(set(descs)): errors.append('duplicate_desc')
    for token in ('all(conditions)','gate_ok','runtime_raw','physical_raw','health_ok','breaker_ok'):
        if token in text: errors.append('opaque_token:'+token)
    required_phrases=('107/107','46','PARTIAL 0/7','PARTIAL 0/12','P/N','QuestionCard exact-9','InterviewAttempt exact-12','RecordedInterviewArtifact exact-9','RunnableExerciseEvidence exact-12','SystemDesignAttempt exact-10','StarFact exact-12','W15GateItem exact-5')
    for phrase in required_phrases:
        if phrase not in text: errors.append('missing_phrase:'+phrase)
    result={'file':path.name,'bytes':path.stat().st_size,'lines':text.count('\n')+1,'units':len(units),'anchors':len(anchors),'svgs':len(svgs),'errors':errors}
    print(json.dumps(result,ensure_ascii=False)); return errors

bad=[]
for arg in sys.argv[1:]: bad.extend(validate(Path(arg)))
raise SystemExit(bool(bad))
