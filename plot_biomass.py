"""Generate manuscript Figure 4 from the replication package's national_scenarios.csv."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def plot(csv, output):
    d=pd.read_csv(csv).sort_values('year')
    y=d.year.to_numpy()
    original=d.original_value_brl.to_numpy()/1e12
    field=d.reference_value_brl.to_numpy()/1e12
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,
                         'axes.titlesize':10,'xtick.labelsize':8.5,'ytick.labelsize':8.5,
                         'axes.spines.top':False,'axes.spines.right':False,
                         'axes.edgecolor':'#555555','axes.linewidth':0.7})
    fig,(a,b)=plt.subplots(1,2,figsize=(7.2,3.65),gridspec_kw={'width_ratios':[1,1.12]})
    fig.subplots_adjust(left=.10,right=.98,top=.90,bottom=.19,wspace=.37)
    colors=['#3f5264','#15816e']
    x=np.arange(2); w=.32
    for j,(v,c) in enumerate(zip([original,field],colors)):
        bars=a.bar(x+(j-.5)*w,[v[0],v[-1]],width=w,color=c,
                   edgecolor='#343434',linewidth=.45,hatch='' if j==0 else '//')
        for bar,val in zip(bars,[v[0],v[-1]]):
            a.text(bar.get_x()+bar.get_width()/2,val+.6,f'{val:.2f}',ha='center',va='bottom',fontsize=8.2)
    a.set(xticks=x,xticklabels=['2003','2023'],ylim=(0,42),ylabel='Scenario value (trillion BRL)')
    a.set_title('(a) Monetary levels',loc='left',fontweight='bold',pad=9)
    a.set_yticks(np.arange(0,41,10))
    for j,(v,c) in enumerate(zip([original,field],colors)):
        idx=v/v[0]*100
        b.plot(y,idx,color=c,lw=2.1 if j==0 else 1.8,ls='-' if j==0 else '--',
               marker='o' if j==0 else 's',markersize=2.8,markevery=4)
    b.set(xlim=(2002.7,2023.4),xticks=[2003,2008,2013,2018,2023],ylabel='Stock index (2003 = 100)')
    b.set_title('(b) Relative annual change',loc='left',fontweight='bold',pad=9)
    b.set_ylim(93,101)
    b.axhline(100,color='#999999',lw=.7,ls=':')
    for ax in (a,b):
        ax.grid(axis='y',alpha=.28,color='#a7adb4',linewidth=.65)
        ax.set_axisbelow(True)
    handles=[Line2D([0],[0],color=colors[0],lw=2.4,ls='-',label='Original coefficients'),
             Line2D([0],[0],color=colors[1],lw=2.4,ls='--',label='IFN-informed coefficients')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.04),ncol=2,frameon=False,fontsize=9)
    fig.savefig(output,dpi=350,facecolor='white')
    plt.close(fig)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--csv',default='national_scenarios.csv')
    parser.add_argument('--output',default='Figure_4_biomass.png')
    args=parser.parse_args()
    plot(args.csv,args.output)
