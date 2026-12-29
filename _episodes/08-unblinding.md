---
title: "Task 7: Fit to the unblinded data"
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

Now you should have the full control of the fits and be able to perform the analysis on the unblinded data. ***Get the root file from the facilitator and re-do the final analysis***. Prepare your presentation accordingly!

<!-- REVIEW: snippet written for this page (the Twiki has none). It assumes the unblinded file keeps the name bmmData.root in the same directory. -->

In the fitting code, this means replacing the MC soup with the data file:

~~~
# ...
fin_data = ROOT.TFile.Open(INPUT_PATH + "bmmData.root")
tin      = fin_data.Get("bmmData")
~~~
{: .language-python}

> ## Exercise
>
> Perform the analysis with unblinded data
{: .challenge}

You certainly have spotted that there is a "pickevents" file `pickevents_2016_2ps_wgt1.root`, which contains some of the $B_s\to\mu\mu$ signal-like candidates in AOD format. This is preserved for you to play with event display [WorkBookFireworks](https://twiki.cern.ch/twiki/bin/view/CMSPublic/WorkBookFireworks). Please follow the description on the Fireworks twiki to have your environment prepared. Just load the pickevents file and "see" the events by eyes!

<img src="../fig/task_7_1.png" alt="Event display of a dimuon candidate" width="100%">

Remark: the file `pickevents_2016_2ps_wgt1.root` was produced with CMSSW_8_X, so one may need to use an older version of fireworks, or enable the --no-version-check option.

{% include links.md %}
