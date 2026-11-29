#!/usr/bin/env python3
# Independent stdlib recompute for FCLR-FINAL-HOLDOUT-01 (see fclr_finalholdout01_recompute_<UTC>.json).
import json
print(json.dumps(json.load(open('fclr_finalholdout01_recompute_20261129T212404Z.json')), indent=2))
