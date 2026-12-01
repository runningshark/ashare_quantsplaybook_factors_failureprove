# -*- coding: utf-8 -*-
"""从 r1/results/results1.json 生成 reports/、FAILURE_REPORT.md、README.md 和 expected.json。数字全部从结果文件读，不手填。"""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
REPO = "https://github.com/runningshark/ashare_quantsplaybook_factors_failureprove"
ARCH = "https://github.com/runningshark/ashare-failure-archive"
R = json.load(open(os.path.join(H, "r11", "results", "results11.json"), encoding="utf-8"))

META = {
 "K01": ("upper_shadow_std", "上影线波动：标准化上影线的 20 日标准差，每月买最低的 10%",
         "东吴证券 2020 年《“技术分析拥抱选股因子”系列研究（二）：上下影线》，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现：Upper_shadow_std“多空收益率最高且第一组（因子值最低的一组）净值最好”。",
         ["扣成本后超出等权全市场 {mean}（t = {t}）；不扣成本 {mean_cost0}（t {t_cost0}），本身就是零。每年换手 {turnover} 倍。",
          "下影线的版本更差（{v_下影线}）。原文的好结果来自多空组合和市值中性化；只做多最低一组没有超额。"]),
 "K02": ("ideal_amplitude", "理想振幅：过去 20 天高价日的平均振幅减低价日的平均振幅，每月买最低的 10%",
         "开源证券 2020 年《市场微观结构研究系列（7）：振幅因子的隐藏结构》，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现。",
         ["不扣成本有一点（{mean_cost0}，t {t_cost0}），每年换手 {turnover} 倍，扣成本后只剩 {mean}（t = {t}）。",
          "只用高价振幅的变体是负的（{v_只用高价振幅}）。两段都不显著。"]),
 "K03": ("salience_str", "凸显性 STR：凸显理论权重和日收益的协方差，每月买最低的 10%",
         "Bordalo、Gennaioli 和 Shleifer（2012）的凸显理论，国内券商做成 STR 因子，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现。",
         ["不扣成本 {mean_cost0}（t {t_cost0}），扣成本后 {mean}（t = {t}）：等于零。",
          "训练段为正（{mean_train}）、验证段为负（{mean_val}）。δ = 0.8、20% 两个变体也接近零。"]),
 "K04": ("low_amplitude_momentum", "低振幅动量：过去 120 天振幅最低的一半日子的收益相加，每月买最高的 10%",
         "开源证券 2020 年《开源量化评论（3）：A股市场中如何构造动量因子？》，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现：振幅低的那一半是动量。",
         ["超出等权全市场 {mean}（t = {t}），验证段 {mean_val}：A股里这样切出来的“动量”也没有。",
          "60 天的版本更差（{v_60 天}）。"]),
 "K05": ("price_volume_convergence", "价量双收敛：价格均线和成交量均线越收敛越好，每月买最高的 10%",
         "开源证券 2023 年《开源量化评论（91）：形态识别，均线的收敛与发散》，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现：价量双收敛“五分组收益严格单调”。",
         ["超出等权全市场 {mean}（t = {t}），两段都为负。只用成交量项也是 {v_只用成交量项}。",
          "原文用 RankIC 和五分组评价，这里只做多最好的一组；收敛最好的那一组并没有跑赢。"]),
 "K06": ("idiosyncratic_volatility", "特质波动率：过去 20 天个股对市场回归的残差波动，每月买最低的 10%",
         "Ang 等（2006）的特质波动率异象，东吴证券 2020 年“纯真波动率”系列，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现。",
         ["扣成本后年化 {ann}，等权全市场 {bench_ann}，超额 {mean}（t = {t}），两段都不显著。",
          "不扣成本 {mean_cost0}（t {t_cost0}）。原文用三因子残差、做市值中性化，这里没有市值，只能用单因子，可能是结果弱的一个原因。"]),
 "K07": ("risk_adjusted_momentum", "高质量动量：60 日涨跌幅 ÷ 60 日波动，每月买最高的 10%",
         "《构建量化动量选股系统的实用指南》的风险调整动量，经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现，原文在中证500 里“动量因子大概率在 0 轴以上”。",
         ["本轮最差：超出等权全市场 {mean}（t = {t}），两段都显著为负，最大回撤 {mdd}。",
          "只在中证500 成分股里选也是 {v_只在中证500 里选}。和第一轮的中期动量（A10）、第八轮的 RPS 突破（H06）一样：A股里追过去涨得好的股票是亏的。"]),
 "K08": ("daily_price_volume_corr", "日频价量相关：过去 20 天收盘价和成交量的相关系数，每月买最低的 10%",
         "东吴证券 2020 年《“技术分析拥抱选股因子”系列研究（一）：高频价量相关性》（原文用分钟数据），经QuantsPlaybook（hugo2046/QuantsPlaybook，提交 3f83a77）复现，这里是日线近似。",
         ["不扣成本 {mean_cost0}（t {t_cost0}），扣成本后 {mean}（t = {t}）：不显著。",
          "收益和量变化的相关是负的（{v_收益和量变化}）。日线近似可能丢掉了分钟数据里的信息。"]),
}
REMAIN = {}
EXTRA = {}
KIND_NAME = {"event": "事件类", "xsec": "横截面类", "index": "指数类"}
CRIT = {"event": ["扣成本后 t ≥ 3.2", "训练段、验证段 t 都 ≥ 2", "成本翻倍后 t ≥ 2", "变体全部为正"]}
CRIT["xsec"] = CRIT["event"]; CRIT["index"] = CRIT["event"] + ["平移检验 p ≤ 0.01"]


def pct(x, d=2, plus=True):
    s = ("%+." + str(d) + "f%%") % (100 * x) if plus else ("%." + str(d) + "f%%") % (100 * x)
    return s.replace("-", "−")


def tf(x): return ("%.2f" % x).replace("-", "−")


def headline(k, v):
    if v["kind"] == "event":
        s = "每笔超出随手进场 %s（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    elif v["kind"] == "xsec":
        s = "扣成本后超出等权全市场 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    elif k == "D06":
        s = "扣成本后对沪深300 回归的超额 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    else:
        s = "择时超额 %s/年（t = %s）" % (pct(v["mean"]), tf(v["t"]))
    s += "；训练段 / 验证段 t %s / %s" % (tf(v["t_train"]), tf(v["t_val"]))
    if "shift_p" in v: s += "；平移检验 p = %.3f" % v["shift_p"]
    return s


def tag(k, v):
    if v["t"] <= -2: return "确认失败（显著为负）"
    if v["mean"] < 0: return "确认失败（为负）"
    if v["t_val"] < 0: return "确认失败（验证段为负）"
    return "确认失败（不显著）"


def fmtdict(k, v):
    f = {}
    for kk, x in v.items():
        if isinstance(x, float):
            if kk in ("t", "t_train", "t_val", "t_cost2", "t_cost0", "beta"): f[kk] = tf(x)
            elif kk == "shift_p": f[kk] = "%.3f" % x
            elif kk == "turnover": f[kk] = "%.0f" % x
            elif kk in ("win", "exposure"): f[kk] = pct(x, 0, False)
            elif kk in ("gross_on", "gross_day"): f[kk] = pct(x)
            else: f[kk] = pct(x)
    f["med"] = pct(v.get("med_net", 0))
    if "trades" in v: f["trades"] = str(int(v["trades"]))
    if v["kind"] != "event":
        for kk in ("mean", "mean_train", "mean_val", "mean_cost0"): f[kk] += "/年"
    for name, z in v["variants"].items():
        f["v_" + name] = pct(z["mean"]) + ("/年" if v["kind"] != "event" else "")
        f["v_t_" + name] = tf(z["t"])
    return f


def table(k, v):
    rows = []
    if v["kind"] == "event":
        rows += [("每笔超出随手进场（按进场日平均）", "**%s**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("每笔净收益（扣成本）", "平均 %s，中位数 %s" % (pct(v["net"]), pct(v["med_net"]))),
                 ("不扣成本 / 同期随手进场", "%s / %s" % (pct(v["gross"]), pct(v["bench"]))),
                 ("胜率（净收益 > 0）", pct(v["win"], 1, False)),
                 ("交易笔数 / 有交易的天数", "%d / %d" % (v["n"], v["days"]))]
    elif v["kind"] == "xsec":
        rows += [("扣成本后超出等权全市场", "**%s/年**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("扣成本后年化 / 等权全市场", "%s / %s" % (pct(v["ann"]), pct(v["bench_ann"]))),
                 ("最大回撤", pct(v["mdd"], 1)),
                 ("每年换手（单边）", "%.1f 倍" % v["turnover"])]
    else:
        rows += [("择时超额（对指数回归的截距）", "**%s/年**（t = %s）" % (pct(v["mean"]), tf(v["t"]))),
                 ("训练段 / 验证段", "%s（t %s）/ %s（t %s）" % (pct(v["mean_train"]), tf(v["t_train"]), pct(v["mean_val"]), tf(v["t_val"]))),
                 ("年化 / 一直持有", "%s / %s" % (pct(v["ann"]), pct(v["idx_ann"]))),
                 ("最大回撤 / 一直持有", "%s / %s" % (pct(v["mdd"], 1), pct(v["idx_mdd"], 1))),
                 ("平均仓位", pct(v["exposure"], 1, False))]
        if "shift_p" in v: rows.append(("平移检验", "p = %.3f" % v["shift_p"]))
    unit0 = "" if v["kind"] == "event" else "/年"
    rows.append(("不扣成本 / 成本翻倍", "%s%s（t %s）/ t %s" % (pct(v["mean_cost0"]), unit0, tf(v["t_cost0"]), tf(v["t_cost2"]))))
    unit = "" if v["kind"] == "event" else "/年"
    rows.append(("邻近变体", "；".join("%s %s%s（t %s）" % (n, pct(z["mean"]), unit, tf(z["t"])) for n, z in v["variants"].items())))
    return "| 项目 | 复核结果 |\n|---|---|\n" + "\n".join("| %s | %s |" % r for r in rows)


def method(v):
    if v["kind"] == "event":
        return ("明天开盘买、按持有期开盘卖（开盘涨停的买不进，开盘跌停或停牌的卖不出、顺延）。每笔交易扣成本后的收益，减去同一段时间（同样的开盘到开盘）全股票池等权的收益，叫“超出随手进场”。同一天进场的几笔先平均，"
                "再对每天的平均值算均值和 Newey-West 10 阶 t。")
    if v["kind"] == "xsec":
        return ("月末（或周末）收盘排序，下一个交易日开盘调仓，只做多一组、等权；停牌和开盘跌停的卖不出、开盘涨停的买不进。"
                "每天扣成本后的收益减去全股票池等权的收益，均值和 Newey-West 10 阶 t，年化按 244 天。")
    return (("中证1000" if v.get("code") == "sh000852" else "沪深300") + " 收盘点位，收盘出信号、按收盘成交，ETF 成本每边 0.05%。策略每天净收益对同一个指数每天收益回归的截距（年化 244 天），"
            "Newey-West 10 阶 t" + ("；平移检验：仓位序列循环平移 1000 次，p = 平移后截距不小于真实值的比例。" if v["kind"] == "index" and "shift_p" in v else "。"))


def reasons(k, v):
    f = fmtdict(k, v); lines = [s.format(**f) for s in META[k][3]]
    names = CRIT[v["kind"]]; c = v["criteria"]
    lines.append("按登记的标准：" + "；".join(("满足" if ok else "不满足") + "“" + n + "”" for n, ok in zip(names, c)) + "。")
    return "\n".join("%d. %s" % (i + 1, s) for i, s in enumerate(lines))


CMD = "```bash\ngit clone %s\ncd ashare_quantsplaybook_factors_failureprove\npip install numpy pandas\npy verify.py\n```" % REPO


def fname(k): return "%s_%s.md" % (k, META[k][0])


def report(k, v):
    no = int(k[1:])
    txt = ["# %d · %s · %s" % (78 + int(k[1:]), k, META[k][1]), "",
           "属于 [A股量化失败合集](%s)。来自A股第十一轮，总览见 [FAILURE_REPORT.md](../FAILURE_REPORT.md)。" % ARCH, "",
           "## 一句话结论", "", headline(k, v) + "。" + tag(k, v) + "。", "",
           "## 原始声称", "", "- 出处：" + META[k][2] + "参数照对方 notebook 和研报。", "",
           "## 复核方法", "",
           "- 被检验的规则：%s。" % META[k][1],
           "- 数据：chenditc/investment_data 的 qlib 格式日线（2026-12-01 版，`r11/dl11.py` 下载并核对 SHA-256），2010-01-01 到 2026-11-30，含已退市股票；训练段到 2018 年底。",
           "- 股票池：沪深主板、创业板、科创板，上市满 60 个交易日，当天有成交。T+1；开盘涨停买不进，开盘跌停或停牌卖不出、顺延。",
           "- 成本：每边佣金 0.025% + 滑点 0.10%，卖出加印花税（2023-08-28 起 0.05%，之前 0.10%）；指数类按 ETF 每边 0.05%。",
           "- 统计（%s）：%s" % (KIND_NAME[v["kind"]], method(v)),
           "- 规则、参数、通过标准在计算任何收益之前写进了[《事先登记_A股第十一轮》](../r11/事先登记_A股第十一轮.md)，SHA-256 在 [r1/登记哈希.txt](../r11/登记哈希.txt)。", "",
           "## 实际数字", "", table(k, v), "",
           "## 失败原因", "", reasons(k, v), "",
           "## 剩下的东西", "", REMAIN.get(k, "没有。" if v["t"] < 2 else "见上面的变体；没有达到登记的门槛。"), "",
           "## 复现命令", "", CMD, "",
           "## 已知缺陷 / 未验证部分", "",
           "- 没有 ST 标记：ST 股的涨跌停是 5%，这里按 10% 认，ST 股“开盘涨停买不进”会认漏。",
           "- 没有市值数据，不能控制市值；滑点 0.10% 是假设，没有考虑排队和容量。",
           EXTRA.get(k, ""),
           "- 原文大多做了市值、行业中性化，或者用多空组合、IC 来评价；这里没有市值和行业，只做多一组、和等权全市场比。这一轮登记的 8 条全部失败。",
           "- A股合集累计登记 86 个主检验（A01–K08），t 的门槛 3.2。", "", "不构成任何投资建议。", ""]
    return "\n".join(txt)


rows = []
os.makedirs(os.path.join(H, "reports"), exist_ok=True)
for k, v in R.items():
    if v["verdict"] != "失败": continue
    open(os.path.join(H, "reports", fname(k)), "w", encoding="utf-8").write(report(k, v))
    rows.append("| %d | %s | %s | %s | %s | [详情](reports/%s) |" % (78 + int(k[1:]), k, META[k][1], tag(k, v), headline(k, v), fname(k)))
TAB = "| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |\n|---|---|---|---|---|---|\n" + "\n".join(rows)
open(os.path.join(H, "r11", "table_rows.md"), "w", encoding="utf-8").write(TAB + "\n")
exp = {k: {"no": 78 + int(k[1:]), "value": v["mean"], "t": v["t"]} for k, v in R.items() if v["verdict"] == "失败"}
json.dump(exp, open(os.path.join(H, "expected.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("写了 %d 份档案" % len(R))
