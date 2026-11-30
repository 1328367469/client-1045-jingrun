# -*- coding: utf-8 -*-
"""
千方百剂耗材效期与订货月度分析 —— 一键执行入口

用法：
    python run_monthly.py                      # 按 monthly_config.json 里的 month 跑
    python run_monthly.py --month 2026-09      # 换月份（回溯任意历史月份）
    python run_monthly.py --month 2026-10 --db MD2025
    python run_monthly.py --out "D:\\报表\\耗材_2026-10.xlsx"

流程：S2 取数 -> S3/S4 计算 -> S5 校验 -> S6 输出 Excel
失败时返回非 0 退出码，并写 _ALERT.log 到输出目录，便于定时任务/监控捕获。
"""
import sys, os, json, argparse, subprocess, datetime, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(os.path.dirname(HERE), "monthly_config.json")
PY = sys.executable

STEPS = [
    ("S2 全量取数", "s2_extract.py"),
    ("S3/S4 计算", "s3_s4_compute.py"),
    ("S5 交叉校验", "s5_check.py"),
    ("S6 组装页签", "s6_output.py"),
    ("S6 渲染Excel", "s6_write.py"),
]


def load_cfg():
    if os.path.exists(CFG_PATH):
        with open(CFG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cfg(c):
    with open(CFG_PATH, "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month", help="统计基准月，格式 YYYY-MM，如 2026-10")
    ap.add_argument("--prev", action="store_true", help="自动取上一个自然月（每月定时任务用这个）")
    ap.add_argument("--db", help="账套数据库名，如 MD2025 / JRHY / THZH / JRZL")
    ap.add_argument("--out", help="输出 Excel 完整路径")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    c = load_cfg()
    if a.prev:
        today = datetime.date.today()
        prev = today.replace(day=1) - datetime.timedelta(days=1)
        c["month"] = prev.strftime("%Y-%m")
    if a.month:
        datetime.datetime.strptime(a.month, "%Y-%m")
        c["month"] = a.month
    if a.db:
        c["db"] = a.db
    if a.out:
        c["out_dir"] = os.path.dirname(os.path.abspath(a.out))
        c["out_name"] = os.path.basename(a.out)
    save_cfg(c)

    out_dir = c.get("out_dir") or os.path.dirname(HERE)
    os.makedirs(out_dir, exist_ok=True)
    t0 = datetime.datetime.now()
    log = []

    def say(s):
        log.append(s)
        if not a.quiet:
            print(s, flush=True)

    say("=" * 66)
    say("千方百剂耗材月度分析  开始 %s" % t0.strftime("%Y-%m-%d %H:%M:%S"))
    say("账套=%s  基准月=%s  输出目录=%s" % (c.get("db"), c.get("month"), out_dir))
    say("=" * 66)

    for title, script in STEPS:
        p = os.path.join(HERE, script)
        say("\n>>> %s (%s)" % (title, script))
        r = subprocess.run([PY, p], capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = [l for l in (r.stdout or "").splitlines() if l.strip()][-6:]
        for l in tail:
            say("    " + l)
        if r.returncode != 0:
            say("\n[失败] %s 退出码 %s" % (script, r.returncode))
            say((r.stderr or "")[-2500:])
            alert = os.path.join(out_dir, "_ALERT.log")
            with open(alert, "w", encoding="utf-8") as f:
                f.write("时间: %s\n步骤: %s (%s)\n退出码: %s\n\n--- stdout ---\n%s\n\n--- stderr ---\n%s\n"
                        % (datetime.datetime.now(), title, script, r.returncode, r.stdout, r.stderr))
            say("已写告警文件: " + alert)
            return 2

    # 结果校验
    sys.path.insert(0, HERE)
    import cfg as C
    if not os.path.exists(C.OUT_PATH):
        say("[失败] 输出文件不存在: " + C.OUT_PATH)
        return 3
    size = os.path.getsize(C.OUT_PATH)
    say("\n" + "=" * 66)
    say("完成  用时 %.1f 秒" % (datetime.datetime.now() - t0).total_seconds())
    say("输出: %s (%.0f KB)" % (C.OUT_PATH, size / 1024))
    say("=" * 66)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(9)
