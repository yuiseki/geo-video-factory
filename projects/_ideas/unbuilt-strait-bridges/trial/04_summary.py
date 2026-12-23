"""03_routes.py の routes.pkl から、数字のまとめ (out/summary.json、out/pairs.csv、out/municipalities.csv) を作る。
使い方: python3 04_summary.py routes.pkl OUTDIR"""
import sys,pickle,json,numpy as np,pandas as pd
d=pickle.load(open(sys.argv[1],'rb'));O=sys.argv[2];R,cap,A=d['R'],d['cap'],d['A'];n=len(cap);I,J=np.triu_indices(n,1);c=cap.capital.values
g=lambda s:(R[s][0][I,J]*60,R[s][1][I,J])
S={}
def comp(a,b):
    ta,ka=g(a);tb,kb=g(b);dt=ta-tb;o=np.argsort(-dt);r=np.argsort(-dt/ta)
    f=lambda q:[dict(pair=f'{c[I[x]]}-{c[J[x]]}',before=round(float(ta[x])),after=round(float(tb[x])),cut=round(float(dt[x])),km_before=round(float(ka[x])),km_after=round(float(kb[x]))) for x in q]
    ch=dt>=10;cnt=np.bincount(np.r_[I[ch],J[ch]],minlength=n)
    ten=R[a][2]-R[b][2];mn=ten.max(0)*60
    p=A.population.values
    return dict(pairs=len(I),changed=int(ch.sum()),over60=int((dt>=60).sum()),top=f(o[:12]),top_ratio=f(r[:6]),changed_by_capital={c[k]:int(cnt[k]) for k in np.argsort(-cnt)},none=[c[k] for k in range(n) if cnt[k]==0],
      sum_minutes=round(float(dt.clip(0).sum())),longest_before=f([ta.argmax()])[0],longest_after=f([tb.argmax()])[0]),dt
for a,b in [('今_道','全部B_道'),('今_道','全部A_道'),('今_船','全部B_船'),('今_船','全部A_船'),('今_道','関門もB_道')]+[('今_道',x) for x in R if 'だけ' in x]:
    S[f'{a}→{b}'],dt=comp(a,b)
T=pd.DataFrame(dict(a=c[I],b=c[J]))
for s in R:t,k=g(s);T[s+'_分']=t.round(1);T[s+'_km']=k.round(1)
T.to_csv(f'{O}/pairs.csv',index=False)
i={x:k for k,x in enumerate(c)};PK=[('大阪','大分'),('東京','和歌山'),('和歌山','徳島'),('大阪','徳島'),('松山','大分'),('高知','大分'),('松山','熊本'),('東京','大分'),('静岡','津'),('東京','津'),('静岡','和歌山'),('横浜','千葉'),('東京','千葉'),('長崎','鹿児島'),('熊本','長崎'),('大阪','鹿児島'),('東京','鹿児島'),('札幌','鹿児島'),('東京','大阪')]
S['picked']=[{'pair':f'{x}-{y}',**{s:[round(float(R[s][0][i[x],i[y]])*60),round(float(R[s][1][i[x],i[y]]))] for s in ('今_道','全部B_道','全部A_道','今_船','全部B_船')}} for x,y in PK]
# 市町村から、県庁所在地までの時間がいちばん縮む所
q=(R['今_道'][2]-R['全部B_道'][2])*60;A['max_cut']=q.max(0).round();A['to']=c[q.argmax(0)];A['n10']=(q>=10).sum(0)
nb,na=R['今_道'][2].min(0)*60,R['全部B_道'][2].min(0)*60;A['near_before'],A['near_after']=nb.round(),na.round()
A['near_before_to'],A['near_after_to']=c[R['今_道'][2].argmin(0)],c[R['全部B_道'][2].argmin(0)]
A[['code5','name','pref','population','max_cut','to','n10','near_before','near_before_to','near_after','near_after_to']].to_csv(f'{O}/municipalities.csv',index=False)
S['municipalities']=dict(n=len(A),no_change=int((A.n10==0).sum()),pop=int(A.population.sum()),pop_no_change=int(A.population[A.n10==0].sum()),top=A.sort_values('max_cut',ascending=False).head(12)[['name','pref','max_cut','to']].values.tolist(),
  nearest_changes=A[nb-na>=5].assign(d=(nb-na)[nb-na>=5].round()).sort_values('d',ascending=False).head(25)[['name','pref','near_before','near_before_to','near_after','near_after_to']].values.tolist(),nearest_n=int((nb-na>=5).sum()))
json.dump(S,open(f'{O}/summary.json','w'),ensure_ascii=False,indent=1)
for k,v in S.items():
    if '→' in k:print(k,'変わる組',v['changed'],'1時間以上',v['over60'],'合計分',v['sum_minutes'],'変わらない県庁',len(v['none']),v['none']);print('  ',[(t['pair'],t['cut'],t['before'],t['after'],t['km_before'],t['km_after']) for t in v['top'][:6]]);print('   比',[(t['pair'],t['before'],t['after'],t['km_before'],t['km_after']) for t in v['top_ratio'][:3]],v['longest_before'],v['longest_after'])
for x in S['picked']:print(x)
print(S['municipalities']);print(S['今_道→全部B_道']['changed_by_capital'])
