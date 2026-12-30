#!/usr/bin/env python3
"""ERSA | Lab 05 pre-lab, session 1. No radio or external data required.

python3 lab05_analysis.py --theory-only  # NumPy, SciPy, Matplotlib
python3 lab05_analysis.py                # also GNU Radio 3.10.12.0
Outputs are relative to this script. Run lab05_sim_const.py for the live Qt view.
"""
import argparse
import csv
from pathlib import Path
import numpy as np
from scipy.special import ndtr, ndtri
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / 'figs'
SPS, FS, ALPHA, SPAN = 4, 400_000, 0.35, 11
RB, POWER = FS // SPS, 10**(-20/10)
N, SKIP, SEED = 32768, 100, 1405
NAVY, TEAL, ORANGE, GRID = '#193b66', '#007b74', '#ba541a', '#d2dde7'
plt.rcParams.update({'font.size':10, 'axes.spines.top':False, 'axes.spines.right':False,
                     'axes.edgecolor':'#8c9aaa','text.color':NAVY,'axes.labelcolor':NAVY,
                     'xtick.color':NAVY,'ytick.color':NAVY,'font.family':'DejaVu Sans'})

def save(fig, name):
    FIG.mkdir(exist_ok=True, parents=True)
    fig.savefig(FIG / ('s1_'+name+'.png'), dpi=230, bbox_inches='tight',
                pad_inches=.10, facecolor='white')
    plt.close(fig)

def table(name, rows):
    with (HERE / name).open('w', newline='', encoding='utf8') as f:
        csv.writer(f).writerows(rows)

def ber(db):
    g=10.**(np.asarray(db)/10)
    # The envelope expression is the approximation in the course theory note.
    return ndtr(-np.sqrt(2*g)), ndtr(-np.sqrt(g)), .5*np.exp(-g/2)

def theory():
    design=[['EbN0_dB','complex_noise_rms','BPSK_BER','ASK_coherent_BER',
             'ASK_envelope_approx_BER','BPSK_bits','BPSK_s','ASK_coherent_bits',
             'ASK_coherent_s','ASK_envelope_approx_bits','ASK_envelope_approx_s']]
    for db in (4,6,8,10):
        p=ber(db)
        bits=np.ceil(100/np.array(p)).astype(int)
        row=[db,np.sqrt(POWER*SPS/10**(db/10)),*p]
        for n in bits:
            row.extend([n,n/RB])
        design.append(row)
        print(*row)
    table('design.csv',design)
    attenuation=10**(-3/20)
    for label,x in [('before',np.sqrt(10)),('after',np.sqrt(10)/attenuation)]:
        fa,miss=ndtr(-x),ndtr(-(2*attenuation-1)*x)
        print('10 dB '+label+' loss: P_FA, P_miss, BER, corrected BER',
              fa,miss,(fa+miss)/2,ndtr(-attenuation*x))
    pin=7-70+20*np.log10(.5)
    noise=-174+10*np.log10(135000)+6
    print('Link: input dBm, noise dBm, SNR dB',pin,noise,pin-noise)
    bits=np.array([1,0,1,1,0,0,1])
    d=np.r_[0,np.bitwise_xor.accumulate(bits)]
    decode=lambda x: x[1:]^x[:-1]
    bad=d.copy()
    bad[3]^=1
    assert np.array_equal(decode(d^1),bits)
    assert np.array_equal(np.flatnonzero(decode(bad)^bits)+1,[3,4])
    print("Coded incl. reference, inverted, one error decoded:",d,d^1,decode(bad))
    db=np.linspace(0,14,281)
    fig,ax=plt.subplots(figsize=(8,3.55),layout='constrained')
    styles=[(NAVY,'-','BPSK'),(TEAL,'--','Coherent ASK'),(ORANGE,'-.','Envelope ASK (approx.)')]
    for p,(c,ls,label) in zip(ber(db),styles):
        ax.semilogy(db,p,ls=ls,color=c,lw=2.2,label=label)
    ax.set(xlim=(0,14),ylim=(1e-13,1),xlabel=r'$E_b/N_0$ (dB)',ylabel='Bit error probability',
           xticks=np.arange(0,15,1),yticks=10.**np.arange(-13,1))
    ax.set_yticks(10.**np.arange(-12,1,2))
    ax.grid(color=GRID,linewidth=.7)
    a=10*np.log10(ndtri(1e-5)**2/2)
    b=a+10*np.log10(2)
    ax.hlines(1e-5,0,b,color='#768798',linestyle=':',lw=1)
    ax.scatter([a,b],[1e-5]*2,s=30,c=[NAVY,TEAL],zorder=4)
    ax.annotate('',(b,1e-5),(a,1e-5),arrowprops=dict(arrowstyle='<->',color=NAVY))
    ax.text((a+b)/2,1.9e-5,'3.01 dB',ha='center',weight='bold',size=9)
    ax.text(.28,1.55e-5,r'$10^{-5}$',color='#47647b',size=9)
    ax.legend(loc='lower left',frameon=False)
    save(fig,'ber')
    # Projections of the two conditional Gaussian densities, same Eb and N0.
    fig,axes=plt.subplots(1,2,figsize=(8.5,2.4),sharey=True,layout='constrained')
    x=np.linspace(-2,2.35,1800)
    sigma=np.sqrt(1/(2*10**(.4)))
    for ax,(u,v,name) in zip(axes,[(-1,1,'BPSK'),(0,np.sqrt(2),'Coherent ASK')]):
        m=(u+v)/2
        for bit,(mu,c) in enumerate([(u,NAVY),(v,TEAL)]):
            y=np.exp(-.5*((x-mu)/sigma)**2)/(np.sqrt(2*np.pi)*sigma)
            ax.plot(x,y,color=c,lw=2.1)
            ax.fill_between(x,y,where=(x>=m if bit==0 else x<m),color=ORANGE,alpha=.72)
            ax.text(mu,.96,'bit '+str(bit),ha='center',color=c,fontsize=9)
        ax.axvline(m,ls='--',lw=1.2,c=ORANGE)
        ax.text(m,.66,r'$T$',ha='center',color=ORANGE,backgroundcolor='white')
        ax.set(xlim=(-2,2.35),ylim=(0,1.1),yticks=[],xticks=[-1,0,1,2],xlabel=r'$z / \sqrt{E_b}$')
        ax.spines['left'].set_visible(False)
        ax.set_title(name,weight='bold',size=11,color=NAVY)
    save(fig,'thresholds')

def check_bert():
    from gnuradio import gr, digital, blocks
    rows=[['mask','relative_offsets','all_ones_after_inversion']]
    for mask in (0x4001,0x0003):
        def run(x):
            tb=gr.top_block()
            out=blocks.vector_sink_b()
            tb.connect(blocks.vector_source_b(x.tolist()),digital.descrambler_bb(mask,0x7f,14),out)
            tb.run()
            return np.array(out.data(),dtype=np.uint8)
        x=np.zeros(240,dtype=np.uint8)
        ref=run(x)
        x[100]=1
        errors=np.flatnonzero(run(x)^ref)-100
        assert np.array_equal(errors,[0,1,15] if mask==0x4001 else [0,14,15])
        # Feed a scrambled zero source, both unchanged and complemented.
        tb=gr.top_block()
        out=blocks.vector_sink_b()
        tb.connect(blocks.vector_source_b([0]*240),digital.scrambler_bb(mask,127,14),out)
        tb.run()
        prbs=np.array(out.data(),dtype=np.uint8)
        assert np.all(run(prbs)[15:]==0) and np.all(run(prbs^1)[15:]==1)
        rows.append([hex(mask),' '.join(map(str,errors)),True])
        print(*rows[-1])
    table('descrambler.csv',rows)

def simulate():
    from gnuradio import gr, digital, filter, blocks
    print('GNU Radio',gr.version())
    check_bert()
    rows=[['mode','filter','phase','alignment_symbols','evm_percent','symbol_errors','symbols']]
    packet=np.random.default_rng(SEED).integers(0,256,10000,dtype=np.uint8)
    for name,const in [('BPSK',digital.constellation_bpsk()),('QPSK',digital.constellation_qpsk())]:
        k=const.bits_per_symbol()
        alphabet=np.array(const.points())
        assert not const.apply_pre_diff_code()
        ids=np.unpackbits(packet,bitorder='big').reshape(-1,k)@(1<<np.arange(k-1,-1,-1))
        ref=alphabet[ids]
        tb=gr.top_block()
        tx=digital.generic_mod(const.base(),differential=False,samples_per_symbol=SPS,
                               pre_diff_code=True,excess_bw=ALPHA,truncate=True)
        taps=filter.firdes.root_raised_cosine(1,FS,FS/SPS,ALPHA,(SPAN+1)*SPS+1)
        rx=filter.fir_filter_ccf(1,taps)
        raw,matched,kept=[blocks.vector_sink_c() for _ in range(3)]
        tb.connect(blocks.vector_source_b(packet.tolist()),tx,rx,matched)
        tb.connect(tx,raw)
        tb.connect(rx,blocks.delay(gr.sizeof_gr_complex,1),
                   blocks.keep_one_in_n(gr.sizeof_gr_complex,SPS),kept)
        tb.run()
        m=np.array(matched.data())
        selected=np.array(kept.data())
        assert np.allclose(selected[:N+SKIP],m[2::4][:N+SKIP])
        clouds={}
        for stage,values,lag in [('TX',np.array(raw.data()),0),('RX',m,(len(taps)-1)//(2*SPS))]:
            ideal=ref[SKIP-lag:SKIP-lag+N]
            for phase in range(SPS):
                y=values[phase::SPS][SKIP:SKIP+N]
                # Align to the known source, rather than snapping to nearest decisions.
                gain=np.vdot(ideal,y)/np.vdot(ideal,ideal)
                evm=100*np.linalg.norm(y/gain-ideal)/np.linalg.norm(ideal)
                est=np.argmin(abs(y[:,None]/gain-alphabet),axis=1)
                errors=np.count_nonzero(est!=ids[SKIP-lag:SKIP-lag+N])
                rows.append([name,stage,phase,lag,evm,errors,N])
                print(*rows[-1])
                clouds[stage,phase]=y/gain/abs(alphabet[0])
                if stage=='RX' and phase==2:
                    assert errors==0 and evm<.2
        if name=='QPSK':
            fig,axes=plt.subplots(1,3,figsize=(8.5,3.10),layout='constrained',sharey=True)
            for ax,key,title,c in zip(axes,[('TX',2),('RX',1),('RX',2)],
                    ['TX only, phase 2','RX, phase 1','RX, phase 2'],[NAVY,ORANGE,TEAL]):
                z=clouds[key][:4500]
                ax.axhline(0,color=GRID,lw=.8);ax.axvline(0,color=GRID,lw=.8)
                ax.scatter(z.real,z.imag,s=6 if key!=('RX',2) else 18,alpha=.3,color=c,linewidths=0)
                ax.set(aspect='equal',xlim=(-1.8,1.8),ylim=(-1.8,1.8),
                       xticks=[-1,0,1],yticks=[-1,0,1],xlabel='I')
                ax.set_title(title,size=10,color=c,weight='bold')
            axes[0].set_ylabel('Q')
            save(fig,'timing')
    table('timing.csv',rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--theory-only',action='store_true')
    args=parser.parse_args()
    theory()
    if not args.theory_only:
        simulate()
