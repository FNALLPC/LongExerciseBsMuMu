---
title: Setup
---

# Run exercises in cmslpc

Open a terminal/console and connect to cmslpc-el9:

~~~
kinit <YOUR USERNAME>@FNAL.GOV
ssh -XY <YOUR USERNAME>@cmslpc-el9.fnal.gov
~~~
{: .language-bash}

If you haven't done it yet, go to your `nobackup` area (`/uscms_data/d3/<YOUR USERNAME>/`) and create a folder for the CMSDAS exercises. Once you are there you can set up the CMSSW environment and clone our repository:

~~~
cmsrel CMSSW_14_0_7
cd CMSSW_14_0_7/src
cmsenv

git clone -b 2027 https://github.com/FNALLPC/LongExerciseBsMuMu.git
cd LongExerciseBsMuMu
~~~
{: .language-bash}

Each time you log in again, go back to that folder and run `cmsenv`.

# Check that it works

Run the first fit of Task 2. It takes a few seconds and writes the plot `task_2_1.png`:

~~~
python3 task_2_1.py
~~~
{: .language-bash}

# Reading the input files

All of the input root files are in the cmsdas EOS space.  NEVER EVER EVER attempt to access them (`mv`, `cp`, `rm`, etc.), or even list them (`ls`, tab-completing file names) using any path that starts with `/eos/uscms/...`.  Always use the FNAL redirector, and [xrootd wrapper commands](https://www.uscms.org/uscms_at_work/computing/LPC/usingEOSAtLPC.shtml) to manipulate them:

~~~
root://cmseos.fnal.gov//store/user/cmsdas/2027/long_exercises/BsToMuMu/
~~~
{: .output}

In PyROOT, open them with `ROOT.TFile.Open("root://...")`.

{% include links.md %}
