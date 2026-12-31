"""3D LUT: BT.709 SDR -> BT.2020 HLG with gentle highlight expansion.  usage: hdr_lut.py out.cube"""
import numpy as np,sys
N=65;g=np.linspace(0,1,N);b,gr,r=np.meshgrid(g,g,g,indexing='ij');c=np.stack([r,gr,b],-1).reshape(-1,3)  # red varies fastest
L=c**2.4
M=np.array([[.6274,.3293,.0433],[.0691,.9195,.0114],[.0164,.0880,.8956]])      # 709 -> 2020 primaries
Y=L@[.2126,.7152,.0722];m=.5*L.max(1)+.5*Y
x=np.clip((m-.30)/.70,0,1);boost=1+1.7*(x*x*(3-2*x))**1.15                     # skin & midtones untouched, highlights up to 2.7x
nits=203*np.clip(L@M.T,0,None)*boost[:,None]                                   # SDR white = 203 nits (BT.2408), peak ~550
F=nits/1000;Yd=np.maximum(F@[.2627,.6780,.0593],1e-6);E=F*(Yd**((1-1.2)/1.2))[:,None]
a,bb,cc=.17883277,.28466892,.55991073
H=np.where(E<=1/12,np.sqrt(3*np.maximum(E,0)),a*np.log(np.maximum(12*E-bb,1e-9))+cc)
with open(sys.argv[1],'w') as f:
    f.write(f'LUT_3D_SIZE {N}\n');np.savetxt(f,np.clip(H,0,1),fmt='%.6f')
i=lambda v:H[np.argmin(np.abs(c-v).sum(1))].round(3)
print('black',i(0),'mid',i(.5),'white',i(1),'peak nits',nits.max().round())
