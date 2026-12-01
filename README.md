# ashare_quantsplaybook_factors_failureprove

**QuantsPlaybook 复现的 8 个券商量价选股因子（上影线、理想振幅、凸显性、低振幅动量、价量双收敛、特质波动率、高质量动量、价量相关）：A股第十一轮，全部失败。** 属于 [A股量化失败合集 ashare-failure-archive](https://github.com/runningshark/ashare-failure-archive)。

| # | 编号 | 规则 | 结论 | 关键数字 | 档案 |
|---|---|---|---|---|---|
| 79 | K01 | 上影线波动：标准化上影线的 20 日标准差，每月买最低的 10% | 确认失败（显著为负） | 扣成本后超出等权全市场 −3.29%/年（t = −2.13）；训练段 / 验证段 t −1.55 / −1.56 | [详情](reports/K01_upper_shadow_std.md) |
| 80 | K02 | 理想振幅：过去 20 天高价日的平均振幅减低价日的平均振幅，每月买最低的 10% | 确认失败（不显著） | 扣成本后超出等权全市场 +1.49%/年（t = 0.81）；训练段 / 验证段 t 0.76 / 0.38 | [详情](reports/K02_ideal_amplitude.md) |
| 81 | K03 | 凸显性 STR：凸显理论权重和日收益的协方差，每月买最低的 10% | 确认失败（验证段为负） | 扣成本后超出等权全市场 +0.20%/年（t = 0.11）；训练段 / 验证段 t 0.65 / −0.51 | [详情](reports/K03_salience_str.md) |
| 82 | K04 | 低振幅动量：过去 120 天振幅最低的一半日子的收益相加，每月买最高的 10% | 确认失败（为负） | 扣成本后超出等权全市场 −0.64%/年（t = −0.30）；训练段 / 验证段 t 0.49 / −1.08 | [详情](reports/K04_low_amplitude_momentum.md) |
| 83 | K05 | 价量双收敛：价格均线和成交量均线越收敛越好，每月买最高的 10% | 确认失败（为负） | 扣成本后超出等权全市场 −2.48%/年（t = −0.90）；训练段 / 验证段 t −0.84 / −0.38 | [详情](reports/K05_price_volume_convergence.md) |
| 84 | K06 | 特质波动率：过去 20 天个股对市场回归的残差波动，每月买最低的 10% | 确认失败（不显著） | 扣成本后超出等权全市场 +1.36%/年（t = 0.61）；训练段 / 验证段 t 0.69 / 0.14 | [详情](reports/K06_idiosyncratic_volatility.md) |
| 85 | K07 | 高质量动量：60 日涨跌幅 ÷ 60 日波动，每月买最高的 10% | 确认失败（显著为负） | 扣成本后超出等权全市场 −13.44%/年（t = −3.84）；训练段 / 验证段 t −3.11 / −2.38 | [详情](reports/K07_risk_adjusted_momentum.md) |
| 86 | K08 | 日频价量相关：过去 20 天收盘价和成交量的相关系数，每月买最低的 10% | 确认失败（不显著） | 扣成本后超出等权全市场 +0.83%/年（t = 0.39）；训练段 / 验证段 t 0.10 / 0.55 | [详情](reports/K08_daily_price_volume_corr.md) |

- 总览：[FAILURE_REPORT.md](FAILURE_REPORT.md)；档案：[reports/](reports/)；登记和代码在 `r11/`（引擎沿用前几轮）
- 数据约 570 MB，不随仓库转发，`py verify.py` 第一次运行时自动下载固定版本并核对 SHA-256

```bash
git clone https://github.com/runningshark/ashare_quantsplaybook_factors_failureprove
cd ashare_quantsplaybook_factors_failureprove
pip install numpy pandas
py verify.py
```

不构成任何投资建议。
