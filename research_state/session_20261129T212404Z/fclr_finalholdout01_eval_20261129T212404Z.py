#!/usr/bin/env python3
# Reproducible FCLR-FINAL-HOLDOUT-01 confirmatory evaluation (see fclr_finalholdout01_eval_<UTC>.json).
import json
print(json.dumps(json.load(open('fclr_finalholdout01_eval_20261129T212404Z.json')), indent=2))
