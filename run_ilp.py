import argparse
import os
import sys

import m5
from m5.objects import (
    AddrRange,
    BiModeBP,
    Cache,
    DDR3_1600_8x8,
    DerivO3CPU,
    L2XBar,
    LocalBP,
    MemCtrl,
    Process,
    Root,
    SEWorkload,
    SrcClockDomain,
    System,
    SystemXBar,
    TournamentBP,
    VoltageDomain,
)


class L1ICache(Cache):
    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 4
    tgts_per_mshr = 16
    size = "32KiB"

    def connectCPU(self, cpu):
        self.cpu_side = cpu.icache_port

    def connectBus(self, bus):
        self.mem_side = bus.cpu_side_ports


class L1DCache(Cache):
    assoc = 2
    tag_latency = 2
    data_latency = 2
    response_latency = 2
    mshrs = 8
    tgts_per_mshr = 16
    size = "32KiB"

    def connectCPU(self, cpu):
        self.cpu_side = cpu.dcache_port

    def connectBus(self, bus):
        self.mem_side = bus.cpu_side_ports


class L2Cache(Cache):
    assoc = 8
    tag_latency = 8
    data_latency = 8
    response_latency = 8
    mshrs = 16
    tgts_per_mshr = 16
    size = "256KiB"

    def connectCPUSideBus(self, bus):
        self.cpu_side = bus.mem_side_ports

    def connectMemSideBus(self, bus):
        self.mem_side = bus.cpu_side_ports


def make_process(binary, arguments):
    if not os.path.exists(binary):
        raise FileNotFoundError(f"Binary not found: {binary}")
    proc = Process()
    proc.executable = binary
    proc.cmd = [binary] + arguments
    return proc


def build_system(args):
    system = System()
    system.clk_domain = SrcClockDomain()
    system.clk_domain.clock = args.clock
    system.clk_domain.voltage_domain = VoltageDomain()

    system.mem_mode = "timing"
    system.mem_ranges = [AddrRange(args.mem_size)]

    if args.num_threads > 1:
        system.multi_thread = True

    cpu = DerivO3CPU()
    cpu.numThreads = args.num_threads

    width = args.issue_width
    cpu.fetchWidth = width
    cpu.decodeWidth = width
    cpu.renameWidth = width
    cpu.dispatchWidth = width
    cpu.issueWidth = width
    cpu.wbWidth = width
    cpu.commitWidth = width

    system.cpu = cpu

    system.cpu.createInterruptController()

    system.membus = SystemXBar()

    system.cpu.icache_port = system.membus.cpu_side_ports
    system.cpu.dcache_port = system.membus.cpu_side_ports

    system.cpu.mmu.connectWalkerPorts(
        system.membus.cpu_side_ports,
        system.membus.cpu_side_ports,
    )

    system.system_port = system.membus.cpu_side_ports

    for intr in system.cpu.interrupts:
        intr.pio = system.membus.mem_side_ports
        intr.int_requestor = system.membus.cpu_side_ports
        intr.int_responder = system.membus.mem_side_ports

    system.mem_ctrl = MemCtrl()
    system.mem_ctrl.dram = DDR3_1600_8x8()
    system.mem_ctrl.dram.range = system.mem_ranges[0]
    system.mem_ctrl.port = system.membus.mem_side_ports

    if args.num_threads == 1:
        process = make_process(args.binary, args.args)
        system.workload = SEWorkload.init_compatible(args.binary)
        system.cpu.workload = process
    else:
        if not args.binary2:
            raise ValueError("SMT mode requires --binary2 for the second thread.")
        p1 = make_process(args.binary, args.args)
        p2 = make_process(args.binary2, args.args2)

        p1.pid = 100
        p2.pid = 101
        system.workload = SEWorkload.init_compatible(args.binary)
        system.cpu.workload = [p1, p2]

    system.cpu.createThreads()
    return system


def main():
    parser = argparse.ArgumentParser(description="gem5 ILP experiment driver")
    parser.add_argument("--binary", required=True, help="Path to the first Linux SE binary")
    parser.add_argument("--binary2", default="", help="Path to the second Linux SE binary for SMT")
    parser.add_argument("--args", nargs="*", default=[], help="Arguments for the first binary")
    parser.add_argument("--args2", nargs="*", default=[], help="Arguments for the second binary")
    parser.add_argument("--num-threads", type=int, default=1, choices=[1, 2], help="1 for single-thread, 2 for SMT")
    parser.add_argument(
        "--branch-predictor",
        choices=["default", "local", "tournament", "bimode"],
        default="default",
        help="Branch predictor to use for the O3 core",
    )
    parser.add_argument("--issue-width", type=int, default=1, help="Pipeline width for O3 issue/decode/commit stages")
    parser.add_argument("--clock", default="2GHz", help="CPU clock, e.g. 2GHz")
    parser.add_argument("--mem-size", default="512MiB", help="Physical memory size")
    parser.add_argument("--l1i-size", default="32KiB", help="L1 instruction cache size")
    parser.add_argument("--l1d-size", default="32KiB", help="L1 data cache size")
    parser.add_argument("--l2-size", default="256KiB", help="Unified L2 cache size")
    parser.add_argument("--max-ticks", type=int, default=0, help="Stop the simulation after this many ticks. 0 means run until exit.")
    args = parser.parse_args()

    if args.num_threads == 2 and args.issue_width < 2:
        print("Warning: SMT is more meaningful with issue width >= 2.", file=sys.stderr)

    system = build_system(args)
    root = Root(full_system=False, system=system)
    m5.instantiate()

    print("=== gem5 ILP experiment ===")
    print(f"binary1={args.binary}")
    if args.binary2:
        print(f"binary2={args.binary2}")
    print(f"threads={args.num_threads}")
    print(f"issue_width={args.issue_width}")
    print(f"branch_predictor={args.branch_predictor}")
    print("Starting simulation...")

    if args.max_ticks > 0:
        exit_event = m5.simulate(args.max_ticks)
    else:
        exit_event = m5.simulate()

    print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")


if __name__ in ("__m5_main__", "__main__"):
    main()