import duckdb,sys
import numpy as np, statsmodels.api as sm
# Why does 池袋 have so many konbini? Stores within 200 m of the station polygon vs ridership of the station group,
# and the brand mix. Run after yamanote_poly.py. Arg: S12 NumberOfPassengers.geojson (UTF-8).
F=sys.argv[1]
c=duckdb.connect('chocho.duckdb'); c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"create or replace table s12 as select S12_001 name, S12_001g grp, S12_002 op, S12_003 line, S12_061::bigint riders from ST_Read('{F}')")
c.sql("""create or replace table yride as select y.ord, y.name, sum(s.riders) riders, string_agg(distinct s.op,',') ops
 from yn y join (select distinct grp, name from s12 where op='東日本旅客鉄道') j on j.name=y.name join s12 s on s.grp=j.grp group by 1,2""")
c.sql("""create or replace table ybrand as select p.ord, p.name, count(*) n,
 count(*) filter (where a.sp='familymart_jp') fami, count(*) filter (where a.sp='seven_eleven_jp') seven, count(*) filter (where a.sp='lawson_jp') lawson,
 count(*) filter (where a.sp not in ('familymart_jp','seven_eleven_jp','lawson_jp')) other
 from ypoly p join atp a on ST_DWithin(ST_Transform(a.g,'EPSG:4326','EPSG:6677'),p.g,200) group by 1,2""")
d=c.sql("""select r.name, r.riders, coalesce(b.n,0) n, b.fami, b.seven, b.lawson, b.other, round(ST_Area(ST_Buffer(p.g,200))/1e4) ha
 from yride r join ypoly p using(ord) left join ybrand b using(ord) order by r.riders desc""").fetchall()
y=np.array([x[2] for x in d],float); X=sm.add_constant(np.log([x[1] for x in d])); off=np.log([x[7] for x in d])
m=sm.GLM(y,X,family=sm.families.Poisson(),offset=off).fit()
print('coef log(riders)', m.params[1].round(3), 'p', m.pvalues[1].round(4), 'pearson chi2/df', round(m.pearson_chi2/m.df_resid,2))
mu=m.predict(X,offset=off)
print('name riders n expected ratio fami seven lawson other ha')
for x,e in sorted(zip(d,mu),key=lambda t:-t[0][2]/t[1]): print(x[0], x[1], x[2], round(e,1), round(x[2]/e,2), *x[3:])
# ward-wide brand share for comparison
print('23ku share', c.sql("select sp, count(*) from atpw group by 1 order by 2 desc").fetchall())
print('toshima share', c.sql("select sp, count(*) from atpw where ward='豊島区' group by 1 order by 2 desc").fetchall())
