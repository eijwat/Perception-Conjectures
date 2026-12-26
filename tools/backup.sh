#!/bin/bash
# DISK02(正)→ DISK03(写し)。--delete は使わない。
set -e
for d in DISK02 DISK03; do mountpoint -q /run/media/deephp/$d || { echo "$d がマウントされていません"; exit 1; }; done
# video/ は元が87番にあるので二重には写さない(出どころは docs/video_sources.md)
rsync -a --exclude /video/ --exclude /models/flyvis_gpu/ --exclude /literature/sintel/SintelDataSet/ /run/media/deephp/DISK02/perception-conjectures/ /run/media/deephp/DISK03/perception-conjectures/
rsync -a --exclude data --exclude ".venv*" /home/deephp/Claude/Perception-Conjectures/ /run/media/deephp/DISK03/perception-conjectures/_repo_copy/
echo BACKUP_DONE
