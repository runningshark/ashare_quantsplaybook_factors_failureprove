# -*- coding: utf-8 -*-
"""A股第十一轮：QuantsPlaybook（提交 3f83a77）的量价选股因子。py r11.py（写 results/results11.json）。
规则见《事先登记_A股第十一轮.md》。横截面引擎沿用第一轮（engine1.xsec）。因子只在每月调仓日计算。"""
import json, os
import numpy as np
import pandas as pd
import engine1 as E1
from engine1 import P, D, T, N, VALID, UNIV, CLOSE, xsec, xs_stats, rebal_days
from common import H, Q, _read

E1.THR = 3.2
F32 = np.float32
O, Hh, L, C = (np.where(VALID, P[k], np.nan).astype(F32) for k in ("open", "high", "low", "close"))
CAL = pd.DatetimeIndex(P["cal_all"]); IX = np.searchsorted(CAL, D)


def volume():
    f = os.path.join(H, "data", "volume.npy")
    if os.path.exists(f): return np.load(f)
    v = np.full((T, N), np.nan, dtype=F32)
    for j, c in enumerate(P["codes"]): v[:, j] = _read(c, "volume", CAL)[IX]
    np.save(f, v); return v


V = np.where(VALID, volume(), np.nan).astype(F32)
RET = np.vstack([np.full(N, np.nan), CLOSE[1:] / CLOSE[:-1] - 1]).astype(F32)
RET[~VALID] = np.nan
RM = np.nanmean(np.where(UNIV, RET, np.nan), axis=1)          # 全股票池等权的市场收益
RD = rebal_days("M")


def rows(fn):
    """只在调仓日算因子，其余行是空值。"""
    S = np.full((T, N), np.nan, dtype=F32)
    for r in RD:
        if r >= 120: S[r] = fn(r)
    return S


def shadow_std(lower=False):
    up = (Hh - np.maximum(O, C)) if not lower else (np.minimum(O, C) - L)
    norm = up / pd.DataFrame(up).rolling(5, min_periods=5).mean().values
    norm[~np.isfinite(norm)] = np.nan
    return pd.DataFrame(norm).rolling(20, min_periods=15).std().values.astype(F32)


def _rank_sel(x, valid, k, top):
    """每列在有效行里取前 k 个（top=True 取最大）。返回布尔矩阵。"""
    fill = -np.inf if top else np.inf
    y = np.where(valid, x, fill)
    order = np.argsort(-y if top else y, axis=0, kind="stable")
    rk = np.empty_like(order); rk[order, np.arange(y.shape[1])[None, :]] = np.arange(y.shape[0])[:, None]
    return (rk < k[None, :]) & valid


def ideal_amp(lam=0.25, high_only=False):
    def f(r):
        sl = slice(r - 19, r + 1); h, l, c = Hh[sl], L[sl], C[sl]
        valid = np.isfinite(c) & (h > l)
        amp = h / l - 1; n = valid.sum(0); k = np.maximum(1, np.floor(lam * n)).astype(int)
        hi = _rank_sel(c, valid, k, True); lo = _rank_sel(c, valid, k, False)
        vh = np.nansum(np.where(hi, amp, 0), 0) / np.maximum(hi.sum(0), 1)
        vl = np.nansum(np.where(lo, amp, 0), 0) / np.maximum(lo.sum(0), 1)
        out = vh if high_only else vh - vl
        return np.where(n >= 10, out, np.nan)
    return rows(f)


def str_factor(delta=0.7):
    def f(r):
        sl = slice(r - 19, r + 1); x = RET[sl]; m = RM[sl][:, None]
        valid = np.isfinite(x)
        sig = np.abs(x - m) / (np.abs(x) + np.abs(m) + 0.1)
        y = np.where(valid, sig, -np.inf)
        order = np.argsort(-y, axis=0, kind="stable")
        rk = np.empty_like(order); rk[order, np.arange(N)[None, :]] = np.arange(20)[:, None]
        w = np.where(valid, delta ** (rk + 1.0), np.nan)
        w = w / np.nanmean(w, 0)
        xm = np.where(valid, x, np.nan)
        cov = np.nanmean((w - np.nanmean(w, 0)) * (xm - np.nanmean(xm, 0)), 0)
        return np.where(valid.sum(0) >= 10, cov, np.nan)
    return rows(f)


def lowamp_mom(n=120):
    def f(r):
        sl = slice(r - n + 1, r + 1); amp = Hh[sl] / L[sl] - 1; x = RET[sl]
        valid = np.isfinite(amp) & np.isfinite(x); cnt = valid.sum(0)
        sel = _rank_sel(amp, valid, np.maximum(1, cnt // 2), False)
        return np.where(cnt >= n // 2, np.where(sel, x, 0).sum(0), np.nan)
    return rows(f)


def convergence(volume_only=False):
    Cf = pd.DataFrame(CLOSE.astype(F32)); Vf = pd.DataFrame(V)
    def conv(df, base):
        s1 = (base / base).astype(F32); s2 = s1 * s1                     # 逐条累加均值和平方，省内存
        for k in (5, 10, 20, 60, 120):
            m = (df.rolling(k, min_periods=k).mean().values / base).astype(F32); s1 += m; s2 += m * m; del m
        st = np.sqrt(np.maximum(s2 / 6 - (s1 / 6) ** 2, 0))
        return -np.log1p(st)
    pcf = conv(Cf, CLOSE.astype(F32)); vcf = conv(Vf, V)
    def z(a):
        a = np.where(UNIV & np.isfinite(a), a, np.nan)
        return (a - np.nanmean(a, 1, keepdims=True)) / np.nanstd(a, 1, keepdims=True)
    out = z(vcf) if volume_only else z(pcf) + z(vcf)
    out[~UNIV] = np.nan
    return out.astype(F32)


def idio_vol(n=20):
    def f(r):
        sl = slice(r - n + 1, r + 1); x = RET[sl]; m = RM[sl][:, None]
        valid = np.isfinite(x); xm = np.where(valid, x, np.nan); mm = np.where(valid, m, np.nan)
        mx, mmu = np.nanmean(xm, 0), np.nanmean(mm, 0)
        b = np.nanmean((xm - mx) * (mm - mmu), 0) / np.nanmean((mm - mmu) ** 2, 0)
        res = xm - mx - b * (mm - mmu)
        return np.where(valid.sum(0) >= int(n * 0.75), np.nanstd(res, 0), np.nan)
    return rows(f)


def quality_mom():
    Cf = pd.DataFrame(CLOSE); R = pd.DataFrame(RET)
    return ((Cf / Cf.shift(60) - 1) / R.rolling(60, min_periods=45).std()).values.astype(F32)


def pv_corr(returns=False):
    if returns:
        a = pd.DataFrame(RET); b = pd.DataFrame(V).pct_change(fill_method=None)
    else:
        a = pd.DataFrame(C); b = pd.DataFrame(V)
    return a.rolling(20, min_periods=15).corr(b).values.astype(F32)


def csi500():
    m = pd.read_csv(os.path.join(Q, "instruments", "csi500.txt"), sep="\t", header=None, names=["c", "s", "e"])
    ix = {c: j for j, c in enumerate(P["codes"])}; M = np.zeros((T, N), bool)
    for c, s, e in m.itertuples(index=False):
        j = ix.get(c.lower())
        if j is not None: M[np.searchsorted(D, pd.Timestamp(s)):np.searchsorted(D, pd.Timestamp(e), side="right"), j] = True
    return M


def main():
    R = {}

    def xs(key, mk, variants):
        st = xs_stats(*mk(1.0)); st["t_cost2"] = xs_stats(*mk(2.0))["t"]; z = xs_stats(*mk(0.0)); st["mean_cost0"], st["t_cost0"] = z["mean"], z["t"]
        st["variants"] = {k: {kk: xs_stats(*f())[kk] for kk in ("mean", "t")} for k, f in variants.items()}
        st["verdict"], st["criteria"] = E1.verdict(st, st["variants"], False); st["kind"] = "xsec"; R[key] = st
        print(key, st["verdict"], "超额 %+.2f%%/年 t %.2f 训练 %+.2f%% 验证 %+.2f%%" % (100 * st["mean"], st["t"], 100 * st["mean_train"], 100 * st["mean_val"]), flush=True)

    def run(key, S, low, var):
        xs(key, lambda c: xsec(S, 0.1, "M", low, cost=c),
           dict({"20%": lambda: xsec(S, 0.2, "M", low)}, **var))

    S = shadow_std(); S2 = shadow_std(True)
    run("K01", S, True, {"下影线": lambda: xsec(S2, 0.1, "M", True)}); del S, S2
    S = ideal_amp(); S2 = ideal_amp(0.4, True)
    run("K02", S, True, {"只用高价振幅": lambda: xsec(S2, 0.1, "M", True)}); del S, S2
    S = str_factor(); S2 = str_factor(0.8)
    run("K03", S, True, {"δ=0.8": lambda: xsec(S2, 0.1, "M", True)}); del S, S2
    S = lowamp_mom(); S2 = lowamp_mom(60)
    run("K04", S, False, {"60 天": lambda: xsec(S2, 0.1, "M", False)}); del S, S2
    S = convergence(); S2 = convergence(True)
    run("K05", S, False, {"只用成交量项": lambda: xsec(S2, 0.1, "M", False)}); del S, S2
    S = idio_vol(); S2 = idio_vol(60)
    run("K06", S, True, {"60 天": lambda: xsec(S2, 0.1, "M", True)}); del S, S2
    S = quality_mom(); M5 = csi500()
    run("K07", S, False, {"只在中证500 里选": lambda: xsec(S, 0.1, "M", False, extra=M5)}); del S
    S = pv_corr(); S2 = pv_corr(True)
    run("K08", S, True, {"收益和量变化": lambda: xsec(S2, 0.1, "M", True)})
    os.makedirs(os.path.join(H, "results"), exist_ok=True)
    json.dump(R, open(os.path.join(H, "results", "results11.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))


if __name__ == "__main__":
    main()
