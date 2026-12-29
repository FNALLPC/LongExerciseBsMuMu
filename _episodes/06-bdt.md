---
title: "Task 5: Optimize BDT thresholds"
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

Up to now we were always using a tentative BDT threshold of 0.8. This is definitely not optimal, and in particular, the threshold potentially can be different for every category due to different detector responses and condition of data taking. It is therefore necessary to optimize the cut on the BDT, for example by choosing the BDT value which maximises the signal significance.

In the following exercise we are going to provide small pieces of code to calculate the expected signal and combinatorial background yields in the signal region (5.2<m<5.45), and evaluate the counting significance according to the formula:

$Z = \sqrt{2[(n_s+n_b)\ln(1+{n_s \over n_b})-n_s]}$

~~~
import ROOT
import math
from common import INPUT_PATH, effyield, N_bsmmMc

cate    = 0
bdt_min = 0.8

# expected signal yield, from MC
fin = ROOT.TFile.Open(INPUT_PATH + "bsmmMc.root")
tin = fin.Get("bsmmMc")
weight = effyield[cate][N_bsmmMc] / float(tin.GetEntries("cate==%d" % cate))
ns = tin.GetEntries("cate==%d && bdt>%g" % (cate, bdt_min)) * weight
fin.Close()

# expected combinatorial background yield, from the upper mass sideband
fin = ROOT.TFile.Open(INPUT_PATH + "bmmData-blind.root")
tin = fin.Get("bmmData")
weight = 0.25 / 0.45  # scale from 5.45-5.90 to 5.20-5.45, assuming a uniform mass dist.
nb = tin.GetEntries("cate==%d && bdt>%g && m>=5.45" % (cate, bdt_min)) * weight
fin.Close()

print("Category:", cate)
if ns > 0. and nb > 0.:
    Z = math.sqrt(2. * ((ns + nb) * math.log(1. + ns / nb) - ns))
    print("bdt_min: %g, ns: %g, nb: %g, Z: %g" % (bdt_min, ns, nb, Z))
~~~
{: .language-python}

> ## Exercise
>
> Find the optimal BDT threshold for each category
>
> > ## Full code
> >
> > * [task_5_1.py](https://github.com/FNALLPC/LongExerciseBsMuMu/blob/2027/task_5_1.py)
> >
> > ~~~
> > Category | Best BDT threshold |     Ns |      Nb | Significance
> >        0 |              0.948 |   8.48 |   13.89 |         2.09
> >        1 |              0.970 |  13.31 |   13.89 |         3.15
> >        2 |              0.924 |  10.85 |   13.89 |         2.62
> >        3 |              0.966 |  14.45 |   14.44 |         3.34
> >        4 |              0.984 |  29.06 |   18.89 |         5.59
> >        5 |              0.994 |  32.07 |   13.89 |         6.77
> >        6 |              0.988 |  41.62 |   15.00 |         8.20
> >        7 |              0.994 |  48.42 |   18.33 |         8.70
> > Combined significance: 15.88
> > With bdt > 0.80 everywhere: 1.36 1.61 1.83 1.74 2.37 2.20 3.05 2.78, combined 6.18
> > ~~~
> > {: .output}
> >
> > <img src="../fig/task_5_1.png" alt="Counting significance versus BDT threshold in the eight categories" width="100%">
> {: .solution}
{: .challenge}

Evaluate the counting significance for different BDT thresholds (from 0.10 up to 1.00) for each category. Record the optimal selection in the following table. You can also consider to add the estimation for ***other background sources*** to the code above; or consider to have a ***non-uniform model*** in the estimation of combinatorial background.

| Category index | Best BDT threshold | Ns | Nb | Significance |
|---|---|---|---|---|
| 0 | x.xx | y.yy | z.zz | s.ss |
| 1 | ... | ... | ... | ... |
| 2 | ... | ... | ... | ... |
| 3 | ... | ... | ... | ... |
| 4 | ... | ... | ... | ... |
| 5 | ... | ... | ... | ... |
| 6 | ... | ... | ... | ... |
| 7 | ... | ... | ... | ... |

> ## Exercise
>
> Implement the optimal BDT threshold in the model building
{: .challenge}

Insert the optimal BDT threshold for each category back to the code produced for task #4-5, and create the updated PDF models for each component.

{% include links.md %}
