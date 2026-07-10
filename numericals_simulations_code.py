"""
paper_figures.py  --  quantitative figures and simulations for
"Bargaining at the fork: Optionality and the repricing of war and peace"

Run:      python3 paper_figures.py
Output:   fig_sign_reversal.png       (Figure 8)  sign reversal of the value curvature
          fig_premium_accounting.png  (Figure 9)  residual premium vs derived replicability; convexity sign step
          fig_markov_history.png      (Figure 10)  one recursive Markov history: state -> premium -> range
          fig_monte_carlo.png         (Figure 11)  Monte Carlo over 10,000 histories
          fig_fingerprint.png         (Figure 12)  mechanism fingerprint: optionality vs. power-shift
          markov_history_path.csv     the  Figure-7 path

The Monte Carlo uses the fixed seed SEED below. 

Calibration lives in the CONFIG block; each figure notes any local parameters.
"""
"""
paper_figures.py
================================================================================
Numerical illustrations and Monte Carlo simulation.
================================================================================
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 400,
    "font.family": "serif",
    "font.serif": ["TeX Gyre Termes", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "axes.linewidth": 0.8, "axes.edgecolor": "#2a2a2a",
    "axes.titlesize": 11, "axes.labelsize": 10.5,
    "axes.titlelocation": "left", "axes.titlepad": 6,
    "xtick.labelsize": 9, "ytick.labelsize": 9,
    "xtick.color": "#2a2a2a", "ytick.color": "#2a2a2a",
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "legend.fontsize": 8.5, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": "white",
})
# Output directory: defaults to ./figures, override with the PAPER_FIG_OUT env var.
OUT = os.environ.get("PAPER_FIG_OUT", "figures")
os.makedirs(OUT, exist_ok=True)
OUT = os.path.join(OUT, "")  # ensure a trailing separator

C_CONVEX  = "#a4303f"   # convex: optionality dominates
C_CONCAVE = "#2b5c8a"   # concave: direct loss dominates
C_OPEN    = "#e7efe6"   # open range (light neutral)
C_CLOSED  = "#f0dede"   # breakdown region (light muted red)
C_RIPE    = "#dbe7db"   # reopened / ripe
C_MEAN    = "#1a1a1a"
GREY      = "#8a8a8a"
INK       = "#222222"
C_TRAP    = "#a4303f"   # escalation trap
C_SURV    = "#2f6f3f"   # bargain survives
C_INTR    = "#2b5c8a"   # intractability
C_RIPE2   = "#c07a2a"   # ripeness

SEED = 42

BETA   = 0.90
Q      = 1.00
THETA  = 0.60
DSIG2  = 1.00
S0     = 0.45

# Derived replicability (Appendix A.5): peace retains regime-neutral margins
# with response gain LAM_N, cost Q_N, and per-actor direct loss THETA_P.  The
# joint peace flow curvature is P_W = lam_N**2/q_N - theta_P (symmetric actors,
# aggregate).  The tactic LCP floors replication at zero: retained instruments
# run only where their marginal value beta*P_W is positive.
LAM_N   = 0.60          # retained (regime-neutral) response gain
Q_N     = Q             # retained response cost
THETA_P = 0.20          # peace-regime per-actor direct loss

def curvature(lam, q=Q, theta=THETA):
    return 0.5 * (lam**2 / q - theta)

def peace_curvature(lam_n=LAM_N, q_n=Q_N, theta_p=THETA_P):
    """P_W of Lemma A.2 with the tactic-LCP zero floor (Corollary A.2)."""
    return max(lam_n**2 / q_n - theta_p, 0.0)

def net_premium(P1, P2, PW):
    return BETA * (P1 + P2 - PW) * DSIG2


def fig1_state_production():
    from matplotlib.patches import FancyBboxPatch
    EDGE="#333333"; FILL="#ffffff"; SUB="#555555"; DASHFILL="#e9e9e9"; DESC=11.5
    fig, ax = plt.subplots(figsize=(13.0, 4.3))
    ax.set_xlim(0,100); ax.set_ylim(22,86); ax.axis("off")
    rowdef = [
        ( 6.5, r"$a$",            "action profile",       16),
        (20.0, "transition\nkernel", "",                  11),
        (33.5, r"$X'$",           "successor state",      16),
        (47.0, r"$C_i(X')$",      "fighting-stage\nvalue", 13),
        (60.5, r"$R_i$",          "outside option",       16),
        (74.0, "bargaining\nset", "",                     12),
        (87.5, r"$S$",            "bargaining range",     16),
    ]
    Wb,Hb,Yr = 10.2,12,74
    for x,sym,desc,fs in rowdef:
        ax.add_patch(FancyBboxPatch((x-Wb/2,Yr-Hb/2),Wb,Hb,boxstyle="round,pad=0.28,rounding_size=1.4",
                                    lw=1.3,edgecolor=EDGE,facecolor=FILL))
        ax.text(x,Yr,sym,ha="center",va="center",fontsize=fs)
        if desc: ax.text(x,Yr-Hb/2-2.6,desc,ha="center",va="top",fontsize=DESC,color=SUB)
    for k in range(len(rowdef)-1):
        ax.annotate("",xy=(rowdef[k+1][0]-Wb/2,Yr),xytext=(rowdef[k][0]+Wb/2,Yr),
                    arrowprops=dict(arrowstyle="-|>",color=EDGE,lw=1.6,mutation_scale=13,shrinkA=0,shrinkB=0))
    BX,BY = 60.5,45
    ax.add_patch(FancyBboxPatch((BX-Wb/2,BY-Hb/2),Wb,Hb,boxstyle="round,pad=0.28,rounding_size=1.4",
                                lw=1.3,edgecolor="#888888",facecolor=DASHFILL,linestyle=(0,(4,2.5))))
    ax.text(BX,BY, r"$\bar{R}_i$", ha="center",va="center",fontsize=16)
    ax.text(BX,BY-Hb/2-2.6, r"$= e_i + \beta\,\mathbb{E}\,[\,C_i(\bar{X}')\,]$", ha="center", va="top", fontsize=11.5, color="#333333")
    ax.text(BX,BY-Hb/2-7.6, "baseline outside option", ha="center", va="top", fontsize=DESC, color=SUB)
    ax.annotate("",xy=(BX,BY+Hb/2),xytext=(60.5,Yr-Hb/2-6.0),arrowprops=dict(arrowstyle="<->",color=EDGE,lw=1.4,mutation_scale=12))
    ax.text(63.7, (Yr-Hb/2-6.0+BY+Hb/2)/2, r"$\Pi_i = R_i - \bar{R}_i$", ha="left", va="center", fontsize=13.5)
    ax.annotate("",xy=(47.0,Yr-Hb/2),xytext=(BX-Wb/2+1,BY+2),
                arrowprops=dict(arrowstyle="-|>",color="#888888",lw=1.1,linestyle=(0,(3,2.5)),connectionstyle="arc3,rad=0.34"))
    fig.savefig(OUT + "fig_state_production.png", bbox_inches="tight")
    plt.close(fig)
    print("[fig 1] state-production chain (general model)")


def fig3_sign_reversal():
    lam = np.linspace(0.0, 2.0, 400)
    P   = curvature(lam)
    lam_star = np.sqrt(Q * THETA)
    PW  = 0.0
    SR  = S0 - net_premium(P, P, PW)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axvline(lam_star, color=GREY, lw=0.8, ls=":")
    ax1.plot(lam[lam < lam_star], P[lam < lam_star], color=C_CONCAVE, lw=2.2,
             label="concave: direct loss dominates")
    ax1.plot(lam[lam >= lam_star], P[lam >= lam_star], color=C_CONVEX, lw=2.2,
             label="convex: optionality dominates")
    ax1.plot(lam_star, 0, "o", color="#222222", ms=5, zorder=5)
    ax1.annotate(r"$P_i=0$ at $\lambda=\sqrt{q\theta}$",
                 xy=(lam_star, 0), xytext=(lam_star + 0.18, -0.28),
                 fontsize=9, arrowprops=dict(arrowstyle="->", color="#444444", lw=0.8))
    ax1.set_title("(a)  value curvature $P_i$", loc="left")
    ax1.set_xlabel(r"response gain $\lambda$")
    ax1.set_ylabel(r"value curvature $P_i=\frac{1}{2}(\lambda^2/q-\theta)$")
    ax1.legend(loc="upper left")

    ax2.axhline(0,  color="#222222", lw=1.0)
    ax2.axhline(S0, color=GREY, lw=0.8, ls="--")
    ax2.text(0.03, S0 + 0.03, r"$S^0$ (baseline range)", fontsize=8.5, color="#555555")
    ax2.axvline(lam_star, color=GREY, lw=0.8, ls=":")
    ax2.plot(lam, SR, color="#222222", lw=2.2)
    ax2.fill_between(lam, SR, 0, where=(SR < 0), color=C_CLOSED, alpha=0.9, zorder=0)
    ax2.fill_between(lam, SR, 0, where=(SR >= 0), color=C_OPEN, alpha=0.6, zorder=0)
    ax2.text(0.30, S0 + 0.25,
             "direct loss dominates:\nvariance widens the range",
             fontsize=8.6, color=C_CONCAVE, ha="left", va="bottom")
    ax2.text(1.40, -0.95,
             "optionality dominates:\nvariance breaks the range down",
             fontsize=8.6, color=C_CONVEX, ha="center", va="top")
    ax2.set_title("(b)  bargaining range $S^{\\mathcal{R}}$", loc="left")
    ax2.set_xlabel(r"response gain $\lambda$")
    ax2.set_ylabel(r"bargaining range $S^{\mathcal{R}}=S^0-\beta(P_1{+}P_2{-}P_W)\,\Delta\sigma^2$")

    fig.tight_layout()
    fig.savefig(OUT + "fig_sign_reversal.png", bbox_inches="tight")
    plt.close(fig)
    print("[fig 5] sign reversal  -> lambda* = sqrt(q*theta) =", round(lam_star, 3))



def fig4_premium_accounting():
    theta_j = 0.10
    P_conc = 0.5 * (0.0**2 / Q - theta_j)     # lambda = 0  -> concave  (P = -0.05)
    P_conv = 0.5 * (1.0**2 / Q - theta_j)     # lambda = 1  -> convex   (P = +0.45)
    P_sig  = 2 * P_conv
    Pi_sig = BETA * P_sig * DSIG2             # combined premium (both sides)      = 0.81
    # omega is derived: sweep the retained gain lam_N and map it
    # through P_W = max(lam_N**2/Q_N - THETA_P, 0) into omega = P_W / P_sig
    # (Theorem A.1); the LCP floor pins omega = 0 below lam_N* = sqrt(Q_N*THETA_P).
    lamN_grid = np.linspace(0.0, np.sqrt(Q_N * (P_sig + THETA_P)), 501)
    PW_grid   = np.maximum(lamN_grid**2 / Q_N - THETA_P, 0.0)
    omega     = PW_grid / P_sig
    Pi_W   = BETA * PW_grid * DSIG2           # settlement-reproducible premium
    Pi_R   = Pi_sig - Pi_W                    # residual premium
    w_star = 1 - S0 / Pi_sig                  # replicability at which Pi^R crosses S0

    fig, (axA, axB) = plt.subplots(1, 2, figsize=(11.6, 4.7))

    # (a) residual premium as a line vs replicability, against the baseline range
    axA.fill_between(omega, Pi_R, S0, where=(Pi_R > S0), color=C_CLOSED, alpha=0.85)
    axA.plot(omega, np.full_like(omega, Pi_sig), color=INK, lw=1.8,
             label=r"combined premium $\Pi^{\Sigma}$")
    axA.plot(omega, Pi_W, color="#2f6f3f", lw=2.0,
             label=r"reproducible premium $\Pi^{W}(\omega)$")
    axA.plot(omega, Pi_R, color=C_CONVEX, lw=2.6,
             label=r"residual premium $\Pi^{\mathcal{R}}(\omega)$")
    axA.axhline(S0, color="#444444", lw=1.1, ls="--", label=r"baseline range $S^0$")
    axA.axvline(w_star, color=GREY, lw=1.0, ls=":")
    axA.annotate(r"$\omega^{*}=%.2f$" % w_star, xy=(w_star, 0.0),
                 xytext=(w_star + 0.03, 0.07), fontsize=8.6, color="#555555")
    axA.text(0.03, Pi_sig - 0.03, "range breaks down\n" r"($\Pi^{\mathcal{R}}>S^0$)",
             fontsize=8.2, color=C_CONVEX, va="top")
    axA.set_title(r"(a)  residual premium vs settlement replicability", loc="left")
    axA.set_xlabel(r"settlement replicability share $\omega$")
    axA.set_ylabel("premium / range")
    axA.set_xlim(0, 1); axA.set_ylim(0, Pi_sig * 1.14)
    axA.legend(loc="center right", fontsize=8.2)

    # (b) sign step: the convex value of fighting lifts E[C_i] above the value at the mean
    h = np.linspace(-1.7, 1.7, 400); c = 0.5
    hL, hH = -1.0, 1.0
    Cc = c + P_conc * h**2; Cv = c + P_conv * h**2
    ECc = 0.5 * ((c + P_conc*hL**2) + (c + P_conc*hH**2))
    ECv = 0.5 * ((c + P_conv*hL**2) + (c + P_conv*hH**2))
    axB.axvline(0, color=GREY, lw=0.8, ls=":")
    axB.plot(h, Cv, color=C_CONVEX, lw=2.4, label=r"convex  ($P_i=+%.2f$)" % P_conv)
    axB.plot(h, Cc, color=C_CONCAVE, lw=2.4, label=r"concave  ($P_i=%.2f$)" % P_conc)
    for col, Pp, EC in [(C_CONVEX, P_conv, ECv), (C_CONCAVE, P_conc, ECc)]:
        axB.plot([hL, hH], [c + Pp*hL**2, c + Pp*hH**2], "o", color=col, ms=5.5, zorder=5)
        axB.plot(0, c,  "s", color=col, ms=6, zorder=5)     # value at the expected state
        axB.plot(0, EC, "D", color=col, ms=6, zorder=5)     # expected value E[C_i]
        axB.plot([hL, hH], [EC, EC], color=col, lw=0.8, ls=":")
    axB.annotate(r"$\mathbb{E}\,C_i$", xy=(0, ECv), xytext=(0.12, ECv + 0.05),
                 fontsize=9, color=C_CONVEX)
    axB.annotate(r"$C_i$ at mean state", xy=(0, c), xytext=(0.12, c - 0.14),
                 fontsize=8.2, color="#555555")
    axB.set_title(r"(b)  convexity signs the premium", loc="left")
    axB.set_xlabel(r"state coordinate $h$")
    axB.set_ylabel(r"value of fighting $C_i(h)$")
    axB.legend(loc="upper center", fontsize=8.4)

    fig.tight_layout()
    fig.savefig(OUT + "fig_premium_accounting.png", bbox_inches="tight")
    plt.close(fig)
    lamN_star = float(np.sqrt(Q_N * (w_star * P_sig + THETA_P)))
    print("[fig 6] premium accounting -> Pi^Sigma=%.2f  S0=%.2f  omega*=%.3f  (lam_N*=%.3f derived)"
          % (Pi_sig, S0, w_star, lamN_star))


# ---- Figure 7 dynamics: one recursive Markov history x_t = (m_t, z_t) ----
MK = dict(alpha=0.25, delta=0.08, rho_a=0.96, kappa=0.05, m0=0.05, a0=0.00,
          lam0=0.10, lam1=1.20, th0=0.05, th1=1.00, sigbar2=1.00,
          lam_n=0.00, theta_p=0.20, T=101)   # lam_n=0: demilitarised case (Corollary A.2)

def markov_history(p=MK):
    """State x_t=(m_t,z_t) -> (lambda_t, theta_t) -> curvature P_t -> produced variance
    -> residual premium Pi^R_t -> bargaining range S^R_t = S0 - Pi^R_t."""
    T = p["T"]; t = np.arange(T)
    m = np.zeros(T); a = np.zeros(T); m[0] = p["m0"]; a[0] = p["a0"]
    for k in range(T - 1):
        m[k+1] = max(m[k] + p["alpha"]*m[k]*(1 - m[k]) - p["delta"]*a[k]*m[k], 0.0)
        a[k+1] = max(p["rho_a"]*a[k] + p["kappa"]*m[k], 0.0)
    lam  = p["lam0"] + p["lam1"]*m
    thet = p["th0"]  + p["th1"]*a
    P    = 0.5 * (lam**2 / Q - thet)
    dsig2 = p["sigbar2"] * m
    PW_lc = max(p["lam_n"]**2 / Q_N - p["theta_p"], 0.0)  # derived P_W (LCP floor)
    PiR  = BETA * (2.0 * P - PW_lc) * dsig2               # residual premium (Theorem A.1)
    SR   = S0 - PiR                                       # bargaining range
    return dict(t=t, m=m, a=a, lam=lam, theta=thet, P=P, dsig2=dsig2, PiR=PiR, SR=SR)

def fig5_markov_history():
    """Figure 7.  The lifecycle read off one recursive history: the state drives curvature
    and produced variance, these price the residual premium, and the bargaining range
    breaks down where S^R_t < 0, then reopens."""
    H = markov_history(); t = H["t"]; SR = H["SR"]
    closed = SR < 0
    fc = int(np.argmax(closed)) if closed.any() else None
    lc = int(len(closed) - 1 - np.argmax(closed[::-1])) if closed.any() else None

    fig, ax = plt.subplots(4, 1, figsize=(9.4, 9.8), sharex=True,
                           gridspec_kw={"height_ratios": [1.05, 1.05, 1.1, 1.0]})
    # (a) state
    ax[0].plot(t, H["m"], color=C_CONCAVE, lw=2.3, label=r"capacity / optionality $m_t$")
    ax[0].plot(t, H["a"], color="#b07a2a", lw=2.3, label=r"attrition $z_t$")
    ax[0].set_ylabel("state"); ax[0].set_title(r"(a)  Markov state  $x_t=(m_t,\,z_t)$", loc="left")
    ax[0].legend(loc="upper right", fontsize=8)
    # (b) pricing inputs
    ax[1].axhline(0, color=GREY, lw=0.7)
    ax[1].plot(t, H["P"], color=INK, lw=2.3, label=r"curvature $P_{i,t}$")
    ax[1].plot(t, H["dsig2"], color=C_CONCAVE, lw=1.9, ls="--", label=r"produced variance $\Delta\sigma_t^2$")
    ax[1].set_ylabel("pricing input"); ax[1].set_title(r"(b)  curvature and produced variance", loc="left")
    ax[1].legend(loc="upper right", fontsize=8)
    # (c) residual premium vs baseline range
    ax[2].plot(t, H["PiR"], color=C_CONVEX, lw=2.5, label=r"residual premium $\Pi^{\mathcal{R}}_t$")
    ax[2].axhline(S0, color="#444444", lw=1.1, ls="--", label=r"baseline range $S^0$")
    ax[2].fill_between(t, H["PiR"], S0, where=(H["PiR"] > S0), color=C_CLOSED, alpha=0.85)
    ax[2].set_ylabel("premium"); ax[2].set_title(r"(c)  residual premium vs baseline range", loc="left")
    ax[2].legend(loc="upper right", fontsize=8)
    # (d) bargaining range: breakdown where S^R < 0
    ax[3].axhline(0, color=GREY, lw=0.8)
    ax[3].plot(t, SR, color=INK, lw=2.4, label=r"bargaining range $S^{\mathcal{R}}_t=S^0-\Pi^{\mathcal{R}}_t$")
    ax[3].fill_between(t, SR, 0, where=(SR < 0), color=C_CLOSED, alpha=0.9)
    if fc is not None:
        ax[3].axvspan(fc, lc, color=C_CLOSED, alpha=0.20)
        ax[3].text((fc + lc) / 2, SR.min() * 0.6, "breakdown", ha="center",
                   fontsize=8.6, color="#7a2a2a")
    ax[3].set_ylabel("bargaining range"); ax[3].set_xlabel(r"conflict time $t$")
    ax[3].set_title(r"(d)  bargaining range: breakdown where $S^{\mathcal{R}}_t<0$", loc="left")
    ax[3].legend(loc="upper right", fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT + "fig_markov_history.png", bbox_inches="tight")
    plt.close(fig)

    # CSV export (for referees)
    import csv
    with open(OUT + "markov_history_path.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "m", "z", "lambda", "theta", "P_i", "dsigma2", "Pi_R", "S_R", "regime"])
        seen = False
        for k in range(len(t)):
            if SR[k] < 0: reg, seen = "breakdown", True
            else:         reg = "reopened" if seen else "open"
            w.writerow([int(t[k])] + [round(float(H[x][k]), 5) for x in
                        ["m", "a", "lam", "theta", "P", "dsig2", "PiR", "SR"]] + [reg])
    print("[fig 7] markov history -> breakdown t-window %s, S^R min %.3f"
          % ((fc, lc), SR.min()))

N_HIST   = 10_000
T_MC     = 120
LAM0_MC  = 1.50
THETA_MC = 0.92
LAM_N_MC   = 0.60    # retained margins in the MC calibration
THETA_P_MC = 0.20
PW_MC    = max(LAM_N_MC**2 / Q_N - THETA_P_MC, 0.0)   # derived, not a dial

def _draw_shocks(seed=SEED):
    rng = np.random.default_rng(seed)
    t_peak = np.clip(rng.normal(30, 6, N_HIST), 14, 60)
    A      = np.clip(rng.normal(1.00, 0.15, N_HIST), 0.55, 1.45)
    sig_r  = np.clip(rng.normal(6.0, 1.2, N_HIST), 3.0, 10.0)
    tau_d  = np.clip(rng.normal(78.0, 11.0, N_HIST), 48.0, 115.0)
    noise  = rng.normal(0.0, 0.03, size=(N_HIST, T_MC + 1))
    return t_peak, A, sig_r, tau_d, noise

def _capacity(t_peak, A, sig_r, tau_d):
    t = np.arange(T_MC + 1)[None, :]
    tp, Aa, sr, td = (v[:, None] for v in (t_peak, A, sig_r, tau_d))
    rise  = Aa * np.exp(-(t - tp)**2 / (2 * sr**2))
    decay = Aa * np.exp(-(t - tp) / td)
    return np.where(t < tp, rise, decay)

def _premium_paths(kap, s, noise):
    lam = s * LAM0_MC * kap
    P   = 0.5 * (lam**2 / Q - THETA_MC)
    Pi  = net_premium(P, P, PW_MC) + noise
    return Pi

def _first_spell_lengths(closed):
    N, T = closed.shape
    out = np.zeros(N, dtype=int)
    for i in range(N):
        c = closed[i]
        if not c.any():
            continue
        start = np.argmax(c)
        end = start
        while end < T and c[end]:
            end += 1
        out[i] = end - start
    return out


def fig6_monte_carlo():
    t_peak, A, sig_r, tau_d, noise = _draw_shocks()
    kap = _capacity(t_peak, A, sig_r, tau_d)
    t = np.arange(T_MC + 1)

    Pi_full = _premium_paths(kap, 1.0, noise)
    closed_full = Pi_full > S0

    has_closed = np.cumsum(closed_full, axis=1) > 0
    phase_open   = (~closed_full) & (~np.concatenate(
        [np.zeros((N_HIST, 1), bool), has_closed[:, :-1]], axis=1))
    phase_closed = closed_full
    phase_reopen = (~closed_full) & ~phase_open
    sh_open   = phase_open.mean(axis=0)
    sh_closed = phase_closed.mean(axis=0)
    sh_reopen = phase_reopen.mean(axis=0)

    s_grid = np.linspace(0.0, 1.5, 16)
    closure_rate = np.zeros_like(s_grid)
    med_persist  = np.zeros_like(s_grid)
    mean_persist = np.zeros_like(s_grid)
    for j, s in enumerate(s_grid):
        Pi_s = _premium_paths(kap, s, noise)
        cl = Pi_s > S0
        ever = cl.any(axis=1)
        closure_rate[j] = ever.mean()
        spells = _first_spell_lengths(cl)
        sp = spells[ever]
        med_persist[j]  = np.median(sp) if sp.size else 0.0
        mean_persist[j] = sp.mean()     if sp.size else 0.0

    s_cases = [(0.8, "weak  $s=0.8$", "#1155AA"),
               (1.0, "baseline  $s=1.0$", "#222222"),
               (1.3, "strong  $s=1.3$", "#B00000")]
    horizon_e = 80
    surv = {}
    medians = {}
    for s, lab, col in s_cases:
        Pi_s = _premium_paths(kap, s, noise)
        cl = Pi_s > S0
        ever = cl.any(axis=1)
        spells = _first_spell_lengths(cl)[ever]
        taus = np.arange(0, horizon_e + 1)
        s_curve = np.array([(spells > tau).mean() for tau in taus])
        surv[s] = (taus, s_curve)
        medians[s] = np.median(spells) if spells.size else 0.0

    fig, axes = plt.subplots(2, 2, figsize=(12.4, 9.2))
    (axA, axB), (axC, axD) = axes

    axA.stackplot(t, sh_open, sh_closed, sh_reopen,
                  colors=[C_OPEN, C_CLOSED, C_RIPE],
                  labels=["open", "breakdown", "reopened"])
    axA.set_xlim(0, T_MC); axA.set_ylim(0, 1)
    axA.set_title("(a)  regime shares over 10,000 histories", loc="left")
    axA.set_xlabel("conflict time  $t$"); axA.set_ylabel("share of histories")
    axA.legend(loc="center right")

    idx = np.random.default_rng(7).choice(N_HIST, 60, replace=False)
    for i in idx:
        axB.plot(t, Pi_full[i], color=C_CONVEX, lw=0.5, alpha=0.18)
    axB.plot(t, Pi_full.mean(axis=0), color=C_MEAN, lw=2.4, label="mean premium")
    axB.axhline(S0, color="#225522", lw=1.2, ls="--", label=r"$S^0$ (baseline range)")
    axB.axhline(0, color=GREY, lw=0.7)
    axB.set_xlim(0, T_MC)
    axB.set_title(r"(b)  60 sample premium paths  $\Pi_t$", loc="left")
    axB.set_xlabel("conflict time  $t$"); axB.set_ylabel(r"$\Pi_t$")
    axB.legend(loc="upper right")

    for s, lab, col in s_cases:
        taus, sc = surv[s]
        axC.plot(taus, sc, color=col, lw=2.2,
                 label=f"{lab}  (median $\\approx${medians[s]:.0f})")
        axC.axvline(medians[s], color=col, lw=0.7, ls=":")
    axC.axhline(0.5, color=GREY, lw=0.7, ls="--")
    axC.set_xlim(0, horizon_e); axC.set_ylim(0, 1)
    axC.set_title("(c)  breakdown persistence (after first breakdown)", loc="left")
    axC.set_xlabel("rounds after first breakdown"); axC.set_ylabel("share still in breakdown")
    axC.legend(loc="upper right")

    axD.plot(s_grid, closure_rate, color="#B00000", lw=2.3, marker="o", ms=4,
             label="breakdown rate")
    axD.set_xlabel(r"response-optionality multiplier  $s$")
    axD.set_ylabel("breakdown rate", color="#B00000")
    axD.tick_params(axis="y", labelcolor="#B00000")
    axD.set_ylim(0, 1.02)
    axD.axvline(1.0, color=GREY, lw=0.8, ls=":")
    axD.text(1.02, 0.05, "baseline\n$s=1$", fontsize=8, color="#555555")
    axD2 = axD.twinx(); axD2.spines["top"].set_visible(False)
    axD2.plot(s_grid, med_persist, color="#1155AA", lw=2.0, marker="s", ms=4,
              ls="--", label="median breakdown persistence")
    axD2.set_ylabel("median breakdown persistence (rounds)", color="#1155AA")
    axD2.tick_params(axis="y", labelcolor="#1155AA")
    axD.set_title("(d)  optionality dose$\\text{-}$response (same shocks)", loc="left")
    h1, l1 = axD.get_legend_handles_labels(); h2, l2 = axD2.get_legend_handles_labels()
    axD.legend(h1 + h2, l1 + l2, loc="center right")

    fig.tight_layout()
    fig.savefig(OUT + "fig_monte_carlo.png", bbox_inches="tight")
    plt.close(fig)

    spells_full = _first_spell_lengths(closed_full)
    ever_full = closed_full.any(axis=1)
    first_close_time = np.array([np.argmax(closed_full[i]) if ever_full[i] else -1
                                 for i in range(N_HIST)])
    reopened = (has_closed[:, -1]) & (~closed_full[:, -1])
    cr0 = (_premium_paths(kap, 0.0, noise) > S0).any(axis=1).mean()
    cr1 = closure_rate[np.argmin(np.abs(s_grid - 1.0))]

    print("\n================ MONTE CARLO SUMMARY (10,000 histories) ================")
    print(f"  full-model breakdown rate         : {ever_full.mean():6.1%}")
    print(f"  median first-breakdown time       : {np.median(first_close_time[ever_full]):6.0f}  rounds")
    print(f"  median breakdown persistence : {np.median(spells_full[ever_full]):6.0f}  rounds")
    print(f"  reopening rate (breakdown -> open) : {reopened.mean():6.1%}")
    print(f"  breakdown rate at s = 0           : {cr0:6.1%}")
    print(f"  breakdown rate at baseline s = 1  : {cr1:6.1%}")
    print(f"  event-time medians  weak/base/strong : "
          f"{medians[0.8]:.0f} / {medians[1.0]:.0f} / {medians[1.3]:.0f}")
    print("========================================================================\n")
    return medians


def fig_regime_plane():
    rng = np.random.default_rng(SEED)
    n = 10_000
    lam1 = rng.uniform(0.0, 1.5, n); th1 = rng.uniform(0.10, 0.90, n)
    lam2 = rng.uniform(0.0, 1.5, n); th2 = rng.uniform(0.10, 0.90, n)
    P1 = 0.5 * (lam1**2 / Q - th1); P2 = 0.5 * (lam2**2 / Q - th2); Psum = P1 + P2
    lamN = rng.uniform(0.0, 1.0, n); thP = rng.uniform(0.05, 0.60, n)
    PW = np.maximum(lamN**2 / Q_N - thP, 0.0)             # derived P_W (LCP floor)
    dsig2 = rng.uniform(0.0, 1.6, n)
    PiR = BETA * (Psum - PW) * dsig2
    S0d = rng.uniform(-0.8, 0.8, n)
    trap = (S0d >= 0) & (PiR > S0d); surv = (S0d >= 0) & (PiR <= S0d)
    intr = (S0d < 0)  & (PiR > S0d); ripe = (S0d < 0)  & (PiR <= S0d)

    lo, hi, top, bot = -0.85, 0.85, 1.18, -1.18
    fig, ax = plt.subplots(figsize=(8.4, 7.6))
    # (1) tint the four regime regions so the geometry reads regardless of cloud density
    xr = np.linspace(0, hi, 60); xl = np.linspace(lo, 0, 60)
    ax.fill_between(xr, xr, top, color=C_TRAP,  alpha=0.07, zorder=0, lw=0)
    ax.fill_between(xr, bot, xr, color=C_SURV,  alpha=0.07, zorder=0, lw=0)
    ax.fill_between(xl, xl, top, color=C_INTR,  alpha=0.07, zorder=0, lw=0)
    ax.fill_between(xl, bot, xl, color=C_RIPE2, alpha=0.07, zorder=0, lw=0)
    # (2) illustrative cloud (texture)
    for mask, col in [(intr, C_INTR), (trap, C_TRAP), (ripe, C_RIPE2), (surv, C_SURV)]:
        ax.scatter(S0d[mask], PiR[mask], s=4, c=col, alpha=0.20, linewidths=0,
                   rasterized=True, zorder=2)
    # dividing lines
    ax.axvline(0, color="#444444", lw=1.2, ls="--", zorder=3)
    ax.plot([lo, hi], [lo, hi], color=INK, lw=1.9, zorder=3)
    ax.text(0.60, 0.92, r"$\Pi^{\mathcal{R}}=S^0$", fontsize=15, ha="left", va="center",
            color=INK, zorder=7,
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none", alpha=0.92))
    # exemplars, computed through the SAME closed form net_premium.
    #   trap & survives ARE the Section-5 numerical example (S^0 = 0.45, the module S0);
    #   intractability & ripeness are matched economies at S^0 < 0 (a baseline the
    #   S^0>0 numerical example does not reach), drawn through the same apparatus.
    #   (label,           S^0,   P1,    P2,    P_W,  dsig2, colour,  marker)
    exemplars = [
        ("escalation trap",   S0,   0.45,  0.45,  0.00, 1.0, C_TRAP,  "o"),
        ("bargain survives",  S0,   0.45,  0.45,  0.90, 1.0, C_SURV,  "s"),
        ("intractability",   -0.30, 0.45,  0.45,  0.00, 0.5, C_INTR,  "^"),
        ("ripeness",         -0.30,-0.30, -0.30,  0.00, 1.0, C_RIPE2, "D"),
    ]
    for lab, s0, P1e, P2e, PWe, ds, col, mk in exemplars:
        piR = BETA * (P1e + P2e - PWe) * ds          # closed-form residual premium
        ax.scatter([s0], [piR], s=190, c=col, marker=mk, edgecolors="black",
                   linewidths=1.4, zorder=6)
    # regime labels
    ax.text(-0.42, 1.05, "intractability",   color=C_INTR,  fontsize=16, style="italic", weight="bold", ha="center")
    ax.text( 0.44, 1.05, "escalation trap",  color=C_TRAP,  fontsize=16, style="italic", weight="bold", ha="center")
    ax.text(-0.42, -1.09, "ripeness",        color=C_RIPE2, fontsize=16, style="italic", weight="bold", ha="center")
    ax.text( 0.46, -1.09, "bargain survives", color=C_SURV, fontsize=16, style="italic", weight="bold", ha="center")
    ax.set_xlim(lo, hi); ax.set_ylim(bot, top)
    ax.set_xlabel(r"baseline range  $S^0$", fontsize=16)
    ax.set_ylabel(r"residual premium  $\Pi^{\mathcal{R}}$", fontsize=16)
    ax.tick_params(labelsize=13)
    fig.tight_layout()
    fig.savefig(OUT + "fig_regime_plane.png", bbox_inches="tight", dpi=350)
    plt.close(fig)
    print("[regime plane] shares  trap=%.2f surv=%.2f intr=%.2f ripe=%.2f"
          % (trap.mean(), surv.mean(), intr.mean(), ripe.mean()))


def table1_replication_sweep():
    """Table 1.  Settlement replicability and breakdown.  The fighting process is held
    fixed (baseline optionality); each row raises the share w of the conflict-produced
    premium that settlement reproduces or offsets, so the residual premium is Pi^Sigma*(1-w).
    Reports the share of the 10,000 histories in which the residual still exceeds S0.
    Numerical counterpart of the continuous-frontier result (Appendix A.5.1)."""
    t_peak, A, sig_r, tau_d, noise = _draw_shocks()
    kap = _capacity(t_peak, A, sig_r, tau_d)
    lam   = LAM0_MC * kap
    P     = 0.5 * (lam**2 / Q - THETA_MC)
    Pcomb = 2.0 * P                                   # combined fighting curvature (Pi^Sigma / BETA path)
    ws = np.round(np.arange(0.0, 1.0001, 0.1), 1)
    rates = []
    print("\n===================== TABLE 1: replication sweep =====================")
    print("  replication share w   breakdown share")
    for w in ws:
        Pi = BETA * (Pcomb * (1.0 - w)) + noise        # residual premium = Pi^Sigma*(1-w) + noise
        r = (Pi > S0).any(axis=1).mean()
        rates.append(r)
        print(f"        {w:0.1f}                 {round(r*100):3d}%")
    print("======================================================================\n")
    return ws, np.array(rates)



# ---- Figure 9: optionality channel vs. expected-power-shift ----
# Two environments share ONE expected-power path but differ in which coordinate carries
# the produced variance.  The residual curvature H = P1+P2-P_W signs the range move
# through dS^R/dSigma_kk = -beta*H_kk.  Power-neutrality e_p^T A^t e_m = 0 (block-triangular
# A, no maneuver->power loading) is verified numerically.
FP_A     = np.diag([0.85, 0.90])              # transition (diagonal => power-neutral; displayed)
FP_A_GEN = np.array([[0.85, 0.0], [0.30, 0.90]])  # a_mp=0.30: power drives maneuver, still neutral
FP_GF    = np.diag([-0.20, 0.30])             # fighting flow curvature (power: direct loss; maneuver: optionality)
FP_GW    = np.diag([-0.20, 0.05])             # joint peace flow curvature (retains power, not maneuver optionality)

def _lyap(G, A, beta=BETA, n=4000):
    P = np.zeros_like(G); AT = A.T
    for _ in range(n):
        P = G + beta * AT @ P @ A
    return P

def _power_leak(A, T=60):
    ep = np.array([1.0, 0.0]); em = np.array([0.0, 1.0])
    Ap = np.eye(2); m = 0.0
    for _ in range(T):
        Ap = Ap @ A
        m = max(m, abs(ep @ Ap @ em))
    return m

def fig9_fingerprint():
    ep = np.array([1.0, 0.0]); em = np.array([0.0, 1.0])
    # (i) verify power-neutrality e_p^T A^t e_m = 0 for the calibrated transitions
    leak_diag, leak_gen = _power_leak(FP_A), _power_leak(FP_A_GEN)
    assert leak_diag == 0.0 and leak_gen == 0.0, "power-neutrality violated"
    # (ii) residual curvature and the sign-split derivative
    Pi = _lyap(FP_GF, FP_A); PW = _lyap(FP_GW, FP_A); H = 2 * Pi - PW
    dSR_pp, dSR_mm = -BETA * H[0, 0], -BETA * H[1, 1]
    # (iii) two environments: identical E[p_t], opposite range paths
    T = 60; d = np.array([0.06, 0.0]); mu0 = np.array([0.20, 0.10])
    mu = np.zeros((T + 1, 2)); mu[0] = mu0
    for t in range(T):
        mu[t + 1] = FP_A @ mu[t] + d
    Ep = mu[:, 0]
    tt = np.arange(T + 1)
    bump = np.exp(-((tt - 25) ** 2) / (2 * 8.0 ** 2))
    SR_I  = np.array([S0 - BETA * np.trace(H @ (bump[t] * np.outer(ep, ep))) for t in range(T + 1)])
    SR_II = np.array([S0 - BETA * np.trace(H @ (bump[t] * np.outer(em, em))) for t in range(T + 1)])

    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(8.8, 7.0), sharex=True,
                                   gridspec_kw={"height_ratios": [1.0, 1.35]})
    ax0.plot(tt, Ep, color=INK, lw=2.4, label=r"expected power $\mathbb{E}[p_t]$ (identical in I, II)")
    ax0.set_ylabel(r"expected power $\mathbb{E}[p_t]$")
    ax0b = ax0.twinx(); ax0b.spines["top"].set_visible(False)
    ax0b.plot(tt, bump, color=GREY, lw=1.6, ls="--",
              label=r"produced variance $\Delta\sigma_t^2$ (same in I, II)")
    ax0b.set_ylabel(r"produced variance $\Delta\sigma_t^2$", color=GREY)
    ax0b.tick_params(axis="y", labelcolor=GREY)
    ax0.set_title("(a)  shared expected-power path and produced-variance schedule", loc="left")
    h0, l0 = ax0.get_legend_handles_labels(); h0b, l0b = ax0b.get_legend_handles_labels()
    ax0.legend(h0 + h0b, l0 + l0b, loc="lower right")

    ax1.axhline(0, color=GREY, lw=0.8)
    ax1.axhline(S0, color="#444444", lw=1.0, ls=":")
    ax1.text(1, S0 + 0.03, r"baseline range $S^0$", fontsize=8.5, color="#555555")
    ax1.plot(tt, SR_I,  color=C_CONCAVE, lw=2.5,
             label=r"Environment I: variance on power ($H_{pp}<0$) $\to$ range widens")
    ax1.plot(tt, SR_II, color=C_CONVEX, lw=2.5,
             label=r"Environment II: variance on maneuver ($H_{mm}>0$) $\to$ range breaks")
    ax1.fill_between(tt, SR_II, 0,  where=(SR_II < 0),  color=C_CLOSED, alpha=0.9)
    ax1.fill_between(tt, SR_I,  S0, where=(SR_I > S0),  color=C_OPEN,   alpha=0.6)
    ax1.annotate("breakdown", xy=(25, SR_II.min() * 0.6), ha="center", fontsize=9, color="#7a2a2a")
    ax1.set_title(r"(b)  bargaining range $S^{\mathcal{R}}_t=S^0-\beta\,\mathrm{tr}(H\,\Delta\Sigma_t)$: opposite signs, same expected power", loc="left")
    ax1.set_ylabel(r"bargaining range $S^{\mathcal{R}}_t$"); ax1.set_xlabel(r"conflict time $t$")
    ax1.set_xlim(0, T); ax1.legend(loc="lower left")

    fig.tight_layout()
    fig.savefig(OUT + "fig_fingerprint.png", bbox_inches="tight")
    plt.close(fig)
    print("[fig 9] fingerprint -> leak(diag/gen)=%.0e/%.0e  H_pp=%+.3f H_mm=%+.3f  "
          "dS/dSig_pp=%+.3f dS/dSig_mm=%+.3f  breakdown(I/II)=%s/%s"
          % (leak_diag, leak_gen, H[0, 0], H[1, 1], dSR_pp, dSR_mm,
             (SR_I < 0).any(), (SR_II < 0).any()))

def main():
    fig1_state_production()
    fig3_sign_reversal()
    fig4_premium_accounting()
    fig5_markov_history()
    fig6_monte_carlo()
    fig_regime_plane()
    table1_replication_sweep()
    fig9_fingerprint()
    print("\nAll figures written to", OUT)

if __name__ == "__main__":
    main()
