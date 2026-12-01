# src

`karma_repro.py` turns the Snowset slice into per-user demand series (warehouses as users, per-second summed memoryUsed, common or per-user scaling to a mean of 10 slices) and runs the authors' strict, max-min and Karma allocators on them. The allocators are imported from the simulator clone at commit 7312070; no simulator code is copied here. `ROOT` is an absolute path to this laptop's checkout and must be changed on another machine.
