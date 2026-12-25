export PYTHONDONTWRITEBYTECODE=1 SC01_CONDS=grey
PY="nice -n 15 $HOME/claude-fishtron-3090/venv/bin/python"
SC01_LOOK=".106 .3333 .50 .8165" $PY tune.py tuning_look.csv 3-24-48-96 1000 1e-3 0 0 910001
SC01_LOOK=".106 .3333 .50 .8165" $PY tune.py tuning_look.csv 3-48-96-192 1000 1e-3 0 0 910001
