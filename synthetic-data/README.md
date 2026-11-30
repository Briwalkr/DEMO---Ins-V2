# Synthetic data

- [generators](generators/): source code for deterministic synthetic generation.
- [configuration](configuration/): versioned seeds, scale, distributions, and
  scenario parameters; never secrets.
- [validation](validation/): generation-specific quality checks.

No generator or runtime has been selected yet. When introduced, document the
exact generation and validation commands here.

Generation must use a recorded seed and explicit reference dates rather than
uncontrolled randomness or the current clock. Preserve shared identifiers and
referential integrity across domains. Do not derive demo records from real
people or production extracts.

Write bulk output to the ignored `generated/` or `output/` directory, or approved
external storage. Do not put generated data inside workspace sync roots.
Small, explicitly synthetic test fixtures may be versioned alongside tests.

A release records the generator revision, seed, complete configuration, and
validation evidence so a reset can reproduce the intended demo state.
