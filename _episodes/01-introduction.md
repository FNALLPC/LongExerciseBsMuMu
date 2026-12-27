---
title: "Introduction"
teaching: 15
exercises: 0
questions:
- 'What is the physics motivation for measuring $$B_s^0 \to \mu^+\mu^-$$?'
- 'What is the overall analysis strategy?'
objectives:
- 'Understand why $$B_s^0 \to \mu^+\mu^-$$ is a sensitive probe of new physics.'
- 'Know the key ingredients of the branching fraction measurement.'
- 'Understand the role of the normalization channel.'
keypoints:
- '$$B_s^0 \to \mu^+\mu^-$$ is a FCNC decay heavily suppressed in the SM — new physics can enhance it.'
- 'The branching fraction is extracted from a simultaneous fit across the 8 categories.'
- '$$B^+ \to J/\psi K^+$$ serves as the normalization channel to cancel many systematic uncertainties.'
---

## Physics motivation

<!-- REVIEW: "Physics motivation", "Analysis strategy" and "Branching fraction formula" come from the earlier draft of this page, not from the Twiki. -->

The decay $$B_s^0 \to \mu^+\mu^-$$ is a Flavour-Changing Neutral
Current (FCNC) process. In the Standard Model it is loop- and helicity-suppressed, giving a
branching fraction of:

$$\mathcal{B}(B_s^0 \to \mu^+\mu^-) \approx 3.66 \times 10^{-9}$$

Many beyond-SM scenarios (SUSY, leptoquarks, extra dimensions) predict significant deviations
from this value, making it one of the most sensitive indirect probes of new physics at the LHC.

## Analysis strategy

The measurement follows the strategy of the CMS Run-2 paper [BPH-21-006](https://cms-results.web.cern.ch/cms-results/public-results/publications/BPH-21-006/index.html):

1. Select $$B_s \to \mu\mu$$ candidates and classify them into **8 categories**, by data-taking era and detector region, with a BDT threshold in each one to reject background.
2. Model the **signal PDF** using a Gaussian + Crystal Ball shape fitted to MC.
3. Model **background PDFs**: combinatorial (Bernstein), peaking (KDE from MC), semileptonic (KDE from MC).
4. Fit the **normalization channel** $$B^+ \to J/\psi K^+$$ in data to extract the observed yield and efficiency.
5. Perform a **simultaneous unbinned maximum likelihood fit** across all 8 categories to extract $$\mathcal{B}(B_s \to \mu\mu)$$.

## Branching fraction formula

The branching fraction is extracted via:

$$
\mathcal{B}(B_s \to \mu\mu) = \frac{N_{B_s}}{N_{B^+}} \cdot \frac{\varepsilon_{B^+}}{\varepsilon_{B_s}} \cdot \frac{f_u}{f_s} \cdot \mathcal{B}(B^+ \to J/\psi K^+) \cdot \mathcal{B}(J/\psi \to \mu^+\mu^-)
$$

where $$f_u/f_s$$ is the ratio of $$B^+$$ to $$B_s^0$$ production fractions.

## Introductory notes

In these pages, the following colour scheme will be used:

*  Commands that you should run will be shown in a box like this, e.g.:

~~~
ls -ltr
~~~
{: .language-bash}

*  Output such as screen printouts will be shown in a box like this, e.g.:

~~~
This is a test
~~~
{: .output}

*  Code snippets to be looked at (e.g, as examples) or edited will be shown in a box like this, e.g.:

~~~
print("This is a test")
~~~
{: .language-python}

In case you are not familiar with RooFit, you can have a look at:

*  The official brief RooFit guide at [RooFit in 20 Minutes](https://root.cern.ch/d/roofit-20-minutes.html).
*  A lot of tutorials for RooFit can be found at [here](https://root.cern.ch/root/html/tutorials/roofit/).

 **Please work on your own code!** It is not necessary to reproduce exactly the same code which is posted here just for reference and debugging purpose. Indeed, many improvements can be introduced, and different programming languages can be used.

## Data and MC samples

In task #1 we provide (very) small sets of data and MC for the normalization and control channels, respectively $$B^+\to J/\psi K^+$$ and $$B_s\to J/\psi \phi$$ events. They can be used in the exercise for reconstructing B meson events.

Starting from task #2, we are going to build several maximum likelihood fitters based on a collection of flat trees, which were reproduced/simplified/compressed from the official BMM4/BMM5 analysis. The files are already copied to the server and available at (at cmslpc):

~~~
eos root://cmseos.fnal.gov ls /store/user/cmsdas/2027/long_exercises/BsToMuMu
~~~
{: .language-bash}

~~~
bdmmMc.root         bmmSoup05.root    bspsiphiData.root  effyield.csv
bdpimumuMcBg.root   bmmSoup10.root    bspsiphiMc.root    miniaod_bspsiphi.root
bdpimunuMcBg.root   bmmSoup15.root    bstohhMcBg.root    miniaod_bupsik.root
bdtohhMcBg.root     bmmSoup20.root    bupimumuMcBg.root  miniaod_run2016b.root
bmmData-blind.root  bskmunuMcBg.root  bupsikData.root    pickevents_2016_2ps_wgt1.root
                    bsmmMc.root       bupsikMc.root
~~~
{: .output}

In the following, a summary of all the files.

The files in standard CMS format (miniAOD or AOD) will be used for task #1 and part of task #7:

| Filename | Process | Comment |
|---|---|---|
| miniaod_bupsik.root | $$B^+ \to J/\psi K^+$$ | 2K $$J/\psi K^+$$ events in miniAOD format |
| miniaod_bspsiphi.root | $$B_s \to J/\psi \phi$$ | 2K $$J/\psi \phi$$ events in miniAOD format |
| miniaod_run2016b.root | "Charmonium" data from 2016B | 10K events in miniAOD format |
| pickevents_2016_2ps_wgt1.root | $$B_s\to\mu^+\mu^-$$ candidates | picked data events in AOD format |

The flat trees will be used from task #2 on:

| Filename | Process | Comment |
|---|---|---|
| bsmmMc.root | $$B_s \to \mu^+\mu^-$$ | Signal MC |
| bdmmMc.root | $$B^0 \to \mu^+\mu^-$$ | Signal/peaking background MC |
| bstohhMcBg.root | $$B_s \to K^+K^-/K^-\pi^+/\pi^+\pi^-$$ | Rare/peaking background MC |
| bdtohhMcBg.root | $$B^0 \to K^+K^-/K^-\pi^+/\pi^+\pi^-$$ | Rare/peaking background MC |
| bskmunuMcBg.root | $$B_s \to K^+\mu^-\nu$$ | Semileptonic background MC |
| bdpimunuMcBg.root | $$B^0 \to \pi^+\mu^-\nu$$ | Semileptonic background MC |
| bdpimumuMcBg.root | $$B^0 \to \pi^0\mu^+\mu^-$$ | Semileptonic background MC |
| bupimumuMcBg.root | $$B^+ \to \pi^+\mu^+\mu^-$$ | Semileptonic background MC |
| bmmSoup05.root | data-like MC soup mixture | $$\mathcal{B}(B_s \to \mu^+\mu^-) = 0.5 \cdot 3.66 \times 10^{-9}$$ |
| bmmSoup10.root | data-like MC soup mixture | $$\mathcal{B}(B_s \to \mu^+\mu^-) = 1.0 \cdot 3.66 \times 10^{-9}$$ |
| bmmSoup15.root | data-like MC soup mixture | $$\mathcal{B}(B_s \to \mu^+\mu^-) = 1.5 \cdot 3.66 \times 10^{-9}$$ |
| bmmSoup20.root | data-like MC soup mixture | $$\mathcal{B}(B_s \to \mu^+\mu^-) = 2.0 \cdot 3.66 \times 10^{-9}$$ |
| bmmData-blind.root | Real data (blind) | $$5.2<M(\mu\mu)<5.45$$ GeV are excluded |
| bmmData.root | Real data (full) | will only be provided before the end of the exercise |
| bupsikData.root | $$B^+ \to J/\psi(\to \mu^+\mu^-) K^+$$ | Normalization channel, data |
| bupsikMc.root | $$B^+ \to J/\psi(\to \mu^+\mu^-) K^+$$ | Normalization channel, MC |
| bspsiphiData.root | $$B_s \to J/\psi(\to \mu^+\mu^-) \phi(\to K^+K^-)$$ | Control channel, data |
| bspsiphiMc.root | $$B_s \to J/\psi(\to \mu^+\mu^-) \phi(\to K^+K^-)$$ | Control channel, MC |

The format of the flat trees is given below:

| Variable | Format | Meaning |
|---|---|---|
| run | uint32_t | run number |
| evt | uint64_t | event number |
| ls | uint32_t | lumi section |
| cate | uint32_t | category index (0-7) |
| wgt | float | event prescale/weight |
| bdt | float | event BDT score |
| pt | float | $$p_T$$ of the candidate [GeV] |
| eta | float | $$\eta$$ of the candidate |
| phi | float | $$\phi$$ of the candidate |
| m | float | invariant mass [GeV] |
| me | float | per-event mass resolution [GeV] |
| t | float | decay time [ps] |
| te | float | per-event decay time resolution [ps] |
| gt | float | true decay time at generator [ps] |

A direct check can be performed like this:

~~~
import ROOT
from common import INPUT_PATH

fin = ROOT.TFile.Open(INPUT_PATH + "bsmmMc.root")
fin.Get("bsmmMc").Scan("*", "", "", 5)
~~~
{: .language-python}

~~~
************************************************************************************************************************************************************************************
*    Row   *   run.run *   evt.evt *     ls.ls * cate.cate *   wgt.wgt *   bdt.bdt *     pt.pt *   eta.eta *   phi.phi *       m.m *     me.me *       t.t *     te.te *     gt.gt *
************************************************************************************************************************************************************************************
*        0 *         1 *  35458896 *      5182 *         1 *         1 * 0.9979488 * 13.765307 * 0.7137690 * 0.0989341 * 5.4061279 * 0.0435446 * 2.5570764 * 0.0923385 * 2.6121985 *
*        1 *         1 *  35459383 *      5182 *         1 *         1 * 0.9977474 * 12.912679 * -1.103692 * 2.9579954 * 5.3832445 * 0.0504641 * 5.0555057 * 0.1244605 * 5.0800714 *
*        2 *         1 *  35459885 *      5182 *         1 *         1 * 0.9970942 * 12.452368 * -1.215893 * 0.1227818 * 5.3627362 * 0.0446646 * 2.7904653 * 0.1141994 * 2.6338570 *
*        3 *         1 *  35460161 *      5182 *         1 *         1 * 0.9992429 * 14.459903 * 0.8303663 * -2.311928 * 5.2686963 * 0.0421808 *  3.856426 * 0.0734309 * 3.8440439 *
*        4 *         1 *  35461440 *      5182 *         1 *         1 * 0.9307835 * 13.047897 * 1.0679357 * 1.7753243 * 5.4436235 * 0.0452461 * 2.3172597 * 0.0922169 * 2.1170656 *
~~~
{: .output}

All of the events are already required to pass through a set of preselections, and passing BDT muon ID (>0.45 for both muon), and with an event BDT score >0.1.

The *category index* is served as channel number and is defined as following:

| Category index | Year/era | Detector region | CM Energy | Lumi |
|---|---|---|---|---|
| 0 | 2016BF | Central($$\eta^f<0.7$$) | 13 TeV | 20.0/fb |
| 1 | 2016BF | Forward($$0.7<\eta^f<1.4$$) | 13 TeV | 20.0/fb |
| 2 | 2016GH | Central($$\eta^f<0.7$$) | 13 TeV | 16.6/fb |
| 3 | 2016GH | Forward($$0.7<\eta^f<1.4$$) | 13 TeV | 16.6/fb |
| 4 | 2017 | Central($$\eta^f<0.7$$) | 13 TeV | 40.2/fb |
| 5 | 2017 | Forward($$0.7<\eta^f<1.4$$) | 13 TeV | 40.2/fb |
| 6 | 2018 | Central($$\eta^f<0.7$$) | 13 TeV | 61.3/fb |
| 7 | 2018 | Forward($$0.7<\eta^f<1.4$$) | 13 TeV | 61.3/fb |

The **Central** or **Forward** regions are defined by the pseudorapidity of the most forward muon of the candidate ($$\eta^f$$).

The efficiencies for some of the processes and the expected yields at the target luminosity after the preselections (including the BDT>0.1 cut and muon ID) are given in the effyield.csv file. The associated systematic uncertainties are also provided. The content of the csv file reads like:

| Category | Eff_bsmmMc | dEff_bsmmMc | ... | N_bsmmMc | dN_bsmmMc | ... |
|---|---|---|---|---|---|---|
| 0 | 0.003209738 | 1.419501e-05 | ... | 13.34416 | 0.5941475 | ... |
| 1 | 0.005369033 | 1.836274e-05 | ... | 24.43867 | 1.086063 | ... |

The **Eff_bsmmMc** is the efficiency times acceptance of the $$B_s \to \mu^+\mu^-$$ decay in each category, and the **dEff_bsmmMc** is the associated systematic uncertainty; likewise **N_bsmmMc** and **dN_bsmmMc** are the expected yield (and its uncertainty) at the target luminosity, based on the standard model predicted branching fraction ($$\mathcal{B}(B_s \to \mu^+\mu^-) = 3.66 \times 10^{-9}$$). Similar information can be found for other processes as well. The efficiencies are only provided for the $$B_s \to \mu^+\mu^-$$, $$B^0 \to \mu^+\mu^-$$, $$B^+ \to J/\psi K^+$$, and $$B_s \to J/\psi \phi$$ decays.

In the following code, the content of the given csv file can be accessed from the `effyield` list given in the [common.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/common.py) file, ie.

~~~
Category       =  0
Eff_bsmmMc     =  1; dEff_bsmmMc     =  2
# ...

N_Categories = 8

effyield = [
    [0, 0.003209738, 1.419501e-05, ...],
    [1, 0.005369033, 1.836274e-05, ...],
    ...]
~~~
{: .language-python}

So one can easily access those information by checking the **effyield** list, e.g. **effyield[4][N_bsmmMc]** will give the expected $$B_s \to \mu^+\mu^-$$ yield at 2017 central region.

> ## Exercise
>
> How do categories help in improving sensitivity? Show that the combined sensitivity is always better or equal to the merged sensitivity. You can take simple example of counting experiment assuming poisson distribution ( i.e. significance =s/sqrt(b) for known b) assuming only statistical errors and no correlated systematic errors.
>
> > ## Solution
> >
> > [Combined_vs_MergedSignificance.pdf](https://twiki.cern.ch/twiki/pub/CMS/SWGuideCMSDataAnalysisSchoolLPC2026LongExBsMuMu/Combined_vs_MergedSignificance.pdf)
> {: .solution}
{: .challenge}

{% include links.md %}
