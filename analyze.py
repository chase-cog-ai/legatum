import json,math,sys,random
from collections import Counter
F=['Egypt','Celts','Athens','Germany','Sparta','Switzerland','Byzantium','Aztecs','India','Mongols','Rome']
def load(n): return json.load(open(f'{n}.small.json'))['games']
def wilson(k,n,z=1.96):
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return 100*(c-h),100*(c+h)
def table(gs):
    seats=Counter(); wins=Counter()
    for g in gs:
        for f in g['factions']: seats[f]+=1
        for f in g['winners']: wins[f]+=1
    return seats,wins
def paired(a,b,f,B=4000,rng=random.Random(7)):
    # per-game win indicator difference over games where f is seated (same seeds, same rosters)
    d=[]
    for x,y in zip(a,b):
        assert x['seed']==y['seed'] and x['factions']==y['factions']
        if f in x['factions']: d.append((f in y['winners'])-(f in x['winners']))
    n=len(d); m=sum(d)/n
    bs=sorted(sum(rng.choices(d,k=n))/n for _ in range(B))
    return 100*m,100*bs[int(.025*B)],100*bs[int(.975*B)]
out={}
for pool in ['main','heldout']:
    arms={}
    for lvl in ['200','175','150']:
        try: arms[lvl]=load(f'nile{lvl}-{pool}')
        except FileNotFoundError: pass
    out[pool]={}
    for lvl,gs in arms.items():
        s,w=table(gs)
        rates={f:w[f]/s[f] for f in F}
        best=max(F,key=rates.get); worst=min(F,key=rates.get)
        ne=[f for f in F if f!='Egypt']; b2=max(ne,key=rates.get); w2=min(ne,key=rates.get)
        turns=sorted(g['turns'] for g in gs)
        row={'games':len(gs),'factions':{f:{'seats':s[f],'wins':w[f],'rate':round(100*rates[f],1),'ci':[round(x,1) for x in wilson(w[f],s[f])]} for f in F},
             'best':best,'worst':worst,'ratio':round(rates[best]/rates[worst],2),'ratio_without_egypt':round(rates[b2]/rates[w2],2),'best_wo':b2,'worst_wo':w2,
             'median_turns':turns[len(turns)//2],'mean_turns':round(sum(turns)/len(turns),1),
             'outcomes':dict(Counter(g['outcome'] for g in gs)),'captures_per_game':round(sum(g['captures'] for g in gs)/len(gs),1)}
        if lvl!='200' and '200' in arms:
            row['paired_vs_200']={f:[round(x,1) for x in paired(arms['200'],gs,f)] for f in F}
        out[pool][lvl]=row
json.dump(out,open('summary.json','w'),indent=1)
for pool,a in out.items():
    for lvl,r in a.items():
        print(pool,lvl,r['best'],r['worst'],r['ratio'],'woE',r['ratio_without_egypt'],r['median_turns'],r['captures_per_game'],{f:v['rate'] for f,v in r['factions'].items()})
        if 'paired_vs_200' in r: print('   paired',r['paired_vs_200'])
