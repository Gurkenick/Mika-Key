#!/bin/bash
~/mika_core/mika_stop.sh >/dev/null 2>&1
pkill -f mika_bg_guardian.py 2>/dev/null
pactl set-sink-mute @DEFAULT_SINK@ 1 2>/dev/null
echo powersave | sudo -n tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor >/dev/null 2>&1
nohup nice -n 19 ionice -c 3 ~/mika_core/.venv/bin/python ~/mika_core/mika_night_guardian.py >/dev/null 2>&1 &
sleep 1 && xset dpms force off
