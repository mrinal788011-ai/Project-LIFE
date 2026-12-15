 # Revision benchmark recheck — 15 December 2026

Source: life/revision_trial.py, commit 4cb8aef806a36b812f429dca21ebec289569e8ac. Copied fetched source into temporary local directory and executed these commands. Raw stdout:

```
$ git hash-object revision_trial.py
f50a8ad3dd574054ae6bf88e1b1f12e56f35ea3a
$ python --version
Python 3.13.5
$ python revision_trial.py
recall [0.84, 0.065, 0.7925]
recent [0.84, 0.1, 0.8325]
q [0.84, 0.0625, 0.5775]
```

Exit code 0; source blob matches GitHub. All nine aggregates match historical log. This is reproduction, not independent statistical replication; same seeds and same code. No held-out claims. Prior art verified against author publication record and institutional proceedings metadata: https://doi.org/10.1007/978-3-642-24412-4_16. No files outside paper/ modified in repository.
