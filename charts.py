import json,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
S=json.load(open('summary.json'))
F=['Egypt','Celts','Athens','Germany','Sparta','Switzerland','Byzantium','Aztecs','India','Mongols','Rome']
L=[l for l in ['200','175','150'] if l in S['main'] and l in S['heldout']]
C={'200':'#b5651d','175':'#d9a441','150':'#3b7a8c'}
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def bars(ax,pool,levels,title):
    w=0.8/len(levels)
    for i,l in enumerate(levels):
        r=S[pool][l]['factions']; x=[j+i*w-0.4+w/2 for j in range(len(F))]
        y=[r[f]['rate'] for f in F]
        err=[[r[f]['rate']-r[f]['ci'][0] for f in F],[r[f]['ci'][1]-r[f]['rate'] for f in F]]
        ax.bar(x,y,w,yerr=err,color=C[l],capsize=2,label=f"Nile Food {l}%"+(" (rules 67 default)" if l=='200' else "")+f": best/worst {S[pool][l]['ratio']:.1f}x",error_kw={'lw':.8})
        if len(levels)==1:
            for xx,yy in zip(x,y): ax.text(xx,yy+1.6,f"{yy:.1f}",ha='center',fontsize=9)
    ax.axhline(12.5,color='#555',ls='--',lw=1); ax.text(len(F)-.5,12.9,'even 12.5%',ha='right',fontsize=9,color='#555')
    ax.set_xticks(range(len(F))); ax.set_xticklabels(F,rotation=30,ha='right'); ax.set_ylim(0,44); ax.set_ylabel('Win rate per seat, %'); ax.set_title(title,loc='left',fontsize=12); ax.legend(frameon=False,loc='upper right')
fig,axs=plt.subplots(2,1,figsize=(11,9))
bars(axs[0],'main',L,'Seeds 9311003-9313114 (the census seeds): 2,112 eight-seat Hard games per arm, 1,536 seats per faction')
bars(axs[1],'heldout',L,'Held-out seeds 9411003-9413114: same design, never run before')
fig.suptitle("Egypt's Nile Food lever on master 0d54a50e (rules 67): win rate by faction, 95% Wilson intervals",x=0.01,ha='left',fontsize=13,weight='bold')
fig.tight_layout(); fig.savefig('nile-food-win-rates.png',dpi=130)
# dose response
fig,axs=plt.subplots(1,2,figsize=(11,4.4))
xs=[int(l) for l in L]
for pool,ls,lab in [('main','-','census seeds'),('heldout','--','held-out seeds')]:
    for f,c in [('Egypt','#b5651d'),('Celts','#3b7a8c'),('Rome','#8c3b3b'),('Mongols','#666')]:
        y=[S[pool][l]['factions'][f]['rate'] for l in L]
        lo=[S[pool][l]['factions'][f]['ci'][0] for l in L]; hi=[S[pool][l]['factions'][f]['ci'][1] for l in L]
        axs[0].plot(xs,y,ls,color=c,marker='o',label=f"{f}, {lab}"); axs[0].fill_between(xs,lo,hi,color=c,alpha=.08)
    axs[1].plot(xs,[S[pool][l]['ratio'] for l in L],ls,color='#222',marker='o',label=f"best/worst, {lab}")
axs[0].axhline(12.5,color='#555',ls=':',lw=1); axs[0].set_xticks(xs); axs[0].invert_xaxis(); axs[0].set_xlabel('egypt-nile-food, % of normal Food'); axs[0].set_ylabel('Win rate per seat, %'); axs[0].set_title('Win rate against the lever',loc='left'); axs[0].legend(frameon=False,fontsize=8,ncol=2)
axs[1].axhline(1.5,color='#2a7',ls=':',lw=1.5); axs[1].text(xs[0],1.7,'pillar 8 target 1.5x',color='#2a7',fontsize=9)
for l in L:
    hi,lo=sorted(['main','heldout'],key=lambda p:-S[p][l]['ratio'])
    for pool,off in [(hi,(0,8)),(lo,(0,-26))]:
        axs[1].annotate(f"{S[pool][l]['ratio']:.1f}x\n{S[pool][l]['best']}/{S[pool][l]['worst']}",(int(l),S[pool][l]['ratio']),textcoords='offset points',xytext=off,ha='center',fontsize=8)
axs[1].set_xticks(xs); axs[1].set_ylim(0,14); axs[1].set_xlim(210,140); axs[1].set_xlabel('egypt-nile-food, % of normal Food'); axs[1].set_ylabel('Best / worst win rate'); axs[1].set_title('Best/worst ratio',loc='left'); axs[1].legend(frameon=False,fontsize=9,loc='upper right')
fig.tight_layout(); fig.savefig('nile-food-dose-response.png',dpi=130)
# gif
frames=[]
for pool,pl in [('main','census seeds 9311003+'),('heldout','held-out seeds 9411003+')]:
    for l in L:
        fig,ax=plt.subplots(figsize=(9,4.6)); bars(ax,pool,[l],f"egypt-nile-food={l}, {pl}: 2,112 games"); fig.tight_layout(); p=f'frame-{pool}-{l}.png'; fig.savefig(p,dpi=90); plt.close(fig); frames.append(Image.open(p).convert('P',palette=Image.ADAPTIVE))
frames[0].save('nile-food-census.gif',save_all=True,append_images=frames[1:],duration=1800,loop=0)
