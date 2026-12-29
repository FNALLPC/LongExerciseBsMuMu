---
title: "Task 4: Construct signal and background models"
---

<!-- REVIEW: timing, questions, objectives, keypoints to be filled in the header above. -->

<img src="../fig/model_components_1.png" alt="Components of the fit model" width="100%">

Now we shall move ahead to construct the PDF models for the actual target, $B_s \to \mu^+\mu^-$ decays. The steps are similar to the fits to the normalization/control channels: build the model for each component, collect all of them, and construct a maximum likelihood fitter on top of them. In this exercise a much simpler model will be introduced: we will only fit the invariant mass distribution, and with only four components (and do not consider $\mathcal{B}(B^0 \to \mu^+\mu^-)$ decay as one of the parameter of interests), as shown in the plot above. Note the official BMM4 fits were performed in 3D, and with 6 components.

Another key information one needs to consider is the BDT threshold(s) in each category. In principle multiple categories can be introduced in each channel (year/era/detector region), but here again, a simplified version is considered with only one BDT cut in each category. A fine-tuned BDT threshold should be introduced at some point, but in the following demonstration/example code, we will start with a simple, fixed BDT threshold of >0.8 throughout all of the 8 categories. You will have to optimize this by yourself in the next task.

Here some information about each components to be included in the fit:
*  Signal $B_s \to \mu^+\mu^-$:
  *  An obvious/essential component!
  *  To be modeled by a Gaussian plus a Crystal-Ball line, ie. the [RooCBShape](https://root.cern.ch/doc/master/classRooCBShape.html) class.
  *  Also need to calculate the efficiencies after the BDT cut.

*  Peaking background
  *  Including all of the $B \to hh$ (two-body hadronic decays), and $B^0 \to \mu^+\mu^-$ (merged, treated as a background here).
  *  Will have to scale/weight the MC samples according to their expected yields and use the MC mixture to determine the PDF model.
  *  To be modeled by a non-parametric keys PDF with the [RooKeysPdf](https://root.cern.ch/doc/master/classRooKeysPdf.html) class.
  *  Sum of expected yields (and the associated uncertainty) should be evaluated, to be used in the fit.

*  Semileptonic background
  *  Including all of the $B \to h\mu\nu$ and $B \to h\mu\mu$ 3-body decays.
  *  Similar treatment as for the peaking background, have to scale/weight the MC samples according to their expected yields and use the MC mixture to determine the PDF model; to be modeled by a non-parametric keys PDF.
  *  Sum of expected yields (and the associated uncertainty) should be evaluated, to be used in the fit.

*  Combinatorial background
  *  The major background component.
  *  To be modeled by a linear function (Bernstein polynomial to avoid negative PDF, via [RooBernstein](https://root.cern.ch/doc/master/classRooBernstein.html) class).
  *  Fit from data directly, only need to calculate an initial "guess" of the yield.

Although the normalization channel ($B^+ \to J/\psi K^+$) is not part of the fit, it is still necessary to fit it again, estimate the yield and total efficiency, after the selected BDT threshold. Hence:
*  Normalization
  *  Just recycle the fitting code introduced for the $f_s/f_u$ check
  *  Need to calculate the fitted yield as well as total efficiency (including the "base" efficiency of the preselection, as given by the CSV file, and the cuts applied on top of the trees, such as a tighter BDT threshold).

Remark: in this exercise we have ignored many technical details, including the carefully calculated systematic uncertainties. The model is also significantly simplified (ie. the per-event mass resolution is not considered in the following example; you are encouraged to test such kind of 2D model after the school). We have also skipped the very important step of data-MC comparisons and validations, to be carried out before entering the stage of fitting, not even to mention the construction of BDT variables and training/validating tasks. Please be aware!

## Task #4-1: Construct peaking background PDF

As mentioned above, in order to construct proper models for peaking backgrounds, one has to scale/weight the MC samples according to their expected yields and use the MC mixture to determine the PDF model. Here an example code to do this (you can find here the [common.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/common.py) file):

~~~
import ROOT
from common import INPUT_PATH, effyield, N_bdmmMc, dN_bdmmMc

cate    = 0
bdt_min = 0.8

decay      = []
yield_     = []
yield_err  = []

# B0 -> mu mu
decay.append("bdmmMc");      yield_.append(effyield[cate][N_bdmmMc]);      yield_err.append(effyield[cate][dN_bdmmMc])

m   = ROOT.RooRealVar("m",   "", 4.9, 5.9)
wgt = ROOT.RooRealVar("wgt", "", 1., 0., 1000.)
rds = ROOT.RooDataSet("rds", "", ROOT.RooArgSet(m, wgt), "wgt")

sum_weight     = 0.
sum_weight_err = 0.
rds.weightError(ROOT.RooAbsData.SumW2)

# First pass: find largest weight across samples
weight_max = 0.
for proc in range(len(decay)):
    fin = ROOT.TFile.Open(INPUT_PATH + decay[proc] + ".root")
    tin = fin.Get(decay[proc])
    n_cate = tin.GetEntries("cate==%d" % cate)
    weight = yield_[proc] / float(n_cate)
    if weight > weight_max:
        weight_max = weight
    fin.Close()

# Second pass: fill dataset
cate_t = ROOT.std.vector('unsigned int')(1)
m_t    = ROOT.std.vector('float')(1)
bdt_t  = ROOT.std.vector('float')(1)

for proc in range(len(decay)):
    fin = ROOT.TFile.Open(INPUT_PATH + decay[proc] + ".root")
    tin = fin.Get(decay[proc])

    n_cate     = tin.GetEntries("cate==%d" % cate)
    weight     = yield_[proc]     / float(n_cate)
    weight_err = yield_err[proc]  / float(n_cate)

    print("weight %g weight_err %g" % (weight, weight_err))

    tin.SetBranchAddress("cate", cate_t.data())
    tin.SetBranchAddress("m",    m_t.data())
    tin.SetBranchAddress("bdt",  bdt_t.data())

    for evt in range(tin.GetEntries()):
        tin.GetEntry(evt)
        if cate_t[0] != cate: continue
        if bdt_t[0] <= bdt_min: continue
        m.setVal(m_t[0])
        wgt.setVal(weight / weight_max)
        rds.add(ROOT.RooArgSet(m, wgt), weight / weight_max)

        sum_weight     += weight
        sum_weight_err += weight_err
    fin.Close()
~~~
{: .language-python}

In the code above, we first put in the name of decay (ie. "bdmmMc", indicating $B^0\to\mu^+\mu^-$), the expected yields (and the associated uncertainty) from the `effyield` table into python lists. In the "proc" loop we go through all processes (although there is only one for now), calculate the weights according to the ratio between the expected yield and the input MC size. The sum of the event weights after the specific BDT cut is a direct representation of expected yield after the selection. The uncertainties are added linearly since all the uncertainties in the `effyield` table are systematics (including the uncertainties on the branching fractions and so on). The next step is to build a `RooKeysPdf` based on the weighted MC samples and produce a plot, ie:

~~~
# ...
pdf = ROOT.RooKeysPdf("pdf", "", m, rds, ROOT.RooKeysPdf.NoMirror, 2.0)

frame = m.frame()
rds.plotOn(frame)
pdf.plotOn(frame)
frame.Draw()

print("Category:", cate)
print("BDT min:", bdt_min)
print("Sum of weights: %g +- %g" % (sum_weight, sum_weight_err))
~~~
{: .language-python}

Now all we need to do is to include all of the "peaking" channels into the `decay/yield/yield_err` lists. This should include "bdmmMc" ($B^0 \to \mu\mu$), "bstohhMcBg" (including all the $B_s \to {\rm hadron\,hadron}$ decays, as $B_s \to KK$, $B_s \to K\pi$, $B_s \to \pi\pi$), "bdtohhMcBg" (including all the $B^0 \to {\rm hadron\,hadron}$ decays, as $B^0 \to KK$, $B^0 \to K\pi$, $B^0 \to \pi\pi$). An example PDF projection is shown below.

<img src="../fig/task_4_1.png" alt="Peaking background PDF" width="50%">

> ## Exercise
>
> Build a "peak" background PDF model including all the peaking two-body rare decays listed above
>
> > ## Full code
> >
> > * [task_4_1.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_4_1.py)
> {: .solution}
{: .challenge}

## Task #4-2: Construct semileptonic background PDF

The background PDF for semileptonic 3-body B decays can be constructed with a very similar method, except
*  Have to replace the inputs for the `decay/yield/yield_err` lists with the corresponding decays: "bskmunuMcBg" ($B_s \to K\mu\nu$), "bdpimunuMcBg" ($B^0 \to \pi\mu\nu$), "bdpimumuMcBg" ($B^0\to\pi^0\mu\mu$), and "bupimumuMcBg" ($B^+\to\pi^+\mu\mu$).
*  Better to change the option for `RooKeysPdf` as below, otherwise one may observe some boundary effect at the left-hand side edge.

~~~
pdf = ROOT.RooKeysPdf("pdf", "", m, rds, ROOT.RooKeysPdf.MirrorLeft, 2.0)
~~~
{: .language-python}

Again, an example projection is given below.

<img src="../fig/task_4_2.png" alt="Semileptonic background PDF" width="50%">

> ## Exercise
>
> Build a "semi" background PDF model including all of the semileptonic 3-body rare decays listed above
>
> > ## Full code
> >
> > * [task_4_2.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_4_2.py)
> {: .solution}
{: .challenge}

## Task #4-3: Derive signal PDF from MC events

The next step is to build the signal ($B_s\to\mu^+\mu^-$) PDF based on the MC samples. The $B_s\to\mu^+\mu^-$ events have a slightly longer tail compared to $J/\psi K^+$, hence a model consisting with a Crystal-ball function plus a Gaussian is introduced. One can start with the following piece of code:

~~~
# ...
m   = ROOT.RooRealVar("m", "", 4.9, 5.9)
rds = ROOT.RooDataSet("rds", "", ROOT.RooArgSet(m))

fin = ROOT.TFile.Open(INPUT_PATH + "bsmmMc.root")
tin = fin.Get("bsmmMc")

cate_t = ROOT.std.vector('unsigned int')(1)
m_t    = ROOT.std.vector('float')(1)
bdt_t  = ROOT.std.vector('float')(1)
tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("m",    m_t.data())
tin.SetBranchAddress("bdt",  bdt_t.data())

evtcount = [0, 0]
for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if cate_t[0] != cate: continue
    evtcount[0] += 1
    if bdt_t[0] <= bdt_min: continue
    evtcount[1] += 1
    m.setVal(m_t[0])
    rds.add(ROOT.RooArgSet(m))

eff       = float(evtcount[1]) / float(evtcount[0]) * effyield[cate][Eff_bsmmMc]
eff_error = effyield[cate][dEff_bsmmMc] / effyield[cate][Eff_bsmmMc] * eff  # ignore MC statistical error
fin.Close()

bs_mean1   = ROOT.RooRealVar("bs_mean1",   "", 5.37, 5.2, 5.5)
bs_mean2   = ROOT.RooRealVar("bs_mean2",   "", 5.37, 5.2, 5.5)
bs_sigma1  = ROOT.RooRealVar("bs_sigma1",  "", 0.030, 0.005, 0.060)
bs_sigma2  = ROOT.RooRealVar("bs_sigma2",  "", 0.080, 0.040, 0.200)
bs_cbalpha = ROOT.RooRealVar("bs_cbalpha", "", 1., 0., 4.)
bs_cbn     = ROOT.RooRealVar("bs_cbn",     "", 1., 0., 4.)
bs_frac    = ROOT.RooRealVar("bs_frac",    "", 0.7, 0., 1.)
bs_gaus    = ROOT.RooGaussian("bs_gaus",   "", m, bs_mean1, bs_sigma1)
bs_cbline  = ROOT.RooCBShape("bs_cbline",  "", m, bs_mean2, bs_sigma2, bs_cbalpha, bs_cbn)
pdf        = ROOT.RooAddPdf("pdf", "", ROOT.RooArgList(bs_gaus, bs_cbline), ROOT.RooArgList(bs_frac))
pdf.fitTo(rds)
~~~
{: .language-python}

The model should be sufficient to model the signal shape as shown in the example figure below. In the piece of code above we also calculate the total efficiencies by counting the signal MC events passing the additional BDT cut, and multiplying it with the base efficiency in the `effyield` table. For the 0th category and a BDT cut of 0.8, the total efficiency is 0.262%.

<img src="../fig/task_4_3.png" alt="Signal PDF" width="50%">

> ## Exercise
>
> Build the signal PDF model as described above
>
> > ## Full code
> >
> > * [task_4_3.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_4_3.py)
> {: .solution}
{: .challenge}

## Task #4-4: Revisit the normalization channel, $B^+\to J/\psi K^+$

A similar calculation of efficiency as well as yield extraction should be carried out for the normalization channel $B^+\to J/\psi K^+$. The task is rather straightforward since it can be performed with a simple modification to the code we have introduced in task #3 (or from task #2-4). The key modifications are collected in the following code snapshot:

~~~
# ...
# --- Load MC ---
fin = ROOT.TFile.Open(INPUT_PATH + "bupsikMc.root")
tin = fin.Get("bupsikMc")

tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("m",    m_t.data())

evtcount = [0, 0]
for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if cate_t[0] != cate: continue
    evtcount[0] += 1
    if m_t[0] < 5.0 or m_t[0] >= 5.8: continue
    evtcount[1] += 1
    m.setVal(m_t[0])
    rds_mc.add(ROOT.RooArgSet(m))
eff       = float(evtcount[1]) / float(evtcount[0]) * effyield[cate][Eff_bupsikMc]
eff_error = effyield[cate][dEff_bupsikMc] / effyield[cate][Eff_bupsikMc] * eff  # ignore MC statistical error
fin.Close()
~~~
{: .language-python}

All we need to do is evaluating the total efficiency (=efficiency of the mass cut, and multiply it with the base efficiency). For the 0th category, the total efficiency is calculated to be 0.100% and the total observed yield is $266198 \pm 799$. The projections of $J/\psi K^+$ MC and data events can be found below.

<img src="../fig/task_4_4a.png" alt="Normalization channel, MC" width="50%">

<img src="../fig/task_4_4b.png" alt="Normalization channel, data" width="50%">

> ## Exercise
>
> Prepare the code for normalization channel accordingly
>
> > ## Full code
> >
> > * [task_4_4.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_4_4.py)
> {: .solution}
{: .challenge}

## Task #4-5: Store PDF models into RooWorkspace

In task #4-1/2/3/4, we managed to create the PDFs for the single components and for a single category at a time -- but the full maximum likelihood fitter requires the PDFs of all components and for every category! We need to "collect" all of the PDF models in the same place, connect all of them into a global PDF and simultaneously fit the data from 8 categories. Technically one can definitely build all the PDFs on the fly and perform a fit afterwards, but it can be rather inefficient and slow. In the following example we will modify the codes introduced earlier and store the output PDF models (and some of the key variables) into a common RooWorkspace; with the workspace one can easily reload the models back to memory, so that those PDFs can be used to build the global PDF afterwards.

The following (simple) modifications are required for this task. First we shall define the functions of each task with proper arguments (the RooWorkspace, selected category index, and BDT threshold):

~~~
def build_pdf_peak(wspace, cate, bdt_min): ...
def build_pdf_semi(wspace, cate, bdt_min): ...
def build_pdf_bs(wspace, cate, bdt_min): ...
def fit_bupsik(wspace, cate, bdt_min): ...
~~~
{: .language-python}

The body of those functions can be just copied from the codes introduced in task #4-1/2/3/4. At the end of each function we need to store the output PDF as well as the yields and efficiencies in the workspace. (Note: it would be better to delete those allocated objects such as `TCanvas`, `RooPlot`, etc, before the end of these routines as well.)

~~~
def build_pdf_peak(wspace, cate, bdt_min):
    # ...
    wspace.Import(pdf)
    wspace.Import(ROOT.RooRealVar("N_peak_%d" % cate, "", sum_weight))

def build_pdf_semi(wspace, cate, bdt_min):
    # ...
    wspace.Import(pdf)
    wspace.Import(ROOT.RooRealVar("N_semi_%d" % cate, "", sum_weight))

def build_pdf_bs(wspace, cate, bdt_min):
    # ...
    bs_mean1.setConstant(True)
    bs_mean2.setConstant(True)
    bs_sigma1.setConstant(True)
    bs_sigma2.setConstant(True)
    bs_cbalpha.setConstant(True)
    bs_cbn.setConstant(True)
    bs_frac.setConstant(True)
    wspace.Import(pdf)
    wspace.Import(ROOT.RooRealVar("Eff_bs_%d" % cate, "", eff))

def fit_bupsik(wspace, cate, bdt_min):
    # ...
    wspace.Import(ROOT.RooRealVar("N_bu_%d"   % cate, "", n_sig.getVal()))
    wspace.Import(ROOT.RooRealVar("Eff_bu_%d" % cate, "", eff))
~~~
{: .language-python}

The model parameters for signal $B_s \to \mu\mu$ process can be fixed before saving it in the workspace. In addition to the tasks introduced earlier, we should also construct the model for combinatorial background. We just need to add a linear function (as Bernstein polynomial here), and a floating yield with an initial guess. Here is the small piece of code for this remaining model:

~~~
def build_pdf_comb(wspace, cate, bdt_min):
    m = ROOT.RooRealVar("m", "", 4.9, 5.9)

    comb_B1 = ROOT.RooRealVar("comb_B1_%d" % cate, "", 0.5, 0., 1.)
    comb_B2 = ROOT.RooFormulaVar("comb_B2_%d" % cate, "", "1.-@0", ROOT.RooArgList(comb_B1))
    pdf     = ROOT.RooBernstein("pdf_comb_%d" % cate, "", m, ROOT.RooArgList(comb_B1, comb_B2))

    fin = ROOT.TFile.Open(INPUT_PATH + "bmmData-blind.root")
    tin = fin.Get("bmmData")

    N_comb_guess = float(tin.GetEntries("cate==%d&&bdt>%g&&m>5.45" % (cate, bdt_min)))
    N_comb_guess *= 1.0 / 0.45  # scale to full mass region
    fin.Close()

    print("Category:", cate)
    wspace.Import(pdf)
    wspace.Import(ROOT.RooRealVar("N_comb_%d" % cate, "", N_comb_guess, 0., N_comb_guess * 10.))
~~~
{: .language-python}

The expected yield is just obtained by counting the number of events in the high mass sideband (5.45<m<5.9), and scaling them to the full mass region (4.9<m<5.9), assuming a flat distribution. The construction of a Bernstein polynomial (1st order) takes two parameters, but there is only one free parameter due to the normalization condition. Here we enforce the sum of the two parameters to be one. At this point we need to prepare a code to loop over all the categories and save the resulting workspace into a file as following:

~~~
# ...
wspace = ROOT.RooWorkspace("wspace")

for cate in range(N_Categories):
    bdt_min = 0.80
    build_pdf_peak(wspace, cate, bdt_min)
    build_pdf_semi(wspace, cate, bdt_min)
    build_pdf_bs(wspace, cate, bdt_min)
    build_pdf_comb(wspace, cate, bdt_min)
    fit_bupsik(wspace, cate, bdt_min)

wspace.writeToFile("wspace.root")
~~~
{: .language-python}

> ## Exercise
>
> Construct the code as described above, and produce the corresponding workspace file
>
> > ## Full code
> >
> > * [task_4_5.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_4_5.py)
> {: .solution}
{: .challenge}

Once the wspace.root has been produced, it is straightforward to double-check if all of the variables and PDF models are in place, for example:

~~~
import ROOT

fin    = ROOT.TFile.Open("wspace.root")
wspace = fin.Get("wspace")
wspace.Print()
~~~
{: .language-python}

~~~
RooWorkspace(wspace) wspace contents

variables
---------
(Eff_bs_0,Eff_bs_1,Eff_bs_2,Eff_bs_3,Eff_bs_4,Eff_bs_5,Eff_bs_6,Eff_bs_7...
......
p.d.f.s
-------
RooCBShape::bs_0_cbline[ m=m m0=bs_0_mean2 sigma=bs_0_sigma2 alpha=bs_0_cbalpha n=bs_0_cbn ] = 0.548345
......
~~~
{: .output}

If one wants to verify just one of many stored PDF, it can be done by using typical RooFit commands, e.g.

~~~
frame  = wspace.var("m").frame()
wspace.pdf("pdf_bs_0").plotOn(frame)

canvas = ROOT.TCanvas("canvas", "", 600, 600)
frame.Draw()
canvas.Print("pdf_bs_0.png")
~~~
{: .language-python}

And one can see a display of the PDF like the plot below.

<img src="../fig/task_4_5.png" alt="Signal PDF of category 0 read back from the workspace" width="50%">

{% include links.md %}
