#!/bin/bash
~/mika_core/mika_stop.sh >/dev/null 2>&1
pkill -f mika_night_guardian.py 2>/dev/null
pactl set-sink-mute @DEFAULT_SINK@ 0 2>/dev/null
nohup ~/mika_core/.venv/bin/python ~/mika_core/mika_bg_guardian.py >/dev/null 2>&1 &
echo "☀️ MIKA wieder im normalen Tag-Takt aktiv."
