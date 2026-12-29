---
title: "Task 3: Verify the fs/fu dependence"
teaching: 10
exercises: 30
questions:
- 'How do we compute the fs/fu production fraction ratio?'
objectives:
- 'Fit the $B_s \to J/\psi\phi$ channel to extract the Bs yield.'
- 'Compute fs/fu from the ratio of the two channel yields.'
---

<!-- REVIEW: keypoints to be filled in the header above. -->

As discussed in the introductory lecture, the ratio of fragmentation fraction, $f_s/f_u$, is an external input to this analysis. Experimental situation is not very clear: LHCb observes some non-trivial $p_T$ dependence (ref. PRD 100, 031102), but not the case for ATLAS (ref. PRL 115, 262001). Also there is no obvious dependence in terms of $\eta$. It would be nice to check this in the exercise as well!

The key idea is to measure the production ratio between $B_s \to J/\psi \phi$ (as the $f_s$ part) and $B^+ \to J/\psi K^+$ (as the $f_u$ part). One has to measure the yields for these two processes (in a particular phase-space, or $p_T$/$\eta$ region), correct for their efficiencies, and correct for their branching fractions. Note such a ratio study cannot be a pure/absolute measurement of $f_s/f_u$, since the known decay branching fraction of $B_s \to J/\psi \phi$ depends on $f_s/f_u$, ie. one cannot use the fraction in the study and perform the measurement of itself. But a relative study (dependence in $p_T$/$\eta$) can be performed. Note the current PDG estimate the fraction $f_s/f_u = 0.252 \pm 0.012$ from an average of LHCb and ATLAS 7 TeV results.

All we need to do is to re-cycle the code we produced for task #2. First one shall define a particular phase-space to perform the study at the beginning of the code, e.g.

~~~
# ...
cate    = 2
pt_min  = 20.0
pt_max  = 30.0
eta_min = 0.
eta_max = 2.5
~~~
{: .language-python}

Let's pick up category index = 2, which is the 2016GH/central region. The $p_T$ bin between 20 and 30 GeV and the full $\eta$ region is selected here. The piece of code for reading the data should be updated as

~~~
# ...
# --- Read data ---
fin = ROOT.TFile.Open(INPUT_PATH + "bupsikData.root")
tin = fin.Get("bupsikData")

cate_t = ROOT.std.vector('unsigned int')(1)
m_t    = ROOT.std.vector('float')(1)
wgt_t  = ROOT.std.vector('float')(1)
pt_t   = ROOT.std.vector('float')(1)
eta_t  = ROOT.std.vector('float')(1)
tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("wgt",  wgt_t.data())
tin.SetBranchAddress("m",    m_t.data())
tin.SetBranchAddress("pt",   pt_t.data())
tin.SetBranchAddress("eta",  eta_t.data())

for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if cate_t[0] != cate: continue
    if m_t[0] < 5.0 or m_t[0] >= 5.8: continue
    if pt_t[0] < pt_min or pt_t[0] >= pt_max: continue
    if abs(eta_t[0]) < eta_min or abs(eta_t[0]) >= eta_max: continue
    m.setVal(m_t[0])
    wgt.setVal(wgt_t[0])
    rds_data.add(ROOT.RooArgSet(m, wgt), wgt_t[0])
fin.Close()
~~~
{: .language-python}

Now the addresses of **pt** and **eta** branches should be assigned, and a selection requirement should be introduced in the event loop as given above. A very similar fix to the MC reading code has to be adopted as well:

~~~
# ...
# --- Read MC ---
fin = ROOT.TFile.Open(INPUT_PATH + "bupsikMc.root")
tin = fin.Get("bupsikMc")

tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("m",    m_t.data())
tin.SetBranchAddress("pt",   pt_t.data())
tin.SetBranchAddress("eta",  eta_t.data())

evtcount = [0, 0]
for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if cate_t[0] != cate: continue
    evtcount[0] += 1
    if m_t[0] < 5.0 or m_t[0] >= 5.8: continue
    if pt_t[0] < pt_min or pt_t[0] >= pt_max: continue
    if abs(eta_t[0]) < eta_min or abs(eta_t[0]) >= eta_max: continue
    evtcount[1] += 1
    m.setVal(m_t[0])
    rds_mc.add(ROOT.RooArgSet(m))

eff       = evtcount[1] / evtcount[0]
eff_error = math.sqrt(eff * (1. - eff) / evtcount[0])
fin.Close()
~~~
{: .language-python}

Another ingredient of the measurement is the efficiency of the phase-space requirement. Hence a simple estimation based on counting (`evtcount`) of the signal MC is carried out. In the end of the code we can print out the summary of the fitting results:

~~~
# ...
print("Category:", cate)
print("pt range: %.1f, %.1f" % (pt_min, pt_max))
print("|eta| range: %.1f, %.1f" % (eta_min, eta_max))
print("Selection efficiency: %.5f +- %.7f" % (eff, eff_error))
print("Observed yield: %.4f +- %.4f" % (n_sig.getVal(), n_sig.getError()))
~~~
{: .language-python}

By applying the same updates for both $J/\psi K^+$ and $J/\psi \phi$ events, one can obtain the results of the fit as following:

(for $J/\psi K^+$)

~~~
Category: 2
pt range: 20.0, 30.0
|eta| range: 0.0, 2.5
Selection efficiency: 0.32762 +- 0.0014842
Observed yield: 106745.0982 +- 782.2205
~~~
{: .output}

(for $J/\psi \phi$)

~~~
Category: 2
pt range: 20.0, 30.0
|eta| range: 0.0, 2.5
Selection efficiency: 0.39079 +- 0.0015429620082814742
Observed yield: 7593.799883441314 +- 206.9391415422838
~~~
{: .output}

The selection efficiency reported above is just for the efficiency of the phase-space requirement. An important factor, the efficiency of the preselections (including the muon ID, BDT cut, etc) has to be checked from the given effyield.csv file. These "base" efficiencies for $J/\psi K^+$ and $J/\psi \phi$ in category index 2 are 0.001267 and 0.0005476, respectively.

The fraction $f_s$ is proportional to $N(J/\psi \phi)/\epsilon_{\rm ps}(J/\psi \phi)/\epsilon_{\rm base}(J/\psi \phi)/\mathcal{B}(B_s\to J/\psi \phi \to \mu\mu KK)$, and $f_u$ is proportional to $N(J/\psi K^+)/\epsilon_{\rm ps}(J/\psi K^+)/\epsilon_{\rm base}(J/\psi K^+)/\mathcal{B}(B^+\to J/\psi K^+\to\mu\mu K)$. The $\epsilon_{\rm ps}$ is the efficiency for the phase-space cut, and $\epsilon_{\rm base}$ is the base efficiency mentioned above. The only missing factors are the decay branching fractions: $\mathcal{B}(B_s\to J/\psi \phi) = (1.08\pm0.08)\times 10^{-3}$, $\mathcal{B}(B^+\to J/\psi K^+) = (1.010\pm0.028)\times 10^{-3}$, and $\mathcal{B}(\phi \to K^+K^-) = 49.2 \pm 0.5\%$.

By injecting all of the numeric values above, the $f_s/f_u$ fraction of the selected phase-space (20<$p_T$<30 GeV) can be evaluated as

$f_s/f_u = 0.262 \pm 0.008 \pm 0.021$

where the first uncertainty is the non-correlated error (e.g. statistical uncertainties from the fit and MC statistics), and the second uncertainty is the common errors (e.g. the decay branching fractions). Note we have ignored the systematic uncertainties provided in the effyield.csv table since they are basically dominated by the uncertainties in the branching fractions.

> ## Exercise
>
> Verify the fits and calculations above
>
> > ## Full code
> >
> > * [task_3_1.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_3_1.py)
> > * [task_3_2.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_3_2.py)
> > * [task_3_3.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_3_3.py)
> {: .solution}
{: .challenge}

> ## Exercise
>
> Verify $p_T$ and $\eta$ dependence of $f_s/f_u$
{: .challenge}

For example, evaluate $f_s/f_u$ in the following phase-space regions (fill the following table accordingly; you can fine tune the binning as well). Also consider to produce the plots (such as $f_s/f_u$ versus $p_t$, $f_s/f_u$ versus $\eta$).

| pt range | $f_s/f_u$ | abs(eta) range | $f_s/f_u$ |
|---|---|---|---|
| 10-12 GeV | x.xxx +- y.yyy +- z.zzz | 0.0-0.2 | x.xxx +- y.yyy +- z.zzz |
| 12-14 GeV | ... | 0.2-0.4 | ... |
| 14-16 GeV | ... | 0.4-0.6 | ... |
| 16-18 GeV | ... | 0.6-0.8 | ... |
| 18-20 GeV | ... | 0.8-1.0 | ... |
| 20-24 GeV | ... | 1.0-1.2 | ... |
| 24-30 GeV | ... | 1.2-1.6 | ... |
| 30-40 GeV | ... |  |  |
| 40-60 GeV | ... |  |  |
| 60-120 GeV | ... |  |  |

{% include links.md %}
