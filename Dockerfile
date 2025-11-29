FROM python:3.12-slim

# X11, VNC, noVNC ve Qt için gerekli paketler
RUN apt-get update && apt-get install -y \
    xvfb \
    x11vnc \
    fluxbox \
    git \
    python3-numpy \
    libx11-xcb1 \
    libxcb1 \
    libxcb-xinerama0 \
    libxcb-icccm4 \
    libxcb-image0 \
    libxcb-keysyms1 \
    libxcb-randr0 \
    libxcb-render-util0 \
    libxcb-render0 \
    libxcb-shape0 \
    libxcb-sync1 \
    libxcb-xfixes0 \
    libxcb-xkb1 \
    libxkbcommon-x11-0 \
    libxkbcommon0 \
    libfontconfig1 \
    libdbus-1-3 \
    libgl1 \
    libglib2.0-0 \
    libgstreamer1.0-0 \
    libgstreamer-plugins-base1.0-0 \
    libxcomposite1 \
    libxcursor1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcairo2 \
    libcups2 \
    libdrm2 \
    libgbm1 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libxshmfence1 \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Çalışma dizini
WORKDIR /app

# Python bağımlılıklarını kopyala ve kur
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Uygulama kodunu kopyala
COPY src/ ./src/
COPY assets/ ./assets/

# Qt plugin path'ini ayarla
ENV QT_PLUGIN_PATH=/usr/local/lib/python3.12/site-packages/PyQt5/Qt5/plugins
ENV QT_QPA_PLATFORM=xcb
ENV DISPLAY=:1
# MESA/GLX uyarılarını bastır
ENV MESA_GL_VERSION_OVERRIDE=3.3
ENV LIBGL_ALWAYS_SOFTWARE=1
ENV GALLIUM_DRIVER=llvmpipe

# noVNC kurulumu
RUN git clone --depth 1 https://github.com/novnc/noVNC.git /opt/novnc && \
    git clone --depth 1 https://github.com/novnc/websockify.git /opt/novnc/utils/websockify && \
    ln -s /opt/novnc/vnc.html /opt/novnc/index.html && \
    pip install --no-cache-dir websockify

# VNC ve noVNC başlatma script'i (X11 varsa direkt, yoksa VNC)
RUN echo '#!/bin/bash\n\
# X11 socket kontrolü (Linux/WSL2)\n\
if [ -S /tmp/.X11-unix/X0 ] || [ -S /tmp/.X11-unix/X1 ]; then\n\
    # X11 var, direkt kullan\n\
    export DISPLAY=:0\n\
    echo "X11 bulundu, direkt GUI kullaniliyor"\n\
else\n\
    # X11 yok, VNC başlat (Windows için)\n\
    Xvfb :1 -screen 0 1024x768x24 &\n\
    export DISPLAY=:1\n\
    fluxbox &\n\
    x11vnc -display :1 -nopw -listen localhost -xkb -forever -shared -rfbport 5900 &\n\
    websockify --web=/opt/novnc 6080 localhost:5900 &\n\
    echo "========================================"\n\
    echo "X11 bulunamadi, VNC kullaniliyor"\n\
    echo "Browser\'dan acmak icin: http://localhost:6080"\n\
    echo "========================================"\n\
fi\n\
python src/cli.py setup\n\
python src/cli.py run\n\
' > /start.sh && chmod +x /start.sh

# VNC ve noVNC portları
EXPOSE 5900 6080

# Programı çalıştır
CMD ["/start.sh"]

