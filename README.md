# 实验项目：启动、测试与故障检查

这份说明介绍如何用 PyCharm 启动 oTree，以及怎样检查实验页面和四种 Stage 2 条件。

## 0. 解决 PyCharm 的 `untrusted` 和 `No Python interpreter` 问题

当前项目已经有一个虚拟环境，位置是：

```text
C:\Users\JSDYZ\courses\experiment\.venv\Scripts\python.exe
```

### 第一步：信任项目目录

PyCharm 顶部如果显示 **Project is untrusted**，请手动点击 **Trust Project**，然后确认弹窗。只有在确认项目代码可信时才应执行这一步；这是 PyCharm 的安全保护，不是 Python 报错。

如果顶部提示条已经消失，可以跳过这一步。若找不到按钮，也可以在 **File > Settings > Appearance & Behavior > System Settings > Project > Trusted Locations** 中把下面的项目目录加入可信位置：

```text
C:\Users\JSDYZ\courses\experiment
```

之后重新打开项目或重启 PyCharm。

### 第二步：设置 Python Interpreter

1. 打开 **File > Settings**。
2. 进入 **Project: experiment > Python Interpreter**。
3. 点击解释器下拉框右侧的添加/设置按钮，选择 **Add Local Interpreter** 或 **Show All**。
4. 选择 **Existing environment**。
5. 指定这个文件：

   ```text
   C:\Users\JSDYZ\courses\experiment\.venv\Scripts\python.exe
   ```

6. 点击 **OK**，再点击 **Apply > OK**。

如果列表仍然为空，先关闭 Settings，确认已经完成上面的 **Trust Project**，再重新打开设置。也可以在右下角 Python Interpreter 的提示处点击 **Add Interpreter**，选择同一个 `python.exe`。

### 第三步：让 Terminal 显示并自动使用 venv

打开 **File > Settings > Tools > Terminal**，确认 **Activate virtualenv** 已勾选。关闭当前 Terminal 标签页，再新建一个 Terminal。正常情况下，命令提示符前面会显示：

```text
(.venv) PS C:\Users\JSDYZ\courses\experiment>
```

如果没有显示 `(.venv)`，可以在 PyCharm Terminal 中手动运行：

```powershell
.\.venv\Scripts\Activate.ps1
```

如果 PowerShell 阻止脚本执行，不需要修改系统安全策略，直接使用虚拟环境中的 Python 运行命令即可：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m otree devserver
```

验证当前解释器是否正确：

```powershell
python -c "import sys; print(sys.executable)"
```

输出应包含：

```text
C:\Users\JSDYZ\courses\experiment\.venv\Scripts\python.exe
```


## 1. 在 PyCharm 打开项目

1. 在 PyCharm 中打开 `C:\Users\JSDYZ\courses\experiment`。
2. 打开 PyCharm 的 Terminal（终端），确认当前目录是这个项目文件夹。
3. 如果项目还没有 `.venv` 环境，在终端运行：

   ```powershell
   py -3.13 -m venv .venv
   ```

4. 安装项目需要的包：

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   这一步不能省略。即使终端前面已经显示 `(.venv)`，也可能还没有安装 oTree；此时直接输入 `otree devserver` 会出现“otree is not recognized”。

5. 在 PyCharm 的 Python Interpreter 设置中选择项目里的 `.venv\Scripts\python.exe`。

如果电脑没有 `py -3.13` 命令，可在 PyCharm 的 Interpreter 设置中选择已安装的 Python 3.13，并用它创建项目虚拟环境。

## 2. 启动本地实验

每次启动实验前，在 PyCharm Terminal 中激活虚拟环境，再启动 oTree：

```powershell
.\.venv\Scripts\Activate.ps1
otree devserver
```

注意：`devserver` 后面不要加反斜杠。正确写法是 `otree devserver`，不是 `otree devserver\`。

如果虚拟环境已经激活但仍然提示找不到 `otree`，先安装依赖：

```powershell
python -m pip install -r requirements.txt
```

然后再次运行：

```powershell
otree devserver
```

也可以直接使用虚拟环境中的 oTree 可执行文件：

```powershell
.\.venv\Scripts\otree.exe devserver
```

保持这个终端窗口运行，然后在浏览器打开：

```text
http://localhost:8000
```

选择 **Demo**，再选择 **risk_bargaining**。Demo 会创建 8 个演示参与者的链接。测试时把这些链接分别放在多个浏览器标签页或窗口中使用；每个参与者都要完成当前页面，才能进入后续页面。


## 3. 怎样覆盖四种 Stage 2 条件

演示人数在 `settings.py` 中设为 8，仅用于本地 Demo。8 人组成 4 对，能覆盖以下四种条件各一对：

| 条件 | 代币分配 | Stage 2 页面 |
| --- | --- | --- |
| T1 | 双方各 50 | 休息 5 分钟 |
| T2 | 一人 80、一人 20，随机决定谁拿哪份 | 休息 5 分钟 |
| T3 | 双方各 50 | 打字任务 |
| T4 | 一人 80、一人 20，随机决定谁拿哪份 | 打字任务 |

Stage 1 中每人独立投资 0–100 代币；成功时得到安全保留额加上 2.5 倍风险投资，失败时只得到安全保留额，两种结果各有 50% 概率。Stage 1 完成后，系统按个人投资选择从高到低排序，并将高风险选择者与低风险选择者配成一对；同一选择的先后顺序随机打散。处理条件再随机分配，并尽量让四种条件的组数相同。每个 session 的参与人数可按实际需要设置，不固定为 160；由于参与者两人一组，人数必须是偶数。真实实验 session 的人数在 oTree 管理页面创建 session 时填写，和这里的 8 人 Demo 设置无关。

## 4. 判断是否运行正常

### 快速检查

在 PyCharm Terminal 中运行：

```powershell
.\.venv\Scripts\python.exe -m compileall -q settings.py risk_bargaining
```

如果命令没有报错并回到提示符，Python 语法检查通过。然后启动 `otree devserver`：

- 终端没有出现启动错误；
- `http://localhost:8000` 能打开 oTree 页面；
- **Demo** 能创建 `risk_bargaining` 演示 session；
- 页面没有模板错误或服务器错误提示。

这些只能证明程序启动并能打开页面；要确认实验流程，需要继续做下面的完整检查。

### 完整流程检查

用 8 个演示参与者链接完成一次实验，并确认：

1. 每位参与者都能用滑块提交个人 Stage 1 投资选择，并看到安全保留额与项目成功时的金额。
2. 系统将投资选择较高者与较低者配成一对；四对参与者分别看到 T1、T2、T3、T4 条件。
3. T1/T2 页面进入五分钟休息；计时结束后可以继续。T3/T4 页面要求输入 15 段、每段 52 个字符的相同字符串；粘贴关闭，输入错误时须按 Backspace 更正。
4. T2 中 80 代币角色在高风险与低风险选择者之间随机分配，并在可行时尽量各占一半；T4 中较快完成打字者获得 80 代币，另一人获得 20 代币。
5. 每对参与者完成私下提议后，同时开始三分钟聊天和谈判。双方滑块选择并确认相同金额时，使用该金额。
6. 三分钟结束时若双方没有确认相同金额，电脑随机选取 0–100 的整数，并使用该金额。
7. 结果页显示 Stage 1 个人收益、最终投资、Stage 3 小组收益，以及被随机选作付款的阶段和个人收益。

休息组的倒计时需要等满 5 分钟，这属于设计规定。完成 Demo 不会证明随机收益的概率分布在统计上精确为 50/50；该概率由代码中的随机抽取规则实现。

## 5. 常见问题

- **PowerShell 提示找不到 `otree`：** 确认终端前面有 `(.venv)`，运行 `python -m pip install -r requirements.txt` 安装依赖；启动时使用 `otree devserver`，不要在末尾加 `\`。如果仍找不到命令，使用 `.\.venv\Scripts\otree.exe devserver`。
- **端口 8000 已被占用：** 先找到并停止另一个仍在运行的 oTree 开发服务器，再启动本项目。
- **页面停在等待界面：** 这是多人实验的正常现象。检查同组伙伴（或 Stage 1 全体参与者）是否也已提交页面。
- **四种条件没有全部出现：** 用 8 人 Demo 完整创建一个新 session。4 人 Demo 只有两对，不能覆盖四种条件。

## 实验页面说明

所有受试者页面使用简单英文说明。各阶段有统一的响应式样式；Stage 2 分组页、休息页和打字页按处理条件分别显示，后续提议、谈判和结果页也会显示参与者所在条件。



