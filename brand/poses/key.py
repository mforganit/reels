import numpy as np, sys, os
from PIL import Image
from scipy import ndimage
O='/root/mfg/poses'
names={1:('sir','thumbsup','thinking'),2:('sir','point','overglasses'),3:('sir','welcome','surprised'),
4:('chiku','handup','pencilpoint'),5:('chiku','oops','confused'),6:('chiku','jump','naughty'),
7:('pinki','glasses','notebook'),8:('pinki','pinkipoint','thumbsup'),9:('pinki','thinking','armsfolded'),
10:('gullu','samosamic','laugh'),11:('gullu','hungry','shocked'),12:('gullu','thumbsup','yawn')}
for k,(ch,l,r) in names.items():
    a=np.asarray(Image.open(f'{O}/src/{k:02d}.png').convert('RGB')).astype(np.float32)
    R,G,B=a[...,0],a[...,1],a[...,2]
    dom=G-np.maximum(R,B)
    al=np.clip((90-dom)/(90-35),0,1)          # dom>=90 -> bg, <=35 -> fg
    # keep big components only
    m=al>0.5; lab,n=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,n+1))
    keep=np.isin(lab,1+np.where(sz>3000)[0])
    keep=ndimage.binary_dilation(keep,iterations=3)
    al=al*keep
    G2=np.minimum(G,np.maximum(R,B)+6)         # spill suppression
    rgba=np.dstack([R,G2,B,al*255]).clip(0,255).astype(np.uint8)
    col=(al>0.5).sum(0); W=a.shape[1]
    mid=range(int(W*.35),int(W*.65)); gap=min(mid,key=lambda x:(col[x],abs(x-W/2)))
    os.makedirs(f'{O}/{ch}',exist_ok=True)
    for side,nm in ((slice(0,gap),l),(slice(gap,W),r)):
        im=Image.fromarray(rgba[:,side]); bb=im.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox()
        im=im.crop((max(bb[0]-6,0),max(bb[1]-6,0),min(bb[2]+6,im.width),min(bb[3]+6,im.height)))
        im.save(f'{O}/{ch}/{ch}-{nm}.png'); print(ch,nm,im.size,'gapcol',col[gap])
