import unittest
import datetime as dt
import numpy as np
from unittest.mock import patch
import pandas as pd
from src import closing
from src.config import PLAN
from src.trade_plan import Vertical, condor_plan, panel, position_sizes, matched_windows, side_ranges, planned_risk
from src.analysis import b76
from src.config import RISK_FREE


class MarketPlan(unittest.TestCase):
    def test_absolute_loss_does_not_exclude_condor(self):
        p = Vertical(24550, 24350, 1000, 13000, 500)
        c = Vertical(27000, 27500, 9000, 32500, 500)
        best = condor_plan([p], [c], 200, .15)
        self.assertEqual(best[-2:], (9800, 22700))

    def test_rank_and_credit_hurdle(self):
        a = Vertical(95, 90, 30, 500, 9000)
        b = Vertical(94, 89, 80, 500, 100)
        c = Vertical(105, 110, 40, 500, 400)
        self.assertEqual(condor_plan([a,b], [c], 10, .15)[1], b)
        self.assertIsNone(condor_plan([a], [c], 10, .15))

    def fixture(self, outlook, *, gap=2., iv=20., adx=18., missing=False, lot=6500,
                back_lot=None, spike=.1, flow="mixed", selected=None):
        f, b = pd.to_datetime(["2026-12-29","2027-01-05"])
        ch = pd.DataFrame(index=[90,95,105,110])
        for side, prices in [('pe',[1.,2.,9.,11.]),('ce',[11.,9.,2.,1.])]:
            for key,value in [('vol',100),('oi',500),('iv',.2),('px',prices)]:
                ch[side+'_'+key]=value
        back = ch.copy()
        back[['pe_iv','ce_iv']] -= gap/100
        if missing:
            back.loc[105, 'ce_vol']=0
        cal={s:dict(k=k, iv=20, far_iv=20-gap) for s,k in [('pe',95),('ce',105)]}
        vs=dict(chg5_pct=0,pctile=30,vix=15)
        base,_=closing.preference(True,cal,dict(adx=adx),vs,1.,flow)
        sel=dict(front=f,back=b,adx=adx,atr=1.,trend="Range-bound",chosen=base,
                 spot=100.,move=5.,cal=cal,pcr=1.,flow=flow,
                 windows=dict(vix=np.full(40,15.),up=np.full(40,.03),
                              dn=np.full(40,.03),end=np.zeros(40)))
        with patch.dict(PLAN,wings=(5,),round_trip_per_leg_lot=0):
            out=panel(sel,{f:ch,b:back},{f:dict(lot=lot),b:dict(lot=back_lot or lot)},
                      dict(vol_front_atm=iv,vol_hv20=15,vol_front_rr=-1),
                      dict(spikes={20:spike}),vs,outlook,1.,50.,selected=selected)
        return dict(out[2])

    def test_both_decisions_and_each_outlook(self):
        for outlook, sizes in [('Bullish',(2,1)),('Mildly bullish',(2,1)),('Neutral / range',(1,1)),
                               ('Bearish',(1,2)),('Mildly bearish',(1,2))]:
            self.assertEqual(position_sizes(outlook),sizes)
            for gap, strategy in [(2.,'2:1 ratio calendar'),(.1,'Iron condor')]:
                with self.subTest(outlook=outlook,strategy=strategy):
                    selected = {}
                    rows=self.fixture(outlook,gap=gap,selected=selected)
                    self.assertEqual(rows['Final decision'],strategy)
                    self.assertEqual(len(selected["legs"]), 4)
                    self.assertEqual([q for _, _, _, q in selected["legs"]],
                                     [-2*sizes[0], sizes[0], -2*sizes[1], sizes[1]] if gap==2
                                     else [-sizes[0],sizes[0],-sizes[1],sizes[1]])
                    for side,k,n in zip(('PE','CE'),(95,105),sizes):
                        q=2*n if gap==2 else n
                        self.assertIn(f'Sell {q} x {k} {side}', rows[side+' legs'])
                        self.assertIn(f'buy {n} x' if gap!=2 else f'buy {n} x {k} {side} (05 Jan 2027)',rows[side+' legs'])
                    if gap==2:
                        self.assertIn('uncapped',rows['Position risk'])
                    else:
                        self.assertIn('Estimated expiry loss at full width',rows)

    def test_wait_and_incomplete_calendar(self):
        for kwargs in [dict(iv=14),dict(adx=35),dict(spike=.5),dict(flow='incomplete')]:
            self.assertEqual(self.fixture('Bearish',**kwargs)['Final decision'],'Wait')
        self.assertEqual(self.fixture('Insufficient data')['Final decision'],'Wait')
        self.assertEqual(self.fixture('Bearish', back_lot=70)['Final decision'], 'Iron condor')
        other = self.fixture('Bearish', missing=True)
        self.assertEqual(other['Final decision'], '2:1 ratio calendar')
        self.assertIn('110 CE', other['CE legs'])

    def test_matched_range_and_touch_ranking(self):
        windows = dict(vix=np.r_[np.full(40,15.), 35.], up=np.r_[np.full(40,.08), .50],
                       dn=np.r_[np.full(40,.06), .50], end=np.zeros(41))
        sample = matched_windows(windows, 15.)
        self.assertEqual(len(sample['up']), 40)
        sel = dict(spot=100., move=5., atr=4., trend="Uptrend")
        bounds = side_ranges(sel, sample, 1.)
        self.assertEqual(bounds, {'pe': (6.,11.), 'ce': (9.,14.)})
        self.assertIsNone(matched_windows(windows, 40.))
        p_near = Vertical(95,90,90,500,100)
        p_far = Vertical(92,87,60,500,100)
        call = Vertical(110,115,60,500,100)
        best = condor_plan([p_near,p_far],[call],0,.15,sample=sample,spot=100.)
        self.assertEqual(best[1], p_far)

    def test_planned_exit_reprices_exact_signed_lots(self):
        day = dt.date(2026,12,8)
        f, b = pd.to_datetime(['2026-12-29','2027-01-05'])
        chains, infos = {}, {}
        for e in (f,b):
            dte=(e.date()-day).days
            t=dte/365
            infos[e]=dict(spot=100.,F=100.,Tm=t,dte=dte,lot=65)
            chains[e]=pd.DataFrame(index=[95,105])
            for side in ('pe','ce'):
                chains[e][side+'_iv']=.20
                chains[e][side+'_px']=[b76(100,k,t,.20,RISK_FREE,side.upper()) for k in (95,105)]
        legs=[(f,95,'PE',-4),(b,95,'PE',2),(f,105,'CE',-2),(b,105,'CE',1)]
        sel=dict(front=f,back=b,exit=dt.date(2026,12,24),spot=100.,move=5.)
        with patch.dict(PLAN,round_trip_per_leg_lot=50.):
            panels=planned_risk(sel,chains,infos,dict(legs=legs),day)
        table=panels[0]
        value=0.
        for e,k,cp,q in legs:
            remaining=(e.date()-sel['exit']).days/365
            value+=q*65*(b76(100,k,remaining,.20,RISK_FREE,cp)-chains[e].at[k,cp.lower()+'_px'])
        value-=9*50
        row=next(x for x in table[2] if x[0].startswith('+0 SD'))
        self.assertEqual(row[2], f'{value:+,.2f}')
        self.assertEqual(len(panels[1][2]), 2)
        self.assertIn('Unavailable', planned_risk(sel,chains,infos,{},day)[0][-1])


