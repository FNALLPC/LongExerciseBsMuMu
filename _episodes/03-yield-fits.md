---
title: "Task 2: Yield extraction with fits to the normalization and control channels"
---

We are going to demonstrate how to construct a maximum likelihood fitter to extract the yields of the normalization channel ($B^+ \to J/\psi K^+$) and control channel ($B_s \to J/\psi \phi$) decays step-by-step.

## Task #2-1: Fit to $B^+ \to J/\psi K^+$ MC

The first task is to read the $B^+ \to J/\psi K^+$ MC samples and construct a simple signal PDF. One can process the root file as the following code by first creating an observable **m**, representing the invariant mass of the candidate, then reading the ttree from the root file and creating the corresponding RooFit data set **rds_mc** with only two columns (mass and category):

~~~
import ROOT
from common import INPUT_PATH

cate_t = 0

m = ROOT.RooRealVar("m", "", 5.0, 5.8)
cate = ROOT.RooRealVar("cate", "", -1, 20)

# B -> J/psi K MC
fin = ROOT.TFile.Open(INPUT_PATH + "bupsikMc.root")
tin = fin.Get("bupsikMc")

rds_mc = ROOT.RooDataSet("rds_mc", "rds_mc", tin, ROOT.RooArgSet(cate, m))
rds_mc = rds_mc.reduce(m, "m >= 5.0 && m <= 5.8 && cate==%d" % cate_t)
~~~
{: .language-python}

Through the "reduce" method of RooDataSets, we select one specific category (in this case, we select the 0th, i.e. 2016BF/central).

Then, one can start to construct a double-Gaussian model, and perform a fit to the loaded sample:

~~~
# ...
# Construct Double Gaussian Model
sig_mean1  = ROOT.RooRealVar("sig_mean1",  "", 5.28, 5.2, 5.4)
sig_mean2  = ROOT.RooRealVar("sig_mean2",  "", 5.28, 5.2, 5.4)
sig_sigma1 = ROOT.RooRealVar("sig_sigma1", "", 0.030, 0.005, 0.060)
sig_sigma2 = ROOT.RooRealVar("sig_sigma2", "", 0.080, 0.040, 0.200)
sig_frac   = ROOT.RooRealVar("sig_frac",   "", 0.9, 0.5, 1.0)

sig_g1 = ROOT.RooGaussian("sig_g1", "", m, sig_mean1, sig_sigma1)
sig_g2 = ROOT.RooGaussian("sig_g2", "", m, sig_mean2, sig_sigma2)
pdf_sig = ROOT.RooAddPdf("pdf_sig", "", ROOT.RooArgList(sig_g1, sig_g2), ROOT.RooArgList(sig_frac))

# Fit
pdf_sig.fitTo(rds_mc)
~~~
{: .language-python}

In fact the code snapshot given above should already produce a working fit. The results of the fit as returned from Minuit are

~~~
sig_frac = 0.926022 +/- 0.00179216 (limited)
sig_mean1 = 5.27971 +/- 5.56694e-05 (limited)
sig_mean2 = 5.26646 +/- 0.000814312 (limited)
sig_sigma1 = 0.0156007 +/- 5.44464e-05 (limited)
sig_sigma2 = 0.0627436 +/- 0.000724307 (limited)
~~~
{: .output}

Surely it is kind of difficult to check the goodness of the fit by just looking at the fitted parameters. It would be much better to produce a projection plot along the main observable (mass **m**) and overlap the fitting curve on top of it. This can be carried out by adding the following piece of code after the call to the `fitTo()` function:

~~~
# ...
frame = m.frame()
rds_mc.plotOn(frame)
pdf_sig.plotOn(frame)

canvas = ROOT.TCanvas("canvas", "", 600, 600)
frame.Draw()
canvas.Print("task_2_1.png")
~~~
{: .language-python}

With some simple decoration works one should be able to obtain such a plot:

<img src="../fig/task_2_1.png" alt="Fit to B+ to J/psi K+ MC" width="50%">

> ## Exercise
>
> Work out the code, perform the fit, add legend/decorations to the resulting projection plot
>
> > ## Full code
> >
> > * [task_2_1.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_2_1.py)
> {: .solution}
{: .challenge}

> ## Exercise
>
> Fit with the events from other categories and/or in different phase-space region (ie. different pt thresholds).
{: .challenge}

## Task #2-2: Fit to $B^+ \to J/\psi K^+$ data

The next step is to perform the fit on real data events. This code is similar to previous one, but you need to replace the input MC tree with the data tree, as given below. In this task we have used an explicit "for-loop" instead of using the "reduce" method of RooFit. The two things are basically same. Users can choose whichever they prefer.

~~~
# ...
m   = ROOT.RooRealVar("m",   "", 5.0, 5.8)
wgt = ROOT.RooRealVar("wgt", "", 1., 0., 1000.)
rds_data = ROOT.RooDataSet("rds_data", "", ROOT.RooArgSet(m, wgt), "wgt")

fin = ROOT.TFile.Open(INPUT_PATH + "bupsikData.root")
tin = fin.Get("bupsikData")

cate_t = ROOT.std.vector('unsigned int')(1)
m_t    = ROOT.std.vector('float')(1)
wgt_t  = ROOT.std.vector('float')(1)
tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("m",    m_t.data())
tin.SetBranchAddress("wgt",  wgt_t.data())

for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if cate_t[0] != category:
        continue
    if m_t[0] < 5.0 or m_t[0] >= 5.8:
        continue
    m.setVal(m_t[0])
    wgt.setVal(wgt_t[0])
    rds_data.add(ROOT.RooArgSet(m, wgt), wgt_t[0])

fin.Close()
~~~
{: .language-python}

The event weight **wgt** is necessary since the triggers are, in fact, prescaled in 2016 data taking. *Question: do you know what "prescaling a trigger" means?*

There are also some additional corrections to overcome the known efficiency losses due to the tracker HIP problem (basically, efficiency was lower at higher pileup). All of these effects can be corrected by introducing the proper weights when processing data events.

Based on the fit to MC we have already constructed the PDF model for signal. The data contain also background contributions though. Therefore it is needed to add other functions to model the backgrounds: for example, an exponential function can be used to model the combinatorial background, and a (conjugated) error function erfc for the $J/\psi$+X background on the left-hand side. *Question: can you guess how the function for the J/psi X background has been chosen/can be better studied?*

The joint model is then constructed by adding all three components together with the corresponding yields (a.k.a. extended PDF).

~~~
# ...
# Signal PDF (fixed from MC)
sig_mean1  = ROOT.RooRealVar("sig_mean1",  "", 5.27971)
sig_mean2  = ROOT.RooRealVar("sig_mean2",  "", 5.26646)
sig_sigma1 = ROOT.RooRealVar("sig_sigma1", "", 0.0156007)
sig_sigma2 = ROOT.RooRealVar("sig_sigma2", "", 0.0627436)
sig_frac   = ROOT.RooRealVar("sig_frac",   "", 0.926022)
sig_g1  = ROOT.RooGaussian("sig_g1", "", m, sig_mean1, sig_sigma1)
sig_g2  = ROOT.RooGaussian("sig_g2", "", m, sig_mean2, sig_sigma2)
pdf_sig = ROOT.RooAddPdf("pdf_sig", "", ROOT.RooArgList(sig_g1, sig_g2), ROOT.RooArgList(sig_frac))
n_sig   = ROOT.RooRealVar("n_sig", "", 100000, 0., 1E8)

# Combinatorial background (exponential)
comb_coeff = ROOT.RooRealVar("comb_coeff", "", -1.2, -10., 10.)
pdf_comb   = ROOT.RooExponential("pdf_comb", "", m, comb_coeff)
n_comb     = ROOT.RooRealVar("n_comb", "", 80000, 0., 1E6)

# J/psi + X background (error function)
jpsix_scale = ROOT.RooRealVar("jpsix_scale", "", 0.02, 0.001, 0.08)
jpsix_shift = ROOT.RooRealVar("jpsix_shift", "", 5.13, 5.12, 5.16)
pdf_jpsix   = ROOT.RooGenericPdf("pdf_jpsix", "", "TMath::Erfc((@0-@1)/@2)",
                                 ROOT.RooArgList(m, jpsix_shift, jpsix_scale))
n_jpsix = ROOT.RooRealVar("n_jpsix", "", 20000, 0., 1E5)

# Final model
model = ROOT.RooAddPdf("model", "", ROOT.RooArgList(pdf_sig, pdf_comb, pdf_jpsix),
                       ROOT.RooArgList(n_sig, n_comb, n_jpsix))

model.fitTo(rds_data, ROOT.RooFit.Extended(True), ROOT.RooFit.SumW2Error(True))
~~~
{: .language-python}

A fit to data with the joint PDF model should be carried out with the option `SumW2Error(true)` given that the events can be weighted (not the case for the 0th category at this moment). The result of the fit is shown as below

<img src="../fig/task_2_2.png" alt="Fit to B+ to J/psi K+ data, fixed signal shape" width="50%">

Although the fit looks not bad at all, there is an obvious issue with the fixed signal shape, ***which seems to be slightly off from the data points!***

> ## Exercise
>
> Construct the fit as explained above, produce the corresponding projection plot
>
> > ## Full code
> >
> > * [task_2_2.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_2_2.py)
> {: .solution}
{: .challenge}

> ## Exercise
>
> Release the parameters of the signal model in the fit, and see if the fit quality improves or not
{: .challenge}

## Task #2-3: Fit to $B^+ \to J/\psi K^+$ data (improved)

Surely one can indeed release the signal parameters in the fit and resolve the small difference between data and MC peaks, but it may not always work if the peak is very wide. If you just apply the same procedure to the forward category (for example the 1st category instead of 0th) the modeling becomes difficult. In order to improve the fit, here we can introduce a "correction" to MC-driven model and only float those corrections in the fit to data. In this case the basic signal shape is still defined by MC events, but the actual mean and resolution, can be different in data. The trick is as following:

~~~
# ...
# MC-fixed parameters
sigmc_mean1  = ROOT.RooRealVar("sigmc_mean1",  "", 5.27971)
sigmc_mean2  = ROOT.RooRealVar("sigmc_mean2",  "", 5.26646)
sigmc_sigma1 = ROOT.RooRealVar("sigmc_sigma1", "", 0.0156007)
sigmc_sigma2 = ROOT.RooRealVar("sigmc_sigma2", "", 0.0627436)

# Corrections: shift on mean, scale on sigma
sig_shift = ROOT.RooRealVar("sig_shift", "", 0., -0.02, 0.02)
sig_scale = ROOT.RooRealVar("sig_scale", "", 1., 0.8, 1.2)

sig_mean1  = ROOT.RooAddition("sig_mean1",  "", ROOT.RooArgList(sigmc_mean1, sig_shift))
sig_mean2  = ROOT.RooAddition("sig_mean2",  "", ROOT.RooArgList(sigmc_mean2, sig_shift))
sig_sigma1 = ROOT.RooProduct("sig_sigma1",  "", ROOT.RooArgList(sigmc_sigma1, sig_scale))
sig_sigma2 = ROOT.RooProduct("sig_sigma2",  "", ROOT.RooArgList(sigmc_sigma2, sig_scale))

sig_frac = ROOT.RooRealVar("sig_frac", "", 0.926022)
sig_g1   = ROOT.RooGaussian("sig_g1", "", m, sig_mean1, sig_sigma1)
sig_g2   = ROOT.RooGaussian("sig_g2", "", m, sig_mean2, sig_sigma2)
pdf_sig  = ROOT.RooAddPdf("pdf_sig", "", ROOT.RooArgList(sig_g1, sig_g2), ROOT.RooArgList(sig_frac))
~~~
{: .language-python}

Instead of using the MC-driven Gaussian mean and sigma directly, one can apply a mean value correction `sig_shift` and a correction on the resolution `sig_scale` on top of it, and perform the fit to data. By introducing such an improvement the fit projection would show a better agreement (look at the data points around the signal peak). *Question: do you think that, in order to evaluate the goodness of the fit, it would be useful to look at the distribution of the pulls between the fit model and the data? if yes, you can try to add it when doing the exercise (suggestion: use the dedicated Roofit method)*

<img src="../fig/task_2_3.png" alt="Fit to B+ to J/psi K+ data with shift and scale" width="50%">

Also, the fit result shows

~~~
sig_scale = 0.995598 +/- 0.00214703 (limited)
sig_shift = -0.00138271 +/- 3.62162e-05 (limited)
~~~
{: .output}

which means the $J/\psi K^+$ signal in data is 0.5% narrower and shifted to the left by 1.4 MeV, comparing to the shape from MC.

> ## Exercise
>
> Implement the fit described above
>
> > ## Full code
> >
> > * [task_2_3.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_2_3.py)
> {: .solution}
{: .challenge}

## Task #2-4: Fit to $B^+ \to J/\psi K^+$ data (improved again)

Now we managed to come up with a fairly good fit to the $J/\psi K^+$ candidates. Note, we have ignored a relatively small background component, $B^+ \to J/\psi \pi^+$ decay. The decay branching fraction of $J/\psi \pi^+$ is around 4% of the $J/\psi K^+$, and the signal distribution is much wider due to the wrong mass assignment in the reconstruction. Nevertheless this is an exercise so we do not want to make the modeling too complicated.

However there is one more thing we can still improve: ***one can run the fits to MC and to data sequentially within one code***, given that the fit to data requires the MC-driven signal model! e.g. one can read in both MC and data events, perform a fit to the MC events and determine those `sigmc_mean1/2`, `sigmc_sigma1/2`, and `sig_frac` first. Then fix them and apply the mean/width corrections, and perform a fit to data afterwards.

> ## Exercise
>
> Construct the code to perform MC and data fits in sequence
>
> > ## Full code
> >
> > * [task_2_4.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_2_4.py)
> {: .solution}
{: .challenge}

## Task #2-5: Fit to $B_s \to J/\psi \phi$ events

Another important decay, $B_s \to J/\psi \phi$, is the control channel in the analysis. Surely we shall come up with a code to perform the fit, and extract the yields as well! Basically the only difference is the mass of $B_s$ meson, which is slightly heavier (5.367 GeV), and there is no need to model the $J/\psi$+X component at the left-hand side. Hence it is, in fact, easier than the $J/\psi K^+$ events. One can come up with a fit with only signal and combinatorial background, as shown below

<img src="../fig/task_2_5a.png" alt="Fit to Bs to J/psi phi MC" width="50%">

<img src="../fig/task_2_5b.png" alt="Fit to Bs to J/psi phi data" width="50%">

Surely the data and MC trees should be replaced by `bspsiphiData.root` and `bspsiphiMc.root`!

Again, we are ignoring a smaller (and wider) component in the fit, which is $B^0 \to J/\psi K^{*0}(\to K^+\pi^-)$, with mass mis-assignment to the pion as kaon here. But the fit does not look too bad already.

> ## Exercise
>
> Convert the code(s) to work on $B_s \to J/\psi \phi$ decays
>
> > ## Full code
> >
> > * [task_2_5.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_2_5.py)
> {: .solution}
{: .challenge}

{% include links.md %}
