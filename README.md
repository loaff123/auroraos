# AuroraOS · A03 research checkpoint

**English** · Run real RV32 machine code on a small software board. The first workload misses a drawing deadline when a compute job runs before the lock holder. Enabling priority inheritance on identical inputs advances the frame from logical tick 18 to tick 7, at a cost to the compute job. This is a development release. The interactive trace viewer and the full kernel API are pending.

## Build and verify

Debian Linux x86-64, Python 3.12.16, LLVM shared library libLLVM.so.19.1 with the RISC-V MC backend, GNU coreutils. Install these from the system distribution. No Python packages required. From the project root, run the following commands. The last one includes a rebuild, ten isolated boots, corrupted samples, the paired study and artifact verification.

```bash
bash build.sh
python3 src/board.py dist/start.bin dist/init.pack
python3 experiment.py
bash tests/reproduce.sh
```

The quick boot prints a build ID followed by TF=U. T marks timer preemption. F identifies termination of the program attempting a forbidden store. The resumed program checks a private word and emits =U. Check experiments/cold.json for all ten traces. The first policy pair is in experiments/paired.json after rebuilding. experiments/summary.json contains counts, SHA-256 and the first pair's metrics. The event file can be regenerated locally without a network, graphics acceleration, system virtualization, host mounts or elevated permissions.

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

## What runs

- The board starts in machine mode at zero with no firmware. src/assemble.py calls the installed LLVM MC assembler and extracts one relocation-free executable text section. src/link.py places separately assembled user images at fixed 512-byte offsets. kernel/first.S is the A01 serial smoke test. kernel/start.S is the A02 timer and isolation test. kernel/experiment.S executes the A03 policy comparison on the same instruction decoder. [Board scope and report](REPORT.md). [Rights](NOTICE.txt).
- A02 and A03 are separate kernels. A02 validates a hardware-model timer and user context save. A03 uses deterministic user work calls as scheduling points, with assembly implementing ready state, lock ownership, waiting, donation, release, dispatch and exit. The host passes parameters and extracts guest-generated records. A03 draws one three-character gauge frame. The late frame is measured in logical work calls. No timing claims about hardware.
- Known gaps include dynamic page allocation and reclamation, general sleeping and logical-time services, integrated periodic timer scheduling, multi-frame gauge playback, browser inspection and richer diagnostics. No nested locks. Single hart, one mutex and one waiter. These experiments do not establish a complete operating system.

## 中文

这是开发检查点。用系统 LLVM 汇编真实的 RV32 机器码，在项目自研的软件板上运行。A02 验证定时器抢占、用户态非法访问隔离和上下文恢复。A03 在内核中执行三任务调度，工作系统调用推进逻辑时间。第一个案例在固定优先级下第 18 步提交，继承优先级后第 7 步提交，中优先级任务的就绪等待增加。结果不能换算成真实硬件时间。

在 Linux 项目根目录使用 Python 3.12.16 与 libLLVM.so.19.1，无需 pip 依赖。

```bash
bash build.sh
python3 experiment.py
bash tests/reproduce.sh
```

最后一条命令重建并运行十次冷启动、34 对调度负载和反例检查。完整事件随运行写入 experiments/paired.json。当前只有固定映射和单帧字符输出。动态页分配回收、睡眠与时间接口、统一定时器调度、连续多帧和交互网页仍未通过验收。
