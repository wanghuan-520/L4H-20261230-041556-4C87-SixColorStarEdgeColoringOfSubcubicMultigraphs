# Reproduce the certificate

The statement and proof are in [audit.md](audit.md). Run these commands from this directory using a C++20 compiler and Python 3.

```sh
c++ -std=c++20 -O2 template_solver.cpp -o /tmp/lean4human-k4-templates
/tmp/lean4human-k4-templates > /tmp/lean4human-k4-templates.json
cmp templates.json /tmp/lean4human-k4-templates.json
python3 verify_templates.py
python3 verify_long_arm_closure.py
python3 verify_lifted.py
python3 check_sharpness.py
```

The closure checker is the same independently implemented checker previously contributed by this account in the linked theta package. The mathematical proof calls the closure result for unrestricted arm length. The full-lift script checks selected complete instances as a regression.
