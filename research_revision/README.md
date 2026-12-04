# SproutQ research revision work in progress

Run from the project root:

    python research_revision/scripts/preliminary.py

This executes the existing continuous PuLP/CBC solver on archived copies of the two local instances. Outputs are results/raw/lp_preliminary.csv and per-instance JSON; environment.json records versions, commit and working-tree status. Re-running overwrites preliminary outputs. No application source was modified.

These are smoke runs only. Independent full-precision feasibility validation, scaling, ablations, capacity extension and QAOA are not yet implemented. Do not use these preliminary rows as a completed reviewer response. See REPOSITORY_AUDIT.md and EXPERIMENT_PLAN.md.
