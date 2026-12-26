# AuroraOS · Deadline lab

[Open the verified A04 replay](https://loaff123.github.io/auroraos/)

A user-mode gauge stalls while a logger holds a mutex. Open the A04 replay, select frame **03** and switch from **Fixed** to **Inheritance**. At deadline 11 the fixed run still shows the previous character. The paired run has submitted the third character at tick 10. Switch back and press Play to see it finally arrive at tick 19. Use the arrow keys to inspect individual ticks. Try load 31 as a control. Expand the inspector for trap PCs and a downloadable pair.

## Reproduce on Linux

Install Python 3.12, libLLVM.so.19.1 with RISC-V MC, GNU binutils and coreutils from the OS distribution. Versions are recorded in deps/runtime.lock. There are no pip packages for the core. Run these commands from the repository root with Python assertions enabled.

```bash
bash build.sh
python3 live.py boot
bash tests/reproduce.sh
python3 build.py
```

The first two commands are the quick boot. The third rebuilds all four milestones, checks the images and raw logs, boots the integrated guest ten times in fresh processes, checks negative controls, repeats all 34 load pairs and builds the viewer. A single boot is capped at 250000 simulated steps and the A04 batch at 90 seconds. The last command independently regenerates dist/auroraos/index.html and dist/auroraos-pages.zip from experiments/live.json. Open the HTML directly. A browser replays four recorded pairs. The CLI executes the RV32 instructions. The optional command below repeats the suite with the cloud image's Qt and Slicer fixture. It uses an ephemeral loopback subpath and requires the directory layout in tests/qt.sh.

```bash
bash tests/reproduce.sh --browser
```

```mermaid
flowchart TD
  K[Kernel assembly] --> L[LLVM MC]
  U[Separate user assembly] --> L
  L --> I[Flat kernel image]
  L --> P[Read-only user pack]
  I --> S[RV32 software board]
  P --> S
  S --> B[Guest event buffer]
  S --> T[Serial output]
  B --> V[Independent validator]
```

[A04 methods, outcomes and failures](A04.md) · [Software board and prior experiments](REPORT.md) · [Rights](NOTICE.txt)

No firmware, QEMU, hardware virtualization or GPU required. This is a single-hart teaching subset with banked user memory, one lock and a logical clock. The included board is the simulator. The assembly guest handles scheduling, allocation, sleep, wake, faults and frame submission. The 34 pairs produced 65 late frames under fixed priorities and 12 with inheritance. No inference about hardware timing.

## 中文

打开 A04 回放，选择第 03 帧。固定优先级下，第 11 个逻辑时钟已到截止时间，计算任务仍在运行，绘图任务正等待记录任务持有的锁。切换到优先级继承，同一帧已于第 10 个时钟提交。切回原策略，点击播放可看到第 19 个时钟才提交。方向键逐步查看，负载 31 是无竞争对照。展开明细可查看源码位置、串口字符和下载配对记录。

在 Linux 安装 Python 3.12、带 RISC-V 汇编器的 libLLVM.so.19.1、GNU binutils 和 coreutils。核心无需 pip。依赖版本见 deps/runtime.lock。在项目根目录依次执行构建、快速启动、完整验证和展示包重建。

```bash
bash build.sh
python3 live.py boot
bash tests/reproduce.sh
python3 build.py
```

直接打开 dist/auroraos/index.html。静态包是 dist/auroraos-pages.zip。网页离线回放四对内核实测记录。命令行在自研软件板执行真实 RV32 指令。可选浏览器验证使用 tests/qt.sh 指定的云端 Qt 和 Slicer 环境。

```bash
bash tests/reproduce.sh --browser
```

同一内核负责时钟抢占、页分配回收、用户隔离、睡眠唤醒、互斥锁和绘图提交。限单核、单锁、单等待者，采用分区式用户地址空间。十次冷启动一致。34 对负载每种策略各提交 272 帧，分别超期 65 和 12 帧。默认案例计算任务的就绪等待从 0 增到 2。逻辑时钟不代表硬件耗时。完整方法、失败样本和边界见 A04.md 与 REPORT.md。
