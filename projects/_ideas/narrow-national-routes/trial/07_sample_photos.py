"""無作為に選んだ国道の点の空中写真を並べる。幅員区分が正しいかを目で確かめるため。
使い方: python3 07_sample_photos.py pts.parquet TILE_DIR OUT_DIR
narrow 30 点、500 m 以上続く狭い所 (08_runs.py の後) 30 点と、狭くない (対面通行で 5.5 m 以上の区分の) 30 点。長さに比例した確率、種は固定。
写真は国土地理院 全国最新写真 (seamlessphoto) ズーム 18。中央の赤い棒の長さが 5.5 m。1 枚の幅は 60 m。"""
import sys,os,math,io,time,urllib.request
import pandas as pd
from PIL import Image,ImageDraw
D=sys.argv[2];os.makedirs(D,exist_ok=True)
def tile(z,x,y):
    p=f'{D}/{z}_{x}_{y}.jpg'
    if not os.path.exists(p):
        try:b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg',timeout=30).read()
        except urllib.error.HTTPError:b=b''
        open(p,'wb').write(b);time.sleep(.1)
    b=open(p,'rb').read();return Image.open(io.BytesIO(b)).convert('RGB') if b else Image.new('RGB',(256,256),(40,40,40))
def crop(lon,lat,meters,px,z=18):
    n=2**z*256;fx=(lon+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
    mpp=40075016.7*math.cos(math.radians(lat))/n;h=meters/mpp/2
    x0,x1,y0,y1=[int(v//256) for v in (fx-h,fx+h,fy-h,fy+h)]
    im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):im.paste(tile(z,x,y),((x-x0)*256,(y-y0)*256))
    ox,oy=fx-x0*256,fy-y0*256
    return im.crop((round(ox-h),round(oy-h),round(ox+h),round(oy+h))).resize((px,px),Image.LANCZOS)
if __name__=='__main__':
    d=pd.read_parquet(sys.argv[1]);d=d[(d.ref!='')&d.tunnel.isna()]
    wide=d[~d.lt55&(d.mw!=1)&~d.oneway.isin(['yes','-1'])&d.hw.eq('trunk')]
    for name,q in (('narrow',d[d.narrow]),('wide',wide),*([('run500',d[d.keep])] if 'keep' in d else [])):
        s=q.sample(30,weights='m',random_state=20261224+(name=='run500'));s.to_csv(f'{D}/sample_{name}.csv',index=False)
        W=Image.new('RGB',(6*330,5*330))
        for i,r in enumerate(s.itertuples()):
            im=crop(r.lon,r.lat,60,326);g=ImageDraw.Draw(im);L=5.5/60*326
            g.line((10,312,10+L,312),fill=(255,0,0),width=5);g.text((6,4),f'{i+1} R{r.ref} {r.lat:.4f},{r.lon:.4f} {r.w[:2]} L{r.lanes}',fill=(255,255,0))
            W.paste(im,(i%6*330,i//6*330))
        W.save(f'{sys.argv[3]}/sample-{name}.png')
