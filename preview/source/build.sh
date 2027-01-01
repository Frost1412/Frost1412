#!/usr/bin/env bash
# Dựng lại 27 ảnh SVG vào images/metaphor và trang preview/index.html (dưới 10 giây).
# Cần: pip install -r requirements.txt
# Số liệu của lịch nằm trong mf/live.json, do GitHub Action (.github/scripts/update_stats.py) cập nhật.
# Đổi nền: python grounds.py <tên>   (các tên nằm trong JOBS của grounds.py)
cd "$(dirname "$0")/mf" || exit 1
P=${PYTHON:-python}
printf '%s\n' header.py menu.py journal.py "quests.py title" "quests.py 0" "quests.py 1" "quests.py 2" "quests.py 3" "quests.py 4" side.py arch.py "cal.py calendar" "cal.py stats" | xargs -P 6 -I{} sh -c "$P {}"
$P ../make.py
