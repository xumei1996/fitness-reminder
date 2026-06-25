#!/usr/bin/env python3
"""
健身提醒脚本
根据当前星期几读取训练计划，生成提醒消息，通过Server酱推送到微信。
"""

import json
import os
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta

# 服务器时区 UTC+8
CN_TIMEZONE = timezone(timedelta(hours=8))

# 星期映射
WEEKDAY_MAP = {
    0: "monday",    # 周一
    1: "tuesday",   # 周二
    2: "wednesday", # 周三
    3: "thursday",  # 周四
    4: "friday",    # 周五
    5: "saturday",  # 周六
    6: "sunday"     # 周日
}

WEEKDAY_CN = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

# 提醒类型（从环境变量读取，决定推送哪种提醒）
# workout: 训练提醒（含完整训练计划）
# daily: 每日目标提醒（步数/饮水/蛋白质）
# summary: 晚间打卡提醒
REMIND_TYPE = os.environ.get("REMIND_TYPE", "workout")


def load_plan():
    """加载训练计划"""
    plan_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "training_plan.json")
    with open(plan_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_today_key():
    """获取今天对应的计划key"""
    now = datetime.now(CN_TIMEZONE)
    weekday = now.weekday()
    return WEEKDAY_MAP[weekday], weekday


def build_workout_message(plan):
    """构建训练提醒消息"""
    today_key, weekday = get_today_key()
    today_plan = plan[today_key]
    today_cn = WEEKDAY_CN[weekday]

    title = f"{today_cn} | {today_plan['title']}"

    lines = []
    lines.append(today_plan["title"])
    lines.append("")

    # 每日目标
    daily = plan["daily_goals"]
    lines.append("📋 每日目标：")
    lines.append(f"  • 步数 {daily['steps']}")
    lines.append(f"  • 饮水 {daily['water']}")
    lines.append(f"  • 蛋白质 {daily['protein']}")
    lines.append("")

    # 热身
    if today_plan["warmup"]:
        lines.append("🔥 热身（5分钟）：")
        for item in today_plan["warmup"]:
            lines.append(f"  • {item}")
        lines.append("")

    # 正式训练
    if today_plan["exercises"]:
        lines.append("💪 正式训练：")
        lines.append(f"  {'动作':<14} {'组数':<10} {'器材':<12} {'休息'}")
        lines.append(f"  {'─'*14} {'─'*10} {'─'*12} {'─'*6}")
        for ex in today_plan["exercises"]:
            lines.append(f"  {ex['name']:<12} {ex['sets']:<10} {ex['equipment']:<12} {ex['rest']}")
        lines.append("")

    # 有氧
    if today_plan["cardio"]:
        lines.append(f"🏃 有氧：{today_plan['cardio']}")
        lines.append("")

    # 注意事项
    if today_plan["tips"]:
        lines.append("⚠️ 注意事项：")
        for tip in today_plan["tips"]:
            lines.append(f"  • {tip}")
        lines.append("")

    lines.append("加油！保持自律，你是最棒的！")

    return title, "\n".join(lines)


def build_daily_message(plan):
    """构建每日目标提醒消息"""
    today_key, weekday = get_today_key()
    today_cn = WEEKDAY_CN[weekday]
    daily = plan["daily_goals"]

    title = f"{today_cn} | 📋 每日目标打卡"

    lines = []
    lines.append("📋 今日健康目标打卡")
    lines.append("")
    lines.append(f"✅ 步数目标：{daily['steps']}")
    lines.append(f"✅ 饮水目标：{daily['water']}")
    lines.append(f"✅ 蛋白质目标：{daily['protein']}")
    lines.append("")
    lines.append("现在检查一下进度：")
    lines.append("  • 步数达标了吗？没的话起来走走")
    lines.append("  • 水喝够了吗？没的话现在喝一杯")
    lines.append("  • 蛋白质够吗？安排个鸡蛋/鸡胸肉")
    lines.append("")
    lines.append("坚持就是胜利 💪")

    return title, "\n".join(lines)


def build_summary_message(plan):
    """构建晚间总结提醒消息"""
    today_key, weekday = get_today_key()
    today_plan = plan[today_key]
    today_cn = WEEKDAY_CN[weekday]

    title = f"{today_cn} | 📝 今日训练复盘"

    lines = []
    lines.append("📝 今日训练复盘")
    lines.append("")
    lines.append(f"今日计划：{today_plan['title']}")
    lines.append("")
    lines.append("完成情况自检：")

    if today_plan["exercises"]:
        for ex in today_plan["exercises"]:
            lines.append(f"  ☐ {ex['name']} {ex['sets']}")
    else:
        lines.append("  ☐ 休息日，注意主动恢复")
        lines.append("  ☐ 散步/拉伸做了吗？")

    lines.append("")
    lines.append("  ☐ 步数达标 ≥8000步？")
    lines.append("  ☐ 饮水达标 2.5-3L？")
    lines.append("  ☐ 蛋白质达标 ≥150g？")
    lines.append("")
    lines.append("记录今天的完成情况，明天继续加油！🔥")

    return title, "\n".join(lines)


def send_serverchan(title, content, sendkey):
    """通过Server酱推送消息到微信"""
    if not sendkey:
        print("⚠️ 未配置 SERVERCHAN_KEY，跳过推送")
        print(f"标题：{title}")
        print(f"内容：\n{content}")
        return False

    url = f"https://sctapi.ftqq.com/{sendkey}.send"
    data = urllib.parse.urlencode({
        "title": title,
        "desp": content
    }).encode("utf-8")

    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("code") == 0:
                print(f"✅ 推送成功：{title}")
                return True
            else:
                print(f"❌ 推送失败：{result}")
                return False
    except Exception as e:
        print(f"❌ 推送异常：{e}")
        return False


def main():
    plan = load_plan()

    if REMIND_TYPE == "daily":
        title, content = build_daily_message(plan)
    elif REMIND_TYPE == "summary":
        title, content = build_summary_message(plan)
    else:
        title, content = build_workout_message(plan)

    print(f"=== 提醒类型: {REMIND_TYPE} ===")
    print(f"标题: {title}")
    print(f"内容:\n{content}")
    print("=== 开始推送 ===")

    sendkey = os.environ.get("SERVERCHAN_KEY", "")
    success = send_serverchan(title, content, sendkey)

    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
