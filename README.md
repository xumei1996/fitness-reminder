# Fitness Reminder 🏋️‍♂️

7×24小时自动健身提醒系统，基于 GitHub Actions + Server酱，每天按时推送训练计划到微信。

## 功能

- **每日3次提醒**，覆盖完整训练周期
- 根据星期几自动推送对应训练计划（力量A/B/C + 休息日）
- 通过 Server酱 推送到微信，免费稳定

## 提醒时间

| 北京时间 | 类型 | 内容 |
|---------|------|------|
| 08:00 | 每日目标 | 步数/饮水/蛋白质目标打卡 |
| 18:00 | 训练提醒 | 当天完整训练计划（热身+训练+有氧+注意事项） |
| 21:00 | 晚间复盘 | 训练完成情况自检 |

## 每周训练安排

| 星期 | 训练内容 |
|------|---------|
| 周一 | 🔴 力量A（全身） |
| 周二 | 🔵 力量B（全身） |
| 周三 | 🟡 休息/主动恢复 |
| 周四 | 🟢 力量C（全身） |
| 周五 | 🔴 力量A重复 |
| 周六 | 🔵 力量B重复 |
| 周日 | 🟡 完全休息 |

## 配置步骤

### 1. 获取 Server酱 SendKey

1. 访问 [sct.ftqq.com](https://sct.ftqq.com)
2. 微信扫码登录
3. 点击「SendKey」菜单，复制你的专属 Key

### 2. 配置仓库 Secret

1. 进入仓库 **Settings → Secrets and variables → Actions**
2. 点击 **New repository secret**
3. Name 填 `SERVERCHAN_KEY`
4. Secret 填你的 SendKey
5. 保存

### 3. 启用 Actions

1. 进入仓库 **Actions** 标签页
2. 如果有提示，点击 **I understand my workflows, go ahead and enable them**
3. workflow 会按计划自动运行

### 4. 手动测试

在 Actions 页面选择「健身提醒」workflow，点击 **Run workflow**，选择提醒类型即可手动触发测试。

## 每日健康目标

| 项目 | 目标 |
|------|------|
| 步数 | ≥8000步 |
| 饮水 | 2.5-3L |
| 蛋白质 | ≥150g |

## 文件结构

```
fitness-reminder/
├── .github/
│   └── workflows/
│       └── fitness-reminder.yml   # GitHub Actions 工作流
├── reminder.py                     # 提醒脚本（生成消息+推送）
├── training_plan.json              # 训练计划数据
└── README.md
```

## 本地测试

```bash
# 设置环境变量（测试用）
export SERVERCHAN_KEY="your_sendkey"
export REMIND_TYPE="workout"  # workout / daily / summary

# 运行
python3 reminder.py
```
