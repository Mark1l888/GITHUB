# Static/pure audit: parses source with ast (never imports the runners, never touches RNG).
import ast, json, csv, hashlib, subprocess, itertools, collections, sys
OUT='/tmp/audit/out/'
C='fb1ff3a41f49b7eb9f1ecca08c8639d648471d25'
RC2='AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/'
def show(path): return subprocess.check_output(['git','-C','/tmp/audit/repo','show',f'{C}:{path}']).decode('utf-8')
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def top(tree,name):
    for n in tree.body:
        if isinstance(n,ast.Assign) and any(getattr(t,'id',None)==name for t in n.targets): return n
        if isinstance(n,ast.FunctionDef) and n.name==name: return n
    raise KeyError(name)
res={}
srcs={}; trees={}
for tag,path in [('RC2_serial',RC2+'run_ac11_confirmatory.py'),('RC2_parallel',RC2+'run_ac11_confirmatory_parallel.py'),
                 ('RC3code_serial','02_SOURCE_CODE/run_ac11_confirmatory.py'),('RC3code_parallel','02_SOURCE_CODE/run_ac11_confirmatory_parallel.py')]:
    srcs[tag]=show(path); trees[tag]=ast.parse(srcs[tag])
    res[f'{tag}_file_sha256']=sha(subprocess.check_output(['git','-C','/tmp/audit/repo','show',f'{C}:{path}']))
def seg(tag,name):
    n=top(trees[tag],name); return n, ast.get_source_segment(srcs[tag],n), n.lineno, n.end_lineno
# 1. identical implementation serial vs parallel (AST-level, docstrings excluded for function)
def strip_doc(fn):
    fn=ast.parse(ast.get_source_segment_text) if False else fn
    return fn
def dump_nodoc(n):
    body=n.body[1:] if isinstance(n.body[0],ast.Expr) and isinstance(getattr(n.body[0],'value',None),ast.Constant) and isinstance(n.body[0].value.value,str) else n.body
    return ast.dump(ast.Module(body=body,type_ignores=[])), ast.dump(n.args)
res['comp_seed_lines']={}
for t in ['RC2_serial','RC2_parallel','RC3code_serial','RC3code_parallel']:
    n,s,a,b=seg(t,'comp_seed'); res['comp_seed_lines'][t]=[a,b]
res['comp_seed_ast_identical_RC2_serial_vs_parallel']= dump_nodoc(seg('RC2_serial','comp_seed')[0])==dump_nodoc(seg('RC2_parallel','comp_seed')[0])
res['DGP_TAGS_identical']=ast.literal_eval(top(trees['RC2_serial'],'DGP_TAGS').value)==ast.literal_eval(top(trees['RC2_parallel'],'DGP_TAGS').value)
res['METHOD_TAGS_identical']=ast.literal_eval(top(trees['RC2_serial'],'METHOD_TAGS').value)==ast.literal_eval(top(trees['RC2_parallel'],'METHOD_TAGS').value)
res['derive_dgp_seed_ast_identical']=dump_nodoc(seg('RC2_serial','derive_dgp_seed')[0])==dump_nodoc(seg('RC2_parallel','derive_dgp_seed')[0])
# 2. exec ONLY pure constants + pure arithmetic function in an empty namespace
def pure_ns(tag):
    ns={'__builtins__':{'int':int,'round':round,'float':float}}
    for name in ['DGP_TAGS','METHOD_TAGS','derive_dgp_seed','comp_seed']:
        n=top(trees[tag],name)
        # safety: reject any Call to anything but int / Name Attribute access to RNG-ish
        for x in ast.walk(n):
            if isinstance(x,ast.Call): assert getattr(x.func,'id',None) in ('int','round','float') or (isinstance(x.func,ast.Attribute) and x.func.attr=='get'), ast.dump(x.func)
            if isinstance(x,(ast.Import,ast.ImportFrom)): raise SystemExit('import in pure fn')
        exec(compile(ast.Module(body=[n],type_ignores=[]),'<pure>','exec'),ns)
    return ns
ns2=pure_ns('RC2_serial'); ns2p=pure_ns('RC2_parallel'); ns3=pure_ns('RC3code_serial')
comp=ns2['comp_seed']; DT=ns2['DGP_TAGS']; MT=ns2['METHOD_TAGS']; derive=ns2['derive_dgp_seed']
# 3. the map
mp=ast.literal_eval(top(trees['RC2_serial'],'DGP_SIZE_VALID_CI').value)
mp_p=ast.literal_eval(top(trees['RC2_parallel'],'DGP_SIZE_VALID_CI').value)
res['serial_map_equals_parallel_map']=(mp==mp_p)
tasks=[(k[0],k[1],k[2],m) for k,v in mp.items() for m in v]
pairs=sorted({(k[0],m) for k,v in mp.items() for m in v})
trip={(k[0],k[2],m) for k,v in mp.items() for m in v}
res['counts']={'source_map_keys':len(mp),'raw_task_identities':len(tasks),'unique_dgp_method_pairs':len(pairs),'unique_dgp_beta_method':len(trip),
  'unique_dgp_kind_beta_method':len({t for t in tasks}),'unique_dgp_ids':len({p[0] for p in pairs}),'unique_methods':len({p[1] for p in pairs}),
  'negative_tasks':sum(1 for t in tasks if t[1]=='negative'),'positive_tasks':sum(1 for t in tasks if t[1]=='positive'),
  'negative_pairs':sum(1 for p in pairs if p[0].startswith('AC-N')),'positive_pairs':sum(1 for p in pairs if p[0].startswith('AC-P'))}
# multiplicity of each pair
mult=collections.Counter((t[0],t[3]) for t in tasks)
res['pair_multiplicity_hist']=dict(collections.Counter(mult.values()))
res['all_methods_have_tags']=all(m in MT for _,m in pairs); res['all_dgps_have_tags']=all(d in DT for d,_ in pairs)
# serialization + hashes
ser148=''.join(f'{d}|{m}\n' for d,m in pairs)   # sorted lexicographically (python str order), LF, UTF-8, trailing LF
res['pairs148_serialization']='lines "dgp_id|method_name\\n", sorted by (dgp_id,method_name) python str order, UTF-8, LF, trailing LF'
res['pairs148_sha256']=sha(ser148)
keys35=sorted([list(k) for k in mp.keys()],key=lambda x:(x[0],x[2]))
res['keys35_sha256']=sha(json.dumps(keys35,separators=(',',':'),ensure_ascii=True))
res['keys35_serialization']='json.dumps(sorted [dgp_id,kind,beta1] lists by (dgp_id,beta1), separators=(",",":"))'
ser278=''.join(f'{d}|{k}|{b!r}|{m}\n' for d,k,b,m in sorted(tasks))
res['tasks278_sha256']=sha(ser278); res['tasks278_serialization']='lines "dgp_id|kind|repr(beta1)|method\\n" sorted tuple order'
json.dump([list(p) for p in pairs],open(OUT+'AC11_AUDIT_148_PAIRS.json','w'),indent=1)
with open(OUT+'AC11_AUDIT_148_PAIRS.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['dgp_id','method_name','n_task_identities_collapsed','beta_levels']); 
    bl=collections.defaultdict(list)
    for t in tasks: bl[(t[0],t[3])].append(t[2])
    for d,m in pairs: w.writerow([d,m,mult[(d,m)],'/'.join(str(x) for x in sorted(bl[(d,m)]))])
json.dump(keys35,open(OUT+'AC11_AUDIT_35_KEYS.json','w'),indent=1)
with open(OUT+'AC11_AUDIT_278_TASKS.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['dgp_id','kind','beta1','method_name','rc2_comp_seed_identity_key','rc2_series_A_seed','rc2_series_B_seed'])
    for d,k,b,m in sorted(tasks): w.writerow([d,k,b,m,f'{d}|{m}',comp(555774268,d,m),comp(2026112704,d,m)])
# 4. seeds for 148 identities
SA,SB=555774268,2026112704; M=2**31-1
mapA={f'{d}|{m}':comp(SA,d,m) for d,m in pairs}; mapB={f'{d}|{m}':comp(SB,d,m) for d,m in pairs}
vA=list(mapA.values()); vB=list(mapB.values())
inter=sorted(set(vA)&set(vB))
res['seeds']={'modulus':M,'series_A_seed':SA,'series_B_seed':SB,
  'A_unique':len(set(vA)),'B_unique':len(set(vB)),'A_n':len(vA),'B_n':len(vB),
  'A_internal_collisions':len(vA)-len(set(vA)),'B_internal_collisions':len(vB)-len(set(vB)),
  'intersection_size':len(inter),'union_unique':len(set(vA)|set(vB)),
  'A_min':min(vA),'A_max':max(vA),'B_min':min(vB),'B_max':max(vB),
  'A_base_mod':(SA*1000003)%M,'B_base_mod':(SB*1000003)%M,
  'same_identity_A_eq_B_count':sum(1 for k in mapA if mapA[k]==mapB[k]),
  'offset_min':min(DT[d]*1000+MT[m] for d,m in pairs),'offset_max':max(DT[d]*1000+MT[m] for d,m in pairs),
  'offsets_injective_over_148':len({DT[d]*1000+MT[m] for d,m in pairs})==148,
  'cyclic_distance_A_to_B_base':min(((SA*1000003)-(SB*1000003))%M, ((SB*1000003)-(SA*1000003))%M),
  'collision_possible_if_distance_le':max(DT[d]*1000+MT[m] for d,m in pairs)-min(DT[d]*1000+MT[m] for d,m in pairs)}
def ser_map(mm): return ''.join(f'{k}|{mm[k]}\n' for k in sorted(mm))
res['seeds']['A_mapping_sha256']=sha(ser_map(mapA)); res['seeds']['B_mapping_sha256']=sha(ser_map(mapB))
res['seeds']['intersection_sha256']=sha(''.join(f'{v}\n' for v in inter))
res['seeds']['mapping_serialization']='lines "dgp_id|method_name|seed\\n" sorted by key string; intersection: sorted ints one per line (empty -> sha256 of empty string e3b0c442...)'
with open(OUT+'AC11_AUDIT_SEED_MAPPING_148.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['dgp_id','method_name','dgp_tag','method_tag','offset','seed_A_555774268','seed_B_2026112704'])
    for d,m in pairs: w.writerow([d,m,DT[d],MT[m],DT[d]*1000+MT[m],mapA[f'{d}|{m}'],mapB[f'{d}|{m}']])
json.dump({'series_A':mapA,'series_B':mapB,'intersection':inter},open(OUT+'AC11_AUDIT_SEED_MAPPING_148.json','w'),indent=1,sort_keys=True)
# 5. derive_dgp_seed (data seeds) and cross collisions with comp seeds
dg=sorted({d for d,_ in pairs}); dA={d:derive(SA,DT[d]) for d in dg}; dB={d:derive(SB,DT[d]) for d in dg}
allv=list(vA)+list(vB)+list(dA.values())+list(dB.values())
res['data_seeds']={'n_dgps':len(dg),'A_unique':len(set(dA.values())),'B_unique':len(set(dB.values())),'A_inter_B':len(set(dA.values())&set(dB.values())),
  'all_seeds_total':len(allv),'all_seeds_unique':len(set(allv)),'data_vs_comp_overlap_any':len((set(dA.values())|set(dB.values()))&(set(vA)|set(vB)))}
# 6. RNG-use static classification
hac=[p for p in pairs if p[1].startswith('hac_')]
res['rng_static']={'pairs_with_bootstrap_resampling_seed':len(pairs)-len(hac),'hac_pairs_no_comp_seed_use':len(hac),
  'tasks_with_resampling_seed':sum(1 for t in tasks if not t[3].startswith('hac_')),'tasks_hac':sum(1 for t in tasks if t[3].startswith('hac_')),
  'distinct_comp_seed_values_used_by_resampling_tasks_per_series':len({comp(SA,t[0],t[3]) for t in tasks if not t[3].startswith('hac_')}),
  'distinct_dgp_data_seeds_per_series':len(dg)}
# 7. beta reuse
reuse=[]
for d,m in pairs:
    ts=[t for t in tasks if t[0]==d and t[3]==m]
    if len(ts)>1:
        s={comp(SA,t[0],t[3]) for t in ts}; reuse.append((d,m,len(ts),len(s)))
res['beta_reuse']={'pairs_with_multiple_beta_tasks':len(reuse),'tasks_in_those_pairs':sum(r[2] for r in reuse),'all_share_single_seed':all(r[3]==1 for r in reuse),
   'extra_task_records_beyond_one_per_pair':len(tasks)-len(pairs)}
# 8. contrast: RC3-code comp_seed with beta1_true (02_SOURCE_CODE @ same commit) -- NOT RC2
c3=ns3['comp_seed']
r3A={(d,k,b,m):c3(SA,d,m,b) for d,k,b,m in tasks}; r3B={(d,k,b,m):c3(SB,d,m,b) for d,k,b,m in tasks}
res['RC3code_contrast']={'note':'02_SOURCE_CODE comp_seed(series,dgp,method,beta1_true=0.0) at same commit; calls the pure formula only; NOT the RC2 canonical code',
  'tasks':len(tasks),'A_unique':len(set(r3A.values())),'B_unique':len(set(r3B.values())),'A_inter_B':len(set(r3A.values())&set(r3B.values()))}
# 9. candidate-153 natural filters
cand={'RC2 pairs':len(pairs),'RC2 tasks':len(tasks),'RC2 pairs at beta0.1 slice':len({(t[0],t[3]) for t in tasks if t[2] in (0.0,0.1)}),
      'RC2 neg tasks':res['counts']['negative_tasks'],'RC2 pos tasks':res['counts']['positive_tasks'],'RC2 pos pairs':res['counts']['positive_pairs']}
res['natural_candidates_for_153']=cand; res['any_candidate_equals_153']=any(v==153 for v in cand.values())
json.dump(res,open(OUT+'AC11_AUDIT_RESULTS.json','w'),indent=1,default=str)
print(json.dumps(res,indent=1,default=str))
