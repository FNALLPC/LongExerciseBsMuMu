---
title: "Task 6: Branching fraction extraction"
teaching: 0
exercises: 0
questions:
- 'TODO'
objectives:
- 'TODO'
keypoints:
- 'TODO'
---

<!-- REVIEW: timing, questions, objectives, keypoints to be filled in the header above. -->

We are going to read back the workspace created at the end of task 4 and/or 5, join the PDFs into a `RooSimultaneous` global PDF, and perform a fit eventually.

## Task #6-1: Construct a (minimal) fitter for all categories

The construction starts from a `RooCategory` discrete variable and the main parameter of interest, $B_s\to\mu\mu$ branching fraction. The signal yield can be extracted from the yield/efficiency of the $J/\psi K^+$ normalization channel and the $B_s\to\mu\mu$ efficiency. In the first model we are going to construct, the background yields (except combinatorial), are fixed to their expected values. The shape parameters of the background model are also fixed, except the slope of the linear combinatorial background.

~~~
import ROOT
from common import INPUT_PATH, N_Categories

fin_wspace = ROOT.TFile.Open("wspace.root")
wspace     = fin_wspace.Get("wspace")

m    = wspace.var("m")
nset = ROOT.RooArgSet(m)
cate = ROOT.RooCategory("cate", "")
for idx in range(N_Categories):
    cate.defineType("c%d" % idx, idx)

model = ROOT.RooSimultaneous("model", "", cate)

# Main POI: Bs->mumu branching fraction
BF_bs = ROOT.RooRealVar("BF_bs", "", 3.66E-9, 0., 2E-8)

# BF(B+ -> J/psi K+) = (1.010 +- 0.028) E-3 (PDG)
# BF(J/psi -> mu+mu-) = (5.961 +- 0.033) E-2 (PDG)
BF_bu = ROOT.RooRealVar("BF_bu", "", 1.010E-3 * 5.961E-2)

# fs/fu = 0.252 +- 0.012 (PDG) +- 0.015 (energy/pt dependence)
fs_over_fu = ROOT.RooRealVar("fs_over_fu", "", 0.252)

N_bs_vars = []
pdf_sum   = []
for idx in range(N_Categories):
    Eff_bs = wspace.var("Eff_bs_%d" % idx)
    Eff_bu = wspace.var("Eff_bu_%d" % idx)
    N_bu   = wspace.var("N_bu_%d"   % idx)

    N_bs_i = ROOT.RooFormulaVar("N_bs_%d" % idx, "", "@0*@1*@2*@3/@4/@5",
                                ROOT.RooArgList(BF_bs, N_bu, fs_over_fu, Eff_bs, Eff_bu, BF_bu))
    N_bs_vars.append(N_bs_i)

    N_peak = wspace.var("N_peak_%d" % idx)
    N_semi = wspace.var("N_semi_%d" % idx)
    N_comb = wspace.var("N_comb_%d" % idx)

    pdf_list = ROOT.RooArgList()
    pdf_list.add(wspace.pdf("pdf_bs_%d"   % idx))
    pdf_list.add(wspace.pdf("pdf_peak_%d" % idx))
    pdf_list.add(wspace.pdf("pdf_semi_%d" % idx))
    pdf_list.add(wspace.pdf("pdf_comb_%d" % idx))

    N_list = ROOT.RooArgList()
    N_list.add(N_bs_i)
    N_list.add(N_peak)
    N_list.add(N_semi)
    N_list.add(N_comb)

    pdf_sum_i = ROOT.RooAddPdf("pdf_sum_%d" % idx, "", pdf_list, N_list)
    pdf_sum.append(pdf_sum_i)
    model.addPdf(pdf_sum_i, "c%d" % idx)
~~~
{: .language-python}

In the snapshot of code above, the `model` contains the final global/simultaneous PDF for all categories. There are also two global parameters (currently fixed as constants): the combined branching fraction of the normalization channel $B^+ \to J/\psi K^+ \to \mu^+\mu^- K^+$, which is obtained from PDG; the fragment fraction $f_s/f_u$, which is also from PDG.

Once the model is built, we can read the data and perform the fit! However, in order not to bias ourselves, we should not look at the unblinded data sample during code development! Instead, the MC soup (mixture of MC events) should be the data sample to play with. Here we take the `bmmSoup10.root` file, which is composed by all the background and signal samples according to their expected yield, (the signal branching fraction has been set to the SM predicted value). The file, in fact, contains 20 trees of random MC mixture; hence we just take the first one here to practice. In the next exercise you can try to perform the fit to all these 20 sets (and the sets stored in other files with different assumed branching fractions), and check the distribution of fitted branching fraction and its uncertainty.

~~~
# ...
bdt_min = 0.80
rds_data = ROOT.RooDataSet("rds_data", "", ROOT.RooArgSet(m, cate))

fin_data = ROOT.TFile.Open(INPUT_PATH + "bmmSoup10.root")
tin      = fin_data.Get("bmmSoup10_100")

cate_t = ROOT.std.vector('unsigned int')(1)
m_t    = ROOT.std.vector('float')(1)
bdt_t  = ROOT.std.vector('float')(1)
tin.SetBranchAddress("cate", cate_t.data())
tin.SetBranchAddress("m",    m_t.data())
tin.SetBranchAddress("bdt",  bdt_t.data())

for evt in range(tin.GetEntries()):
    tin.GetEntry(evt)
    if bdt_t[0] <= bdt_min: continue
    cate.setIndex(cate_t[0])
    m.setVal(m_t[0])
    rds_data.add(ROOT.RooArgSet(m, cate))

model.fitTo(rds_data, ROOT.RooFit.Extended(True), ROOT.RooFit.Minos(ROOT.RooArgSet(BF_bs)))
~~~
{: .language-python}

The `RooDataSet` contains two variables, the invariant mass **m** and the category index **cate**. In the code snapshot the BDT threshold is still set to 0.8, and obviously it has to be updated with the optimal threshold found in the previous task. Then the fit to the data should give this:

~~~
BF_bs = 3.43507e-09 +/- 6.04797e-10 (limited)
N_comb_0 = 284.746 +/- 17.6645 (limited)
N_comb_1 = 723.698 +/- 28.0291 (limited)
N_comb_2 = 272.869 +/- 17.5688 (limited)
N_comb_3 = 621.372 +/- 26.2347 (limited)
N_comb_4 = 1427.02 +/- 39.4531 (limited)
N_comb_5 = 3135.28 +/- 58.1831 (limited)
N_comb_6 = 2261.16 +/- 50.3125 (limited)
N_comb_7 = 4931.08 +/- 73.393 (limited)
comb_B1_0 = 0.54492 +/- 0.0542445 (limited)
comb_B1_1 = 0.544113 +/- 0.0329575 (limited)
comb_B1_2 = 0.650952 +/- 0.0520936 (limited)
comb_B1_3 = 0.511673 +/- 0.0366646 (limited)
comb_B1_4 = 0.608016 +/- 0.0227413 (limited)
comb_B1_5 = 0.583095 +/- 0.0155421 (limited)
comb_B1_6 = 0.618508 +/- 0.018647 (limited)
comb_B1_7 = 0.563157 +/- 0.0124397 (limited)
~~~
{: .output}

The fit is performed with 17 free parameters, but the only parameter we would like to measure is **BF_bs**. You can see that the fitted branching fraction agrees with the input value $3.66 \times 10^{-9}$ rather well. Note this is ***NOT*** always the case, since the MC soup samples were generated with Poisson fluctuations, the fitted decay branching fraction can vary! (You may try to fit other soup sets within the same root file, and you should be able to observe this situation.)

Then obviously we shall try to produce a projection plot for the fit by overlapping the fitted curves on top of data events. This might be tricky, but the following piece of code should be able to do it properly:

~~~
# ...
canvas = ROOT.TCanvas("canvas", "", 1200, 600)
canvas.Divide(4, 2)

frames = []
for idx in range(N_Categories):
    pad = canvas.cd(idx + 1)
    pad.SetMargin(0.15, 0.06, 0.13, 0.07)

    frame_i = m.frame(ROOT.RooFit.Title(" "), ROOT.RooFit.Bins(25))
    frames.append(frame_i)
    rds_data.plotOn(frame_i, ROOT.RooFit.Cut("cate==%d" % idx), ROOT.RooFit.MarkerSize(0.8))

    norm = pdf_sum[idx].expectedEvents(nset)
    pdf_sum[idx].plotOn(frame_i, ROOT.RooFit.Normalization(norm, ROOT.RooAbsReal.NumEvent), ROOT.RooFit.LineWidth(3))
    pdf_sum[idx].plotOn(frame_i, ROOT.RooFit.Normalization(norm, ROOT.RooAbsReal.NumEvent),
                        ROOT.RooFit.Components(ROOT.RooArgSet(wspace.pdf("pdf_bs_%d"   % idx))),
                        ROOT.RooFit.DrawOption("F"), ROOT.RooFit.FillColor(ROOT.kRed),       ROOT.RooFit.FillStyle(3365))
    pdf_sum[idx].plotOn(frame_i, ROOT.RooFit.Normalization(norm, ROOT.RooAbsReal.NumEvent),
                        ROOT.RooFit.Components(ROOT.RooArgSet(wspace.pdf("pdf_peak_%d" % idx))),
                        ROOT.RooFit.DrawOption("F"), ROOT.RooFit.FillColor(ROOT.kViolet - 4), ROOT.RooFit.FillStyle(3344))
    pdf_sum[idx].plotOn(frame_i, ROOT.RooFit.Normalization(norm, ROOT.RooAbsReal.NumEvent),
                        ROOT.RooFit.Components(ROOT.RooArgSet(wspace.pdf("pdf_semi_%d" % idx))),
                        ROOT.RooFit.DrawOption("L"), ROOT.RooFit.LineColor(ROOT.kGreen - 3),  ROOT.RooFit.LineStyle(2))
    frame_i.Draw()
~~~
{: .language-python}

With some simple decoration one may reach such a projection plot containing 8 subplot for events from each category as shown below. The red shaded area represents the signal components. You may find the signal-to-noise ratio is not very high, and this is totally expected since here a rather relaxed BDT threshold of 0.8 is used.

<img src="../fig/task_6_1.png" alt="Fit projections in the eight categories" width="100%">

> ## Plots with updated BDT cut
>
> <img src="../fig/task_6_1_bdt.png" alt="Fit projections with an updated BDT cut" width="100%">
{: .solution}

> ## Exercise
>
> Build the full maximum likelihood fitter as introduced above (with the BDT thresholds obtained in the previous task)
>
> > ## Full code
> >
> > * [task_6_1.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_6_1.py)
> {: .solution}
{: .challenge}

> ## Exercise
>
> Perform the fits to different sets of MC soup within the same or different root file
{: .challenge}

Please perform the fits to all 20 sets in each MC soup file, and summarize the results in the table below:

| MC soup file | Input BF_bs | Average fitted BF_bs | Average positive error | Average negative error |
|---|---|---|---|---|
| bmmSoup05.root | $0.5 \cdot 3.66 \times 10^{-9}$ | x.xx | y.yy | z.zz |
| bmmSoup10.root | $1.0 \cdot 3.66 \times 10^{-9}$ | ... | ... | ... |
| bmmSoup15.root | $1.5 \cdot 3.66 \times 10^{-9}$ | ... | ... | ... |
| bmmSoup20.root | $2.0 \cdot 3.66 \times 10^{-9}$ | ... | ... | ... |

## Task #6-2: Standard check: profiled likelihood scan

Profiled Likelihood scan (and verification of the observed significance) is a very common practice people introduced as a post-data-fit check. The key idea is to calculate the log-likelihood values as a function of the main parameter of interest (here it is the branching fraction of $B_s\to\mu\mu$, **BF_bs**). The proper way is to fix BF_bs to the target value, repeat the fit (a.k.a. "profiling"), and calculate the resulting difference of the log-likelihood value w.r.t. the minimum point. The following piece of code is doing exactly the task described above:

~~~
# ...
res_best = model.fitTo(rds_data, ROOT.RooFit.Extended(True), ROOT.RooFit.Save(True),
                       ROOT.RooFit.Minos(ROOT.RooArgSet(BF_bs)))
nll = model.createNLL(rds_data, ROOT.RooFit.Extended(True))

frame = ROOT.TH1D("frame", "", 101, -0.5E-10, 100.5E-10)
for bin_i in range(1, frame.GetNbinsX() + 1):
    BF_bs.setVal(frame.GetBinCenter(bin_i))
    BF_bs.setConstant(True)
    model.fitTo(rds_data, ROOT.RooFit.Extended(True))
    frame.SetBinContent(bin_i, (nll.getVal() - res_best.minNll()) * 2.)

canvas = ROOT.TCanvas("canvas", "", 600, 600)
frame.Draw("c")
~~~
{: .language-python}

Note we have to multiply the log likelihood values by two to match the usual definition of Gaussians. The cross points between the likelihood curve and horizontal line of y=1 represents the $\pm1\sigma$ uncertainties, and should be consistent with the values reported by the MINOS call from the fit. Again, with some decoration a plot similar to the one below can be obtained:

<img src="../fig/task_6_2.png" alt="Profiled likelihood scan" width="50%">

> ## Exercise
>
> Perform the profiled likelihood scan (with the fitter adopting the optimal BDT thresholds)
>
> > ## Full code
> >
> > * [task_6_2.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_6_2.py)
> {: .solution}
{: .challenge}

Another information that can be extracted is the ***significance***, which can be calculated by the difference between the log-likelihood value at the best-fit (`res_best.minNll()` in the code snapshot) and the value at the null hypothesis (ie. zero branching fraction, BF_bs = 0). Since the first bin of the histogram contains the log-likelihood difference at zero branching fraction already, the significance value can be evaluated as

~~~
print("Observed significance: %g sigma." % math.sqrt(frame.GetBinContent(1)))
~~~
{: .language-python}

One can see this on the shell print out (if the BDT threshold still sets to 0.8 for all categories):

~~~
Observed significance: 5.93132 sigma.
~~~
{: .output}

## Task #6-3: Standard check: statistical tests with toy MC

It is essential to understand the properties of the fitting model, and some of them can be checked together with toy MC tests:
*  if the model (and fitter implementation) is unbiased;
*  if the uncertainties reported by Minuit are consistent with the expected statistical fluctuation;
*  if the observed significance is consistent with the expected values from the model.

The study can be performed first by generating toy MC samples based on the PDF model, and then fitting the samples to extract the mean and uncertainties for the parameter of interests. Repeating the generating-fitting procedure allows to study the statistical effects. The following code snapshot demonstrates how to perform such a study. The model construction from task #6-1 has been re-introduced again as a separated function `do_gen_and_fit()`. Instead of loading the data from the MC soup, we generate the events using a RooFit routine.

~~~
def do_gen_and_fit():
    bdt_min = 0.8

    fin_wspace = ROOT.TFile.Open("wspace.root")
    wspace     = fin_wspace.Get("wspace")
    # ... build the model as in task #6-1 ...

    rds_toy = model.generate(ROOT.RooArgSet(m, cate), ROOT.RooFit.Extended(True))

    res_best = model.fitTo(rds_toy, ROOT.RooFit.Save(True), ROOT.RooFit.Extended(True),
                           ROOT.RooFit.Minos(ROOT.RooArgSet(BF_bs)))

    res = [0.] * 5
    res[0] = BF_bs.getVal()
    res[1] = BF_bs.getError()
    res[2] = BF_bs.getErrorHi()
    res[3] = BF_bs.getErrorLo()

    BF_bs.setConstant(True)
    BF_bs.setVal(0.)
    res_null = model.fitTo(rds_toy, ROOT.RooFit.Save(True), ROOT.RooFit.Extended(True))

    res[4] = math.sqrt((res_null.minNll() - res_best.minNll()) * 2.)

    return res
~~~
{: .language-python}

The list returned by the function stores the result of the toy test: `res[0]-[3]` are used to store the fitted values and uncertainties from Minuit; `res[4]` keeps the estimated significance value. Then one can repeat the study with a simple loop calling the `do_gen_and_fit()` function multiple times.

~~~
# ...
h_mean   = ROOT.TH1D("h_mean",   "", 50, 0.,   1E-8)
h_error  = ROOT.TH1D("h_error",  "", 50, 0.,   2E-9)
h_signif = ROOT.TH1D("h_signif", "", 50, 0.,   10.)
h_pull   = ROOT.TH1D("h_pull",   "", 50, -5.,  5.)

for iteration in range(100):
    print("iteration:", iteration)
    res = do_gen_and_fit()

    h_mean.Fill(res[0])
    h_error.Fill(res[1])
    h_signif.Fill(res[4])

    pull = res[0] - 3.66E-9
    if pull > 0.:
        pull /= abs(res[3])
    if pull < 0.:
        pull /= abs(res[2])
    if abs(res[3]) > 0. and abs(res[2]) > 0.:
        h_pull.Fill(pull)

canvas = ROOT.TCanvas("canvas", "", 800, 800)
canvas.Divide(2, 2)
canvas.cd(1)
h_mean.Draw()
canvas.cd(2)
h_error.Draw()
canvas.cd(3)
h_signif.Draw()
canvas.cd(4)
h_pull.Fit("gaus", "L")
~~~
{: .language-python}

An example of the resulting plot is shown below, with 1000 repeated toy tests (instead of 100).

<img src="../fig/task_6_3.png" alt="Results of 1000 toys" width="100%">

The results from the fit to the first MC soup set are consistent with the expected values from the toy samples (including the observed mean, uncertainties, and significance). The fit to the pull distribution shows a very good consistency with a standard Gaussian, which means the uncertainties reported from Minuit agree with the expected statistical fluctuation.

> ## Exercise
>
> Carry out the studies with toy MC samples described above (Remark: better to delete those allocated objects before the end of the `do_gen_and_fit()` function!)
>
> > ## Full code
> >
> > * [task_6_3.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_6_3.py)
> {: .solution}
{: .challenge}

## Task #6-4: Systematic uncertainties as constrained nuisances

In the PDF model constructed above, many of the parameters (including the yields of peaking/semileptonic background, the branching fraction and yields for the normalization channel, signal efficiencies...) are actually fixed in the fit. It is not wrong, but such an arrangement needs some studies for ***systematic uncertainties***. A classical way is to repeat the fit after changing one of those parameters, and take the residual difference at the POI ($B_s\to\mu\mu$ branching fraction here) as an estimate of the uncertainty associated with the target parameter (or nuisance).

One can incorporate all of these systematic effects into the fitter directly with ***constrained nuisances***. Technically this can be carried out by adding an additional constrained PDF into the likelihood function for each nuisance parameter. Those nuisance parameters can be profiled all together. This means we are going to change the model slightly, as illustrated below.

<img src="../fig/model_components_2.png" alt="Components of the fit model with constrained nuisances" width="100%">

In each category the yields of peaking and semileptonic components will be constrained by log-normal distributions, since these yields are relatively small and the non-negative feature of log-normal distribution may work better. The yield of the normalization channel is large enough, hence a Gaussian constraint will be introduced. The efficiencies for signal and normalization modes are tricky, since some of the systematics (as given by the effyield table) do in fact cancel out. Here we will simplify this by including only the uncertainty on the signal efficiency, while keeping the efficiency for normalization fixed. There are two global parameters, the branching fraction of normalization and the hadronization fraction, $f_s/f_u$. These two parameters are external and will be constrained by Gaussians as well. (Remark: in the BMM4 analysis we have decided to keep $f_s/f_u$ uncertainty as an additional/external uncertainty, instead of a constrained nuisance).

By introducing all these constrained nuisances into the fit, the uncertainties reported by Minuit will reflect the total uncertainties including both statistical and systematic. Surely the nuisance parameters mentioned above are not a complete set of systematics, since one should still consider the uncertainties in the model (line shape) itself, but it would be a good demonstration of how to implement these uncertainties by ourselves.

Nevertheless, one can mostly recycle the code for model-building (from task #4-5), and add the following two helper functions to prepare the constrained PDFs:

~~~
def build_gaussian_constraint(wspace, varname, mean, sigma):
    vmin = mean - sigma * 6.
    vmax = mean + sigma * 6.
    if vmin < 0.:
        vmin = 0.

    var       = ROOT.RooRealVar(varname,            "", mean, vmin, vmax)
    var_mean  = ROOT.RooRealVar(varname + "_mean",  "", mean)
    var_sigma = ROOT.RooRealVar(varname + "_sigma", "", sigma)
    gau       = ROOT.RooGaussian(varname + "_gau",  "", var, var_mean, var_sigma)
    wspace.Import(gau)

def build_lognormal_constraint(wspace, varname, mean, sigma):
    vmin = mean - sigma * 6.
    vmax = mean + sigma * 6.
    if vmin < 0.:
        vmin = 0.

    var       = ROOT.RooRealVar(varname,            "", mean, vmin, vmax)
    var_mean  = ROOT.RooRealVar(varname + "_mean",  "", mean)
    var_kappa = ROOT.RooRealVar(varname + "_kappa", "", 1. + sigma / mean)
    lnn       = ROOT.RooLognormal(varname + "_lnn", "", var, var_mean, var_kappa)
    wspace.Import(lnn)
~~~
{: .language-python}

These two functions add the corresponding variable to the workspace, plus a Gaussian or log-normal PDF to be used in the constrained fit. Note the log-normal distribution takes "kappa" (=1+sigma/mean) instead of regular "sigma" in the construction. The other modifications are at the end of each model building routine -- instead of creating a fixed RooFit variable, we add the floated variable and PDF together.

~~~
def build_pdf_peak(wspace, cate, bdt_min):
    # ...
    wspace.Import(pdf)
    build_lognormal_constraint(wspace, "N_peak_%d" % cate, sum_weight, sum_weight_err)

def build_pdf_semi(wspace, cate, bdt_min):
    # ...
    wspace.Import(pdf)
    build_lognormal_constraint(wspace, "N_semi_%d" % cate, sum_weight, sum_weight_err)

def build_pdf_bs(wspace, cate, bdt_min):
    # ...
    wspace.Import(pdf)
    build_gaussian_constraint(wspace, "Eff_bs_%d" % cate, eff, eff_error)

def fit_bupsik(wspace, cate, bdt_min):
    # ...
    build_gaussian_constraint(wspace, "N_bu_%d" % cate, n_sig.getVal(), n_sig.getError())
    wspace.Import(ROOT.RooRealVar("Eff_bu_%d" % cate, "", eff))
~~~
{: .language-python}

Before the end of the main code, one can also add the two global parameters as following:

~~~
# ...
# BF(B+ -> J/psi K+) = (1.010 +- 0.028) E-3 (PDG)
# BF(J/psi -> mu+mu-) = (5.961 +- 0.033) E-2 (PDG)
# Total uncertainty is 2.8%
build_gaussian_constraint(wspace, "BF_bu", 1.010E-3 * 5.961E-2, 1.010E-3 * 5.961E-2 * 0.028)

# fs/fu = 0.252 +- 0.012 (PDG) +- 0.015 (energy/pt dependence)
build_gaussian_constraint(wspace, "fs_over_fu", 0.252, math.sqrt(0.012**2 + 0.015**2))

wspace.writeToFile("wspace_constr.root")
~~~
{: .language-python}

Total uncertainty on the $B^+\to J/\psi K^+ \to \mu^+\mu^-K^+$ is around 2.8%, and the total uncertainty on the $f_s/f_u$ includes the uncertainty from PDG ($\pm$0.012) and possible $p_T$ and energy dependence ($\pm$0.015). The rest of the code can be preserved.

The resulting workspace should have the complete list of constrained PDF as shown here:

~~~
RooGaussian::Eff_bs_0_gau[ x=Eff_bs_0 mean=Eff_bs_0_mean sigma=Eff_bs_0_sigma ] = 1
......
RooGaussian::Eff_bs_7_gau[ x=Eff_bs_7 mean=Eff_bs_7_mean sigma=Eff_bs_7_sigma ] = 1
RooGaussian::N_bu_0_gau[ x=N_bu_0 mean=N_bu_0_mean sigma=N_bu_0_sigma ] = 1
......
RooGaussian::N_bu_7_gau[ x=N_bu_7 mean=N_bu_7_mean sigma=N_bu_7_sigma ] = 1
RooLognormal::N_peak_0_lnn[ x=N_peak_0 m0=N_peak_0_mean k=N_peak_0_kappa ] = 2.02782
......
RooLognormal::N_peak_7_lnn[ x=N_peak_7 m0=N_peak_7_mean k=N_peak_7_kappa ] = 1.1453
......
RooLognormal::N_semi_7_lnn[ x=N_semi_7 m0=N_semi_7_mean k=N_semi_7_kappa ] = 0.110549
~~~
{: .output}

> ## Exercise
>
> Update the code for individual PDF construction as introduced above
>
> > ## Full code
> >
> > * [task_6_4.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_6_4.py)
> {: .solution}
{: .challenge}

The PDF construction in the main fitter code should be updated as well. Here are the updated version:

~~~
# ...
fin_wspace = ROOT.TFile.Open("wspace_constr.root")
wspace     = fin_wspace.Get("wspace")
# ...
model = ROOT.RooSimultaneous("model", "", cate)

# Main POI: Bs->mumu branching fraction
BF_bs = ROOT.RooRealVar("BF_bs", "", 3.66E-9, 0., 1E-8)

# BF(B+ -> J/psi K+) = (1.010 +- 0.028) E-3 (PDG)
# BF(J/psi -> mu+mu-) = (5.961 +- 0.033) E-2 (PDG)
BF_bu = wspace.var("BF_bu")

# fs/fu = 0.252 +- 0.012 (PDG) +- 0.015 (energy/pt dependence)
fs_over_fu = wspace.var("fs_over_fu")

N_bs_vars = []
pdf_sum   = []
pdf_prod  = []
for idx in range(N_Categories):
    Eff_bs = wspace.var("Eff_bs_%d" % idx)
    Eff_bu = wspace.var("Eff_bu_%d" % idx)
    N_bu   = wspace.var("N_bu_%d"   % idx)

    N_bs_i = ROOT.RooFormulaVar("N_bs_%d" % idx, "", "@0*@1*@2*@3/@4/@5",
                                ROOT.RooArgList(BF_bs, N_bu, fs_over_fu, Eff_bs, Eff_bu, BF_bu))
    N_bs_vars.append(N_bs_i)

    N_peak = wspace.var("N_peak_%d" % idx)
    N_semi = wspace.var("N_semi_%d" % idx)
    N_comb = wspace.var("N_comb_%d" % idx)

    pdf_list = ROOT.RooArgList()
    pdf_list.add(wspace.pdf("pdf_bs_%d"   % idx))
    pdf_list.add(wspace.pdf("pdf_peak_%d" % idx))
    pdf_list.add(wspace.pdf("pdf_semi_%d" % idx))
    pdf_list.add(wspace.pdf("pdf_comb_%d" % idx))

    N_list = ROOT.RooArgList()
    N_list.add(N_bs_i)
    N_list.add(N_peak)
    N_list.add(N_semi)
    N_list.add(N_comb)

    pdf_sum_i = ROOT.RooAddPdf("pdf_sum_%d" % idx, "", pdf_list, N_list)
    pdf_sum.append(pdf_sum_i)

    prod_list = ROOT.RooArgList()
    prod_list.add(pdf_sum_i)
    prod_list.add(wspace.pdf("Eff_bs_%d_gau"  % idx))
    prod_list.add(wspace.pdf("N_bu_%d_gau"    % idx))
    prod_list.add(wspace.pdf("N_peak_%d_lnn"  % idx))
    prod_list.add(wspace.pdf("N_semi_%d_lnn"  % idx))
    pdf_prod_i = ROOT.RooProdPdf("pdf_prod_%d" % idx, "", prod_list)
    pdf_prod.append(pdf_prod_i)

    model.addPdf(pdf_prod_i, "c%d" % idx)
~~~
{: .language-python}

There are two ways to join the constrained PDFs: one can implement them as product PDF (multiply all of the constrained PDF together) as shown above, or include them as `ExternalConstraints()` at the `fitTo()` call:

~~~
# ...
model.fitTo(rds_data, ROOT.RooFit.Extended(True), ROOT.RooFit.Minos(ROOT.RooArgSet(BF_bs)),
            ROOT.RooFit.ExternalConstraints(ROOT.RooArgSet(wspace.pdf("BF_bu_gau"),
                                                           wspace.pdf("fs_over_fu_gau"))))
~~~
{: .language-python}

It is recommended to add the global constrained PDFs to `ExternalConstraints()`, and implement the per-category constraints as product of PDFs (good for RooFit internal treatment). Again, the rest of the code can stay the same as before.

The fit is now performed with much more free parameters, although most of them are constrained by the newly added PDFs:

~~~
BF_bs = 3.43582e-09 +/- 6.75914e-10 (limited)
BF_bu = 6.01933e-05 +/- 1.6792e-06 (limited)
Eff_bs_0 = 0.0026191 +/- 1.1531e-05 (limited)
......
Eff_bs_7 = 0.00636425 +/- 1.01008e-05 (limited)
N_bu_0 = 266197 +/- 795.437 (limited)
......
N_bu_7 = 1.88409e+06 +/- 5452.67 (limited)
N_comb_0 = 285.628 +/- 17.8448 (limited)
......
N_comb_7 = 4909.23 +/- 79.5811 (limited)
N_peak_0 = 1.76475 +/- 0.29323 (limited)
......
N_peak_7 = 16.1091 +/- 2.94577 (limited)
N_semi_0 = 15.5207 +/- 2.74961 (limited)
......
N_semi_7 = 183.661 +/- 29.5044 (limited)
comb_B1_0 = 0.548251 +/- 0.0547477 (limited)
......
comb_B1_7 = 0.558532 +/- 0.014007 (limited)
fs_over_fu = 0.251926 +/- 0.0192898 (limited)
~~~
{: .output}

You should be able to observe that the uncertainties reported for **BF_bs** are significantly larger than the uncertainties reported earlier (task #6-1), which shows the effect of the inclusion of systematic uncertainties. The fit projections are very similar since most of the parameters are taking similar values as before (again, the projection and fit here are with a BDT threshold of 0.8, your result could show something different!):

<img src="../fig/task_6_5.png" alt="Fit projections with constrained nuisances" width="100%">

> ## Exercise
>
> Update the main fitter code as introduced above, verify the updated uncertainties reported by Minuit
>
> > ## Full code
> >
> > * [task_6_5.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_6_5.py)
> {: .solution}
{: .challenge}

> ## Exercise
>
> Perform the profiled likelihood scan for the fitter with constrained nuisances
{: .challenge}

> ## Exercise
>
> Carry out the toy MC studies for the fitter with constrained nuisances
{: .challenge}

In fact in the case of constrained nuisance, the toy studies have to be performed with care:
*  the constrained nuisance parameters have to be randomized for each sample (ie. those constrained parameter N_bu, N_peak, N_semi, ...)
*  Or one has to randomize the constraints (ie. those parameters for constrained PDF, N_bu_mean, N_peak_mean, N_semi_mean...)

The latter method is usually considered as a frequentist treatment since the constrained PDF parameters can be considered as a complementary dataset. This is usually introduced for a post-fit model to data. If the randomisation is not performed properly, the pull distribution will not agree with a standard Gaussian.

{% include links.md %}
