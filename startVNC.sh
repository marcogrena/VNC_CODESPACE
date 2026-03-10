# Imposta XDG_RUNTIME_DIR se non è già configurato
if [ -z "$XDG_RUNTIME_DIR" ]; then
    mkdir -p /tmp/runtime-root
    chmod 700 /tmp/runtime-root
    export XDG_RUNTIME_DIR=/tmp/runtime-root
fi

# Avvia il server X virtuale
Xvfb :1 -screen 0 1024x768x16 &
export DISPLAY=:1
# Avvia fluxbox (window manager leggero)
fluxbox &
# Avvia x11vnc
x11vnc -display :1 -nopw -listen localhost -xkb &
# Avvia noVNC (bridge tra VNC e browser)
/usr/share/novnc/utils/novnc_proxy --vnc localhost:5900 --listen 6080 &

#mostra link per connessione noVNC
https://glowing-pancake-6rvrj4jwxp7f5rqr-6080.app.github.dev/vnc.html?host=glowing-pancake-6rvrj4jwxp7f5rqr-6080.app.github.dev&port=443