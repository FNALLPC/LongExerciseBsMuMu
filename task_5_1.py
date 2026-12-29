import ROOT
import math
from common import INPUT_PATH, effyield, N_Categories, N_bsmmMc

# Scan of the BDT threshold: "bdt > threshold"
SCAN_MIN  = 0.10
SCAN_MAX  = 1.00
SCAN_BINS = 450

# Skip thresholds leaving fewer sideband events than this: with a handful of
# events the scan just picks out downward fluctuations of the background.
MIN_SIDEBAND = 25


def significance(ns, nb):
    return math.sqrt(2. * ((ns + nb) * math.log(1. + ns / nb) - ns))


def count_above_threshold(filename, treename, selection):
    """For each category, count the events with bdt > threshold at every scan point."""
    fin = ROOT.TFile.Open(INPUT_PATH + filename)
    tin = fin.Get(treename)

    h = ROOT.TH2D("h", "", N_Categories, -0.5, N_Categories - 0.5, SCAN_BINS, SCAN_MIN, SCAN_MAX)
    tin.Draw("bdt:cate>>h", selection, "goff")

    # the overflow bin (SCAN_BINS + 1) is included in the sum
    counts = [[h.Integral(cate + 1, cate + 1, ibin, SCAN_BINS + 1) for ibin in range(1, SCAN_BINS + 1)]
              for cate in range(N_Categories)]
    total  = [tin.GetEntries("cate==%d" % cate) for cate in range(N_Categories)]
    fin.Close()
    return counts, total


def task_5_1():
    ROOT.gROOT.SetBatch(True)
    ROOT.TH1.AddDirectory(True)

    # Signal MC: normalised to the expected yield of each category
    n_sig, n_sig_total = count_above_threshold("bsmmMc.root", "bsmmMc", "")
    # Combinatorial background: upper sideband of the blinded data
    n_side, _ = count_above_threshold("bmmData-blind.root", "bmmData", "m>=5.45")

    # scale from 5.45-5.90 to 5.20-5.45, assuming a uniform mass distribution
    scale_bkg = 0.25 / 0.45

    thresholds = [SCAN_MIN + i * (SCAN_MAX - SCAN_MIN) / SCAN_BINS for i in range(SCAN_BINS)]
    graphs = []
    best   = []

    for cate in range(N_Categories):
        scale_sig = effyield[cate][N_bsmmMc] / float(n_sig_total[cate])
        graph     = ROOT.TGraph()
        best_cate = None

        for i, bdt_min in enumerate(thresholds):
            ns = n_sig[cate][i] * scale_sig
            nb = n_side[cate][i] * scale_bkg
            if ns <= 0. or n_side[cate][i] < MIN_SIDEBAND: continue

            Z = significance(ns, nb)
            graph.SetPoint(graph.GetN(), bdt_min, Z)
            if best_cate is None or Z > best_cate[3]:
                best_cate = (bdt_min, ns, nb, Z)

        graphs.append(graph)
        best.append(best_cate)

    # Plotting
    canvas = ROOT.TCanvas("canvas", "", 1200, 600)
    canvas.Divide(4, 2)
    lines = []
    for cate in range(N_Categories):
        pad = canvas.cd(cate + 1)
        pad.SetMargin(0.15, 0.06, 0.13, 0.10)

        graph = graphs[cate]
        graph.SetTitle("Category %d;BDT threshold;Expected significance" % cate)
        graph.SetLineWidth(3)
        graph.SetLineColor(ROOT.kBlue)
        graph.GetXaxis().SetTitleSize(0.043)
        graph.GetYaxis().SetTitleSize(0.043)
        graph.GetYaxis().SetTitleOffset(1.50)
        graph.Draw("AL")
        pad.Update()

        line = ROOT.TLine(best[cate][0], pad.GetUymin(), best[cate][0], pad.GetUymax())
        line.SetLineStyle(2)
        line.SetLineColor(ROOT.kRed)
        line.Draw()
        lines.append(line)

    canvas.Print("task_5_1.pdf")
    canvas.Print("task_5_1.png")

    print("Category | Best BDT threshold |     Ns |      Nb | Significance")
    for cate in range(N_Categories):
        print("%8d | %18.3f | %6.2f | %7.2f | %12.2f" % ((cate,) + best[cate]))
    print("Combined significance: %.2f" % math.sqrt(sum(b[3]**2 for b in best)))

    # Same quantities at the default threshold, for comparison
    i80 = min(range(SCAN_BINS), key=lambda i: abs(thresholds[i] - 0.80))
    Z80 = []
    for cate in range(N_Categories):
        ns = n_sig[cate][i80] * effyield[cate][N_bsmmMc] / float(n_sig_total[cate])
        nb = n_side[cate][i80] * scale_bkg
        Z80.append(significance(ns, nb))
    print("With bdt > 0.80 everywhere: %s, combined %.2f" % (" ".join("%.2f" % z for z in Z80), math.sqrt(sum(z**2 for z in Z80))))


if __name__ == "__main__":
    task_5_1()
