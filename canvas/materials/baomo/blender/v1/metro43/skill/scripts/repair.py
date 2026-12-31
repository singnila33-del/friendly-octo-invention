import sys,json,pathlib,datetime
root=pathlib.Path(__file__).resolve().parent
path=(root.parent if root.name=='scripts' or root.parent.name=='白膜训练输出' else root)/'repair-history.jsonl'
def states():
    result={}
    if path.exists():
        for line in path.read_text(encoding='utf8').splitlines():
            item=json.loads(line)
            result[item['issue']]=item
    return result
def main(action,issue='',*notes):
    items=states()
    if action=='check':
        blocked=[i for i in items.values() if i['status']!='pass']
        for i in blocked: print(i['issue'],i['status'],i['count'])
        return int(bool(blocked))
    if not issue.strip() or not all(n.strip() for n in notes): return 2
    old=items.get(issue,{})
    status=old.get('status')
    count=old.get('count',0)
    if action in ('fail','regress') and notes:
        count+=1
        status='research' if action=='regress' or count>=2 or status=='pass' else 'repair'
    elif action=='study' and status=='research' and len(notes)==5:
        status='trial'
    elif action=='pass' and status in ('trial','repair') and len(notes)==3:
        status='pass'
        count=0
    else: return 2
    item=dict(issue=issue,status=status,count=count,notes=notes,time=datetime.datetime.now().isoformat())
    with path.open('a',encoding='utf8') as f: f.write(json.dumps(item,ensure_ascii=False)+'\n')
    print(issue,status,count)
    return 0
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))


