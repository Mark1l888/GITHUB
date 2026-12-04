import ast, sys, json, hashlib, csv
RC2='/tmp/audit/src_fb/AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/'
def extract(path, name):
    src=open(path,encoding='utf-8').read()
    tree=ast.parse(src)
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            return ast.literal_eval(node.value), node.lineno, node.end_lineno
    raise KeyError(name)
if __name__=='__main__':
    for f in ['run_ac11_confirmatory.py','run_ac11_confirmatory_parallel.py']:
        m,a,b=extract(RC2+f,'DGP_SIZE_VALID_CI')
        print(f,'DGP_SIZE_VALID_CI lines',a,b,'keys',len(m),'raw tasks',sum(len(v) for v in m.values()))
        dups=[(k,len(v),len(set(v))) for k,v in m.items() if len(v)!=len(set(v))]
        print(' dup methods within a key:',dups)
        pairs={(k[0],x) for k,v in m.items() for x in v}
        trip={(k[0],k[2],x) for k,v in m.items() for x in v}
        full={(k[0],k[1],k[2],x) for k,v in m.items() for x in v}
        print(' pairs',len(pairs),'dgp×beta×method',len(trip),'full4',len(full))
        for k,v in m.items(): print('  ',k,len(v))
    a,_,_=extract(RC2+'run_ac11_confirmatory.py','DGP_SIZE_VALID_CI')
    b,_,_=extract(RC2+'run_ac11_confirmatory_parallel.py','DGP_SIZE_VALID_CI')
    print('serial map == parallel map:', a==b)
