#!/bin/bash
if [ -f ~/mika_core/mika_bg.pid ]; then
    kill -TERM $(cat ~/mika_core/mika_bg.pid) 2>/dev/null
    rm -f ~/mika_core/mika_bg.pid
    echo "🛑 MIKA Hintergrund-Dienst sauber gestoppt."
else
    echo "ℹ️  Kein aktiver MIKA Hintergrund-Dienst gefunden."
fi
