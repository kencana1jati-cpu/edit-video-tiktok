import numpy as np
# HLG BT.2020 signal -> BT.709 SDR. BT.2100 inverse OETF + OOTF, tone map on max(RGB) so channel ratios (hue/saturation) survive.
def conv(e,white,knee=.6):
    a,b,c=.17883277,.28466892,.55991073
    s=np.where(e<=.5,e*e/3,(np.exp((e-c)/a)+b)/12)
    Y=(s@[.2627,.678,.0593])[...,None]; L=1000*s*np.maximum(Y,1e-6)**.2/white
    M=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]]); L=np.maximum(L@M.T,0)
    m=np.maximum(L.max(-1,keepdims=True),1e-6); pk=1000/white; p=(m-knee)/(pk-knee); r=(pk-knee)/(1-knee)
    t=np.where(m<=knee,m,knee+(1-knee)*np.clip(p*(r)*(1+p*(r-1)*0)/(1+p*(r-1)),0,1))
    return np.clip(L*t/m,0,1)**(1/2.2)
if __name__=="__main__":
    n=49; g=np.linspace(0,1,n); B,G,R=np.meshgrid(g,g,g,indexing='ij'); e=np.stack([R,G,B],-1).reshape(-1,3)
    for nm,w in(('E',203),('F',300),('G',420)):
        with open(nm+'.cube','w') as f: f.write(f"LUT_3D_SIZE {n}\n"); np.savetxt(f,conv(e,w),fmt='%.6f')
