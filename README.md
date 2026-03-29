# Assignment 4 Part 2

The focus is on four experiments:

1. Basic single-issue O3 pipeline
2. Branch prediction comparison
3. Superscalar multiple-issue comparison
4. SMT on one O3 core with two simultaneous workloads

## Package contents

- `configs/my_configs/run_ilp.py`  
  Main gem5 configuration script.
- `scripts/parse_stats.py`  
  Extracts throughput and average cycles per instruction from `m5out/stats.txt`.
- `scripts/run_examples.sh`  
  Example gem5 commands for all required experiments.
- `scripts/collect_o3_trace.sh`  
  Runs gem5 with `O3PipeView` tracing enabled.
- `workloads/hello.c`  
  Simple hello-world program.
- `workloads/branchy.c`  
  Branch-heavy workload.
- `workloads/ilp_mix.c`  
  Integer workload with multiple independent instruction chains.
- `workloads/memory_mix.c`  
  Memory-oriented workload.
- `workloads/Makefile`  
  Builds Linux x86-64 static binaries with a cross compiler.
- `workloads/Dockerfile.workloads`  
  Optional Docker path for building the workloads on systems without a local x86-64 cross compiler.

## Step 1: Build the workloads

From the `workloads` directory:
```bash
docker build --platform linux/amd64 -t ilp-workloads .
docker run --platform linux/amd64 --rm -v "$PWD:/src" ilp-workloads

```

The output binaries are written into `workloads/bin/`.

## Step 2: Run the baseline pipeline experiment

A simple single-issue O3 pipeline:
```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/hello \
  --issue-width 1 \
```

## Step 3: Run the branch prediction comparison

```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/branchy \
  --issue-width 1 \
  --max-ticks 20000000000
```

## Step 4: Run the superscalar comparison

Single-issue:
```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/ilp_mix \
  --issue-width 1 \
  --max-ticks 20000000000
```

Wider superscalar:
```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/ilp_mix \
  --issue-width 4 \
  --max-ticks 20000000000
```

A memory-oriented comparison:
```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/memory_mix \
  --issue-width 1 \
  --max-ticks 20000000000
```

```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/memory_mix \
  --issue-width 4 \
  --max-ticks 20000000000
```

## Step 5: Run SMT

Run two workloads simultaneously on one SMT-enabled core:
```bash
./build/X86/gem5.opt configs/my_configs/run_ilp.py \
  --binary workloads/bin/branchy \
  --binary2 workloads/bin/ilp_mix \
  --num-threads 2 \
  --issue-width 2 \
  --max-ticks 20000000000
```

## Step 6: Collect throughput and average instruction latency

After each run:
```bash
python3 scripts/parse_stats.py m5out/stats.txt
```

## Step 7: Generate a pipeline visualization

```bash
bash scripts/collect_o3_trace.sh /path/to/gem5/build/X86/gem5.opt workloads/bin/branchy
less -r pipeview.out
```

