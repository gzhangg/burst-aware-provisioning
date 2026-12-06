
"""Figure generation for all manuscript figures."""

from __future__ import annotations

from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

from . import config
from .analytics import theta_star
from .model import (
    original_state_probabilities, prepare_trace, backlog_samples_regular, stable_seed
)


def _save(fig, path: Path):
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def figure1_schematic(path: Path):
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")

    def box(x, y, w, h, text, fontsize=14, subtitle=None):
        p = FancyBboxPatch(
            (x,y), w,h, boxstyle="round,pad=0.04,rounding_size=0.08",
            linewidth=1.5, facecolor="white", edgecolor="black"
        )
        ax.add_patch(p)
        ax.text(x+w/2, y+h/2+(0.16 if subtitle else 0), text,
                ha="center", va="center", fontsize=fontsize,
                fontweight="bold" if subtitle else None)
        if subtitle:
            ax.text(x+w/2, y+h/2-0.34, subtitle, ha="center", va="center",
                    fontsize=fontsize-2, style="italic")
        return p

    def arrow(x1,y1,x2,y2):
        ax.add_patch(FancyArrowPatch(
            (x1,y1),(x2,y2), arrowstyle="-|>", mutation_scale=18, linewidth=1.5
        ))

    ax.text(8, 8.55, "Progressive Protection and the Burstiness Problem",
            ha="center", va="center", fontsize=22, fontweight="bold")

    box(0.5, 5.85, 2.8, 1.1, "", 13)
    ax.text(1.9,6.65,"Incoming data operations",fontsize=13,ha="center",va="center")
    for j in range(6):
        ax.add_patch(Rectangle((0.85+j*0.34,6.1),0.25,0.25,fill=False,linewidth=1))
    ax.text(2.95,6.22,"⋯",fontsize=16,va="center")
    arrow(3.3,6.4,4.0,6.4)

    box(4.0,5.7,3.0,1.4,"Fast-path protection",15,"low latency")
    arrow(7.0,6.6,8.05,7.2)
    ax.text(8.35,7.65,"Most complete here",fontsize=13,ha="center")
    for j in range(4):
        ax.add_patch(Rectangle((8.15+j*0.35,7.05),0.25,0.25,fill=False,linewidth=1))
    ax.text(9.55,7.18,"⋯",fontsize=16,va="center")

    arrow(7.0,6.05,8.05,5.25)
    ax.text(8.15,6.12,"Difficult cases\nescalate",fontsize=12,ha="center")
    for j in range(4):
        ax.add_patch(Rectangle((8.1+j*0.32,5.05),0.24,0.24,
                               facecolor="0.7",edgecolor="black"))
    ax.text(9.45,5.18,"⋯",fontsize=16,va="center")
    ax.text(8.75,4.75,"queue / backlog can form",fontsize=11,ha="center")
    arrow(9.7,5.18,10.2,5.18)

    box(10.2,4.65,4.0,1.25,"Full-strength path",14,
        "stronger decoding / reread /\nretransmission / fallback processing")
    arrow(14.2,5.25,14.85,5.25)
    ax.text(15.45,5.25,"End-to-end\nlatency",fontsize=12,ha="center",va="center")

    ax.plot([0.4,15.6],[4.15,4.15],linewidth=1,linestyle="--")
    ax.text(0.6,3.8,"Same average escalation rate, different temporal concentration",
            fontsize=18,fontweight="bold")

    left = FancyBboxPatch((0.5,0.55),7.2,2.9, boxstyle="round,pad=0.04,rounding_size=0.06",
                          linewidth=1.2, facecolor="white", edgecolor="black")
    right = FancyBboxPatch((8.0,0.55),7.5,2.9, boxstyle="round,pad=0.04,rounding_size=0.06",
                           linewidth=1.2, facecolor="white", edgecolor="black")
    ax.add_patch(left); ax.add_patch(right)
    ax.text(4.1,3.1,"Scattered escalations",fontsize=15,ha="center",fontweight="bold")
    ax.text(11.75,3.1,"Bursty escalations",fontsize=15,ha="center",fontweight="bold")

    def sequence(x0,y0, pattern):
        for j,v in enumerate(pattern):
            ax.add_patch(Rectangle(
                (x0+j*0.34,y0),0.25,0.25,
                facecolor=("0.65" if v else "white"),
                edgecolor="black", linewidth=0.8
            ))

    sequence(0.9,2.1,[0,0,1,0,0,0,1,0,0,0,1,0])
    sequence(8.4,2.1,[0,0,0,1,1,1,0,0,0,0,0,0])
    ax.text(0.9,2.55,"Incoming operations",fontsize=11)
    ax.text(8.4,2.55,"Incoming operations",fontsize=11)
    arrow(5.0,2.22,5.55,2.22)
    arrow(12.7,2.22,13.25,2.22)

    for j in range(4):
        ax.add_patch(Rectangle((5.65+j*0.32,2.05),0.24,0.24,
                               facecolor=("0.65" if j<1 else "white"),edgecolor="black"))
    for j in range(5):
        ax.add_patch(Rectangle((13.35+j*0.31,2.05),0.23,0.24,
                               facecolor=("0.65" if j<3 else "white"),edgecolor="black"))
    ax.text(6.15,1.65,"smaller backlog",fontsize=12,ha="center")
    ax.text(14.0,1.65,"larger backlog",fontsize=12,ha="center")
    ax.text(4.1,0.95,"Same mean load, less temporal concentration",fontsize=12,ha="center")
    ax.text(11.75,0.95,"Same mean load, greater temporal concentration",fontsize=12,ha="center")

    fig.tight_layout()
    _save(fig, path)


def figure2_tail_decay(path: Path):
    etas = [0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,0.95,0.98,0.99]
    fig, ax = plt.subplots(figsize=(15.5,8.5))
    for beta in config.BETAS:
        ys = [theta_star(config.FIXED_PE, beta, eta, 0.5, config.FIXED_DELTA)
              for eta in etas]
        ax.plot(etas, ys, marker="o", linewidth=2.2, markersize=7,
                label=fr"$\beta={beta:g}$")

    ax.set_title("Analytical backlog tail-decay rate vs. persistence", fontsize=22)
    ax.set_xlabel(r"Burst persistence $\eta$", fontsize=19)
    ax.set_ylabel(r"Backlog tail-decay rate $\theta^\star$", fontsize=19)
    ax.tick_params(axis="both", labelsize=16)
    ax.grid(True, alpha=0.35)
    ax.legend(fontsize=16, loc="center left", bbox_to_anchor=(1.01,0.5), frameon=True)
    fig.subplots_adjust(left=0.10, right=0.80, bottom=0.14, top=0.90)
    _save(fig, path)


def figure3_tail_slope(path: Path, mode: str = "full"):
    # A direct simulation validation at mu_E=0.5.
    if mode == "full":
        warmup, measured = 100_000, 1_500_000
    else:
        warmup, measured = 10_000, 100_000

    cases = [
        ("iid", 0.0, 0.0, (2,4)),
        ("moderate", 0.5, 0.75, (3,12)),
        ("strong", 0.75, 0.90, (10,54)),
        ("severe", 1.0, 0.95, (35,175)),
    ]

    fig, axes = plt.subplots(2,2,figsize=(14,10))
    axes = axes.ravel()

    for ax, (name,beta,eta,(xmin,xmax)) in zip(axes,cases):
        p_n,p_d = original_state_probabilities(config.FIXED_PE,beta)
        seed=stable_seed("tail-slope",name)
        tr=prepare_trace(
            warmup=warmup, measured=measured, tau=config.FIXED_TAU,
            pe=config.FIXED_PE, beta=beta, eta=eta, seed=seed
        )
        q=backlog_samples_regular(tr.escalates,warmup,0.5,1.0)

        # Here S_E=2 and delta=1, so Q lies on the integer lattice.
        # Use each distinct integer threshold once rather than fitting across
        # repeated survival values at noninteger thresholds.
        xs=np.arange(xmin,xmax+1,dtype=float)
        surv=np.array([np.mean(q>=x) for x in xs])
        mask=surv>0
        xs=xs[mask]; surv=surv[mask]
        logp=np.log(surv)

        # At a smoke-test budget there may be too few positive observations.
        if len(xs) < 2:
            ax.set_title(f"{name}: insufficient tail observations")
            ax.set_xlabel("Backlog threshold x")
            ax.set_ylabel(r"$\log\,\Pr(Q\geq x)$")
            continue
        # Empirical linear fit over all plotted positive-survival points.
        fit=np.polyfit(xs,logp,1)
        theta=theta_star(config.FIXED_PE,beta,eta,0.5,1.0)

        theory = logp[0] - theta*(xs-xs[0])

        ax.scatter(xs,logp,s=16,label="simulation")
        ax.plot(xs,theory,linestyle="--",linewidth=2,label=r"theory slope $-\theta^\star$")
        ax.grid(True,alpha=0.35)
        ax.set_title(
            fr"{name}: $\beta={beta:g},\ \eta={eta:g}$" + "\n" +
            fr"$\theta^\star={theta:.3f}$, fit={-fit[0]:.3f}",
            fontsize=14
        )
        ax.set_xlabel("Backlog threshold x",fontsize=13)
        ax.set_ylabel(r"$\log\,\Pr(Q\geq x)$",fontsize=13)
        ax.tick_params(labelsize=11)
        ax.legend(fontsize=11)

    fig.tight_layout()
    _save(fig,path)


def figure4_fixed_mean(df: pd.DataFrame, path: Path):
    fig,ax=plt.subplots(figsize=(16,9))
    for beta,sub in df.groupby("beta"):
        sub=sub.sort_values("eta")
        yerr=np.vstack([sub["mean"]-sub["ci_lo"], sub["ci_hi"]-sub["mean"]])
        ax.errorbar(sub["eta"],sub["mean"],yerr=yerr,marker="o",capsize=3,label=fr"$\beta={beta:g}$")
    ax.axhline(1.0,linestyle="--",label=r"no-backlog boundary $\mu_E=\lambda$")
    ax.axhline(0.1,linestyle=":",label=r"mean-stability floor $\lambda P_E$")
    ax.set_title("Tail-safe full-strength rate vs. burst persistence",fontsize=21)
    ax.set_xlabel(r"Burst persistence $\eta$",fontsize=17)
    ax.set_ylabel(r"Estimated minimum full-strength rate $\mu_E$",fontsize=17)
    ax.tick_params(labelsize=14)
    ax.grid(True,alpha=0.35)
    ax.legend(fontsize=13)
    fig.tight_layout()
    _save(fig,path)


def figure5_epsilon(df: pd.DataFrame, path: Path):
    fig,axes=plt.subplots(1,2,figsize=(14,5.5))
    ax=axes[0]
    for key,label in [("iid","iid"),("severe",r"severe: $\beta=1,\eta=0.98$")]:
        lo=df[f"{key}_lo"]; hi=df[f"{key}_hi"]; y=df[key]
        ax.errorbar(df["epsilon"],y,yerr=np.vstack([y-lo,hi-y]),marker="o",capsize=3,label=label)
    ax.set_xscale("log"); ax.grid(True,alpha=0.35)
    ax.set_title("Required capability"); ax.set_xlabel(r"Tail-violation target $\varepsilon$")
    ax.set_ylabel(r"Minimum full-strength rate $\mu_E$"); ax.legend()

    ax=axes[1]
    y=df["ratio"]
    ax.errorbar(df["epsilon"],y,
                yerr=np.vstack([y-df["ratio_lo"],df["ratio_hi"]-y]),
                marker="o",capsize=3)
    ax.axhline(2.0,linestyle="--",linewidth=1)
    ax.set_xscale("log"); ax.grid(True,alpha=0.35)
    ax.set_title("Burstiness penalty"); ax.set_xlabel(r"Tail-violation target $\varepsilon$")
    ax.set_ylabel("Severe / iid capability ratio")
    fig.tight_layout()
    _save(fig,path)


def _codesign_plot(df, path, title, labels=None, include_boundary=True):
    fig,ax=plt.subplots(figsize=(16,9))
    for condition,sub in df.groupby("condition",sort=False):
        sub=sub.sort_values("tau")
        y=sub["mean"]
        yerr=np.vstack([y-sub["ci_lo"],sub["ci_hi"]-y])
        label=labels.get(condition,condition) if labels else condition
        ax.errorbar(sub["tau"],y,yerr=yerr,marker="o",capsize=3,label=label)
    if include_boundary:
        ax.axhline(1.0,linestyle="--",label=r"no-backlog boundary $\mu_E=\lambda$")
    ax.set_title(title,fontsize=21)
    ax.set_xlabel(r"Fast-path service time $\tau$",fontsize=17)
    ax.set_ylabel(r"Estimated minimum full-strength rate $\mu_E$",fontsize=17)
    ax.tick_params(labelsize=14)
    ax.grid(True,alpha=0.35)
    ax.legend(fontsize=13)
    fig.tight_layout()
    _save(fig,path)


def figure6_linear(df,path):
    _codesign_plot(df,path,"Co-design frontier — linear tradeoff")


def figure7_responsive(df,path):
    _codesign_plot(df,path,"Co-design when degraded requests remain fast-path responsive",
                   include_boundary=False)


def figure8_nonlinear(df,path):
    _codesign_plot(df,path,"Co-design frontier — diminishing-returns fast-path tradeoff",
                   include_boundary=False)


def figure9_runlength(df,path):
    x=df["inv_LD"].to_numpy()
    y=df["gap"].to_numpy()
    coef=np.polyfit(x,y,1)
    fit=np.polyval(coef,x)
    ss_res=np.sum((y-fit)**2)
    ss_tot=np.sum((y-y.mean())**2)
    r2=1-ss_res/ss_tot

    fig,ax=plt.subplots(figsize=(12,7))
    yerr=np.vstack([df["mu_hi"]-df["mu"],df["mu"]-df["mu_lo"]])
    ax.errorbar(x,y,yerr=yerr,fmt="o",capsize=4,label="simulation")
    xx=np.linspace(0,max(x)*1.04,200)
    ax.plot(xx,np.polyval(coef,xx),linestyle="--",label=fr"linear fit, $R^2={r2:.3f}$")
    for _,row in df.iterrows():
        ax.annotate(fr"$\eta={row['eta']:.2f}$",(row["inv_LD"],row["gap"]),
                    xytext=(5,5),textcoords="offset points",fontsize=10)
    ax.set_title("High-persistence provisioning tracks degraded-run length",fontsize=19)
    ax.set_xlabel(r"Inverse mean degraded-run length $1/L_D$",fontsize=15)
    ax.set_ylabel(r"Distance to local-stability boundary $1-\mu_E^{\min}$",fontsize=15)
    ax.tick_params(labelsize=12)
    ax.grid(True,alpha=0.35)
    ax.legend(fontsize=12)
    fig.tight_layout()
    _save(fig,path)


def figure10_arrival(full: pd.DataFrame,path: Path):
    severe=full[full.condition=="Severe persistent"].copy()
    fig,ax=plt.subplots(figsize=(16,9))
    label_map={
        "regular":"regular (CV=0)",
        "erlang4":"Erlang-4 (CV=0.5)",
        "poisson":"Poisson (CV=1)",
        "gamma_stress":"Gamma stress (CV=2)",
    }
    for model,sub in severe.groupby("arrival_model",sort=False):
        sub=sub.sort_values("tau")
        ax.plot(sub["tau"],sub["mean"],marker="o",label=label_map[model])
    ax.set_title("Arrival-model robustness — severe protection burstiness",fontsize=21)
    ax.set_xlabel(r"Fast-path service time $\tau$",fontsize=18,labelpad=10)
    ax.set_ylabel(r"Estimated minimum full-strength rate $\mu_E$",fontsize=18)
    ax.tick_params(labelsize=15)
    ax.grid(True,alpha=0.4)
    ax.legend(fontsize=15)
    fig.subplots_adjust(bottom=0.16)
    _save(fig,path)


def plot_all(data_dir: Path, fig_dir: Path, mode: str = "full"):
    fig_dir.mkdir(parents=True,exist_ok=True)
    figure1_schematic(fig_dir/"fig1_progressive_protection.png")
    figure2_tail_decay(fig_dir/"fig2_tail_exponent.png")
    figure3_tail_slope(fig_dir/"fig3_tail_slope_validation.png",mode)

    figure4_fixed_mean(pd.read_csv(data_dir/"fixed_mean_grid.csv"),fig_dir/"fig4_tail_safe_rate.png")
    figure5_epsilon(pd.read_csv(data_dir/"epsilon_sensitivity.csv"),fig_dir/"fig5_epsilon_sensitivity.png")
    figure6_linear(pd.read_csv(data_dir/"linear_codesign.csv"),fig_dir/"fig6_linear_codesign.png")
    figure7_responsive(pd.read_csv(data_dir/"responsive_degradation.csv"),fig_dir/"fig7_responsive_degradation.png")
    figure8_nonlinear(pd.read_csv(data_dir/"nonlinear_codesign.csv"),fig_dir/"fig8_nonlinear_codesign.png")
    figure9_runlength(pd.read_csv(data_dir/"runlength_scaling.csv"),fig_dir/"fig9_runlength_scaling.png")

    arrival_path=data_dir/"arrival_full.csv"
    if arrival_path.exists():
        figure10_arrival(pd.read_csv(arrival_path),fig_dir/"fig10_arrival_robustness.png")
