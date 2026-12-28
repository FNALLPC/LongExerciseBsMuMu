---
title: "Task 1: Reconstruction of B mesons"
---

<!-- REVIEW: timing, questions, objectives, keypoints to be filled in the header above. -->

Our very first task is to play with one of the standard tools to reconstruct B mesons (note: not the actual analyzer for BMM4, which is far too complicated for the purpose of CMSDAS unfortunately!). In this page we will just provide the exact commands to run on a small set of MC and data events, and explain what you will obtain in the output files. For more information it is recommended to go through this [BPHReco_V2](https://twiki.cern.ch/twiki/bin/view/CMS/BPHReco_V2) twiki page. The 3 miniAOD files listed on the [Introduction]({{ page.root }}/01-introduction/index.html) page are going to be used in this task.

First, access **cmslpc** and set up the environment as described on the [Setup][lesson-setup] page. Then get and compile the tool in the same CMSSW area:

~~~
cd <path to>/CMSSW_14_0_7/src
cmsenv
git clone https://github.com/ronchese/BPHAnalysis
cd BPHAnalysis
git checkout V06-00-18
cd ../
scram b
~~~
{: .language-bash}

Now you can browse around and compare the code with the documentation, etc. Then we can use the example analyzer provided by the tool to process some $$J/\psi K^+$$ and/or $$J/\psi \phi$$ MC events. Here are the exact commands:

~~~
cd BPHAnalysis/RecoDecay/test
emacs -nw cfg_mini.py   # or any other editor you like
~~~
{: .language-bash}

Let's change the following settings: first, run on more events instead of just 1K:

~~~
process = cms.Process("bphAnalysis")

process.maxEvents = cms.untracked.PSet( input = cms.untracked.int32(-1) )
#process.maxEvents = cms.untracked.PSet( input = cms.untracked.int32(1000) )

process.load("Configuration.Geometry.GeometryRecoDB_cff")
~~~
{: .language-python}

Second, set the input file:

~~~
process.source = cms.Source("PoolSource",fileNames = cms.untracked.vstring(
    'root://cmseos.fnal.gov//store/user/cmsdas/2027/long_exercises/BsToMuMu/miniaod_bupsik.root'
))
~~~
{: .language-python}

Then one can just process the sample with the cmsRun command:

~~~
cmsRun cfg_mini.py
~~~
{: .language-bash}

You may see lots of "BPHDecayVertex::tTracks: no track for reco::(PF)Candidate" messages but it is fine (not an error). The outputs are stored in two files, the text file `dump_mini.txt` (dump of the reconstruction information) and a root file `hist_mini.root`, containing some predefined histograms. The beginning of the `dump_mini.txt` reads like this

~~~
TestBPHRecoDecay::beginJob
--------- event 1 / 352464209 ---------
1160 pcCands found
4 muons found
build and dump JPsi
0 JPsi cand found
build and dump Phi
22 Phi cand found
****** Phi   cand mass: 1.03452 momentum -1.64548 1.23153 8.91898
****** Phi constr mass: 1.04879 momentum -1.6471 1.23816 8.99651
****** Phi vertex: 0 1 - 1521.3 1 0 - 1.38869 -0.876096 -4.29726
daughter 0 KNeg - momentum: -0.954123 0.526696 4.5247 - at vertex: -0.944963 0.542958 4.5247
daughter 1 KPos + momentum: -0.691362 0.704833 4.39428 - at vertex: -0.704663 0.691535 4.39428
   kin fit vertex: 1.3887 -0.876097 -4.29726
daughter 0 refitted: -0.641582 0.604058 4.48505
daughter 1 refitted: -1.00552 0.634103 4.51146
****** Phi   cand mass: 1.03919 momentum -3.65517 1.11109 7.99432
****** Phi constr mass: 2.16498 momentum -26.3609 7.24158 52.5885
......
~~~
{: .output}

In the root file you may find rather nice reconstructed $J/\psi$ and $B^+$ mass distributions, e.g.

<img src="../fig/MassJpsi.png" alt="Reconstructed J/psi mass" width="50%">

<img src="../fig/MCSTBu.png" alt="B+ mass with the J/psi mass constraint" width="50%">

Note there are two different versions of $$B^+$$ invariant mass distributions: one is called "massBu", which is the raw reconstructed mass, while "mcstBu" is the reconstructed mass after a constraint of $$J/\psi$$ mass to its known value is applied. Surely the "mcstBu" shows a much narrower distribution since the energy loss is "corrected" by the mass constraint.

> ## Exercise
>
> Try the example job as above, change the input file from $J/\psi K^+$ MC to the $J/\psi \phi$ MC, or even the data file; see what can be obtained
{: .challenge}

Note: for running on real data, the global tag should be changed from `auto:run2_mc` to `auto:run2_data` accordingly:

~~~
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:run2_data', '')
~~~
{: .language-python}

If you try to process some of the data events (it will take a while since the whole file contains 10K events, one can just run the first 2K to check a little bit), the output histograms will not show clear peaks as for the MC samples, due to the large combinatorial background. (Yes, one has to be aware the "dirty" environment of the proton collisions!) Let's try to tighten the selection cuts before filling the histograms.

Please try to implement the following modifications to the code `BPHAnalysis/RecoDecay/test/stubs/TestBPHRecoDecay.cc`:

~~~
......
    KaonChargeSelect tkPos( +1 );
    KaonChargeSelect tkNeg( -1 );
    KaonPtSelect tkPt( 1.0 ); // change from 0.7 GeV to 1.0 GeV for the pt threshold of the kaons
    string kPos = "KPos";
    string kNeg = "KNeg";
......
    bBs.filter( "JPsi", mJPsi );
    bBs.filter(  "Phi",  mPhi );
    Chi2Select chi2Bs( 0.10 ); // change the Bs vertex probability threshold from 2% to 10%
    bBs.filter( chi2Bs );
......
    bBu.filter( "JPsi", mJPsi );
    bBu.filter( "Kaon", tkPt );
    bBu.filter( "Kaon", knv );
    Chi2Select chi2Bu( 0.10 ); // change the B+ threshold as well
    bBu.filter( chi2Bu );
......
~~~
{: .language-cpp}

In fact just raising the cut threshold may not enough, let's "hack" the class for vertex probability selection (`Chi2Select` class) and add an additional cut to require the candidates to be displaced:

~~~
......
    virtual bool accept( const BPHDecayVertex& cand ) const {
      const reco::Vertex& v = cand.vertex();
      if ( v.isFake() ) return false;
      if ( !v.isValid() ) return false;
      if ( sqrt(v.x()*v.x()+v.y()*v.y())<0.15 ) return false; // add a cut on transverse flight distance > 0.15 cm
      return ( TMath::Prob( v.chi2(), lround( v.ndof() ) ) > mProb );
    }
......
~~~
{: .language-cpp}

Now one can compile and run it again:

~~~
scram b
cmsRun cfg_mini.py
~~~
{: .language-bash}

After processing 10K data events (all events in `miniaod_run2016b.root`), a "hint" of B hadron mass peak can be observed:

<img src="../fig/task_1_data_hint.png" alt="Hint of a B hadron mass peak in data" width="50%">

> ## Exercise
>
> Practice the modification to the code mentioned above and verify the same "hint"
{: .challenge}

> ## Exercise
>
> Look few more data files (Charmonium PD and miniAOD format) on [DAS](https://cmsweb.cern.ch/das/) database and process them
{: .challenge}

The $B^+ \to J/\psi K^+$ events are easy to see due to its clear signature (narrow $J/\psi$ peak, displaced vertex due to long-lived B mesons, and a relatively large branching fraction of 0.1%). This will not be the case for our target $B_s \to \mu^+\mu^-$, since the decay branching fraction is as small as $10^{-9}$. In the following tasks/exercises, we are going to use pre-processed flat trees instead of running the reconstruction jobs directly, and we will prepare a simplified maximum likelihood fitter to extract the target branching fraction.

{% include links.md %}
