FROM debian:bookworm

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    live-build \
    debootstrap \
    squashfs-tools \
    xorriso \
    isolinux \
    syslinux-efi \
    grub-pc-bin \
    grub-efi-amd64-bin \
    mtools \
    dosfstools \
    librsvg2-bin \
    rsync \
    ca-certificates \
    curl \
    git \
    cmake \
    gcc \
    meson \
    ninja-build \
    pkg-config \
    libconfig-dev \
    libdbus-1-dev \
    libegl-dev \
    libev-dev \
    libgl-dev \
    libepoxy-dev \
    libpcre2-dev \
    libpixman-1-dev \
    libx11-dev \
    libx11-xcb-dev \
    libxext-dev \
    libxcb1-dev \
    libxcb-composite0-dev \
    libxcb-damage0-dev \
    libxcb-ewmh-dev \
    libxcb-glx0-dev \
    libxcb-icccm4-dev \
    libxcb-image0-dev \
    libxcb-keysyms1-dev \
    libxcb-present-dev \
    libxcb-randr0-dev \
    libxcb-render0-dev \
    libxcb-render-util0-dev \
    libxcb-shape0-dev \
    libxcb-sync-dev \
    libxcb-util-dev \
    libxcb-xfixes0-dev \
    libxcb-xinerama0-dev \
    uthash-dev \
    libmarco-private2 \
    make \
    intltool \
    xsltproc \
    libxml2-dev \
    libstartup-notification0-dev \
    libxcomposite-dev \
    libxdamage-dev \
    libxfixes-dev \
    libxrandr-dev \
    libxi-dev \
    libxinerama-dev \
    libxcursor-dev \
    libice-dev \
    libsm-dev \
    libpng-dev \
    libjpeg62-turbo-dev \
    libglu1-mesa-dev \
    compiz-dev \
    compiz-bcop \
    libdecoration0-dev \
    libtool \
    gettext \
    librsvg2-dev \
    libxslt1-dev \
    valac \
    libbamf3-dev \
    libdbusmenu-gtk3-dev \
    libgee-0.8-dev \
    libgnome-menu-3-dev \
    patch \
    libmarco-dev \
    libwnck-3-dev \
    libgtk-3-dev \
    libcairo2-dev \
    libpango1.0-dev \
    libxrender-dev \
    libdbus-glib-1-dev \
    python3 \
    xvfb \
    xauth \
    && mkdir -p /tmp/picom-src \
    && curl -fsSL https://github.com/yshui/picom/archive/refs/tags/v12.5.tar.gz | tar -xz -C /tmp/picom-src --strip-components=1 \
    && cd /tmp/picom-src \
    && meson setup --buildtype=release -Dwith_docs=false build \
    && ninja -C build \
    && install -Dm755 build/src/picom /opt/picom-v12/picom \
    && /opt/picom-v12/picom --version \
    && ldd /opt/picom-v12/picom \
    && rm -rf /tmp/picom-src /var/lib/apt/lists/*

COPY scripts/patch-gwd-nos.py /tmp/patch-gwd-nos.py
RUN sed -i 's/\r$//' /tmp/patch-gwd-nos.py \
    && mkdir -p /tmp/compiz-src /tmp/gwd-stage \
    && curl -fsSL http://deb.debian.org/debian/pool/main/c/compiz/compiz_0.8.18.orig.tar.xz | tar -xJ -C /tmp/compiz-src --strip-components=1 \
    && python3 /tmp/patch-gwd-nos.py /tmp/compiz-src/gtk-window-decorator/gtk-window-decorator.c \
    && cd /tmp/compiz-src \
    && ./configure --prefix=/usr --disable-static --with-gtk=3.0 --enable-gtk --enable-marco --libdir=/usr/lib/x86_64-linux-gnu \
    && make -C libdecoration -j"$(nproc)" \
    && make -C gtk-window-decorator -j"$(nproc)" \
    && make -C libdecoration install DESTDIR=/tmp/gwd-stage \
    && make -C gtk-window-decorator install-exec DESTDIR=/tmp/gwd-stage \
    && install -Dm755 /tmp/gwd-stage/usr/bin/gtk-window-decorator /opt/nos-gwd/gtk-window-decorator \
    && LD_LIBRARY_PATH=/tmp/gwd-stage/usr/lib/x86_64-linux-gnu ldd /opt/nos-gwd/gtk-window-decorator \
    && LD_LIBRARY_PATH=/tmp/gwd-stage/usr/lib/x86_64-linux-gnu xvfb-run -a /opt/nos-gwd/gtk-window-decorator --help \
    && rm -rf /tmp/compiz-src /tmp/gwd-stage /tmp/patch-gwd-nos.py

COPY scripts/patch-compiz-anim-nos.py /tmp/patch-compiz-anim-nos.py
RUN sed -i 's/\r$//' /tmp/patch-compiz-anim-nos.py \
    && mkdir -p /tmp/compiz-plugins-src \
    && curl -fsSL http://deb.debian.org/debian/pool/main/c/compiz-plugins-main/compiz-plugins-main_0.8.18.orig.tar.xz | tar -xJ -C /tmp/compiz-plugins-src --strip-components=1 \
    && python3 /tmp/patch-compiz-anim-nos.py /tmp/compiz-plugins-src \
    && cd /tmp/compiz-plugins-src \
    && ./configure --prefix=/usr --libdir=/usr/lib --disable-jpeg \
    && make -C src/animation -j"$(nproc)" \
    && install -Dm644 src/animation/.libs/libanimation.so /opt/nos-compiz/libanimation.so \
    && strip --strip-unneeded /opt/nos-compiz/libanimation.so \
    && nm -D /opt/nos-compiz/libanimation.so | grep -q getCompPluginInfo20070830 \
    && ldd /opt/nos-compiz/libanimation.so \
    && rm -rf /tmp/compiz-plugins-src /tmp/patch-compiz-anim-nos.py

COPY scripts/patch-plank-nos.py /tmp/patch-plank-nos.py
RUN sed -i 's/\r$//' /tmp/patch-plank-nos.py \
    && mkdir -p /tmp/plank-src /tmp/plank-deb \
    && curl -fsSL https://deb.debian.org/debian/pool/main/p/plank/plank_0.11.89.orig.tar.xz | tar -xJ -C /tmp/plank-src --strip-components=1 \
    && curl -fsSL https://deb.debian.org/debian/pool/main/p/plank/plank_0.11.89-4.debian.tar.xz | tar -xJ -C /tmp/plank-deb \
    && cd /tmp/plank-src \
    && patch -p1 < /tmp/plank-deb/debian/patches/0001_changed-plank-positioning-according-to-workarea.patch \
    && patch -p1 < /tmp/plank-deb/debian/patches/0002_fix_disappearing_dock_items.patch \
    && python3 /tmp/patch-plank-nos.py lib/Items/FileDockItem.vala \
    && touch lib/Items/FileDockItem.vala \
    && rm -f lib/libplank_la_vala.stamp lib/plank_internal_la_vala.stamp \
    && ./configure --prefix=/usr --libdir=/usr/lib/x86_64-linux-gnu --disable-static --enable-barriers --enable-dbusmenu --disable-docs --disable-headless-tests \
    && make -C data -j"$(nproc)" \
    && make -C lib -j"$(nproc)" \
    && install -Dm644 lib/.libs/libplank.so.1.0.0 /opt/nos-plank/libplank.so.1.0.0 \
    && strip --strip-unneeded /opt/nos-plank/libplank.so.1.0.0 \
    && nm -D /opt/nos-plank/libplank.so.1.0.0 | grep -q plank_file_dock_item_get_type \
    && rm -rf /tmp/plank-src /tmp/plank-deb /tmp/patch-plank-nos.py

COPY config/includes.chroot/etc/skel/.config/picom/picom-v12.conf /tmp/picom-v12.conf
COPY config/includes.chroot/usr/share/themes/NOS-Dark /usr/share/themes/NOS-Dark
RUN sed -i 's/\r$//' /tmp/picom-v12.conf /usr/share/themes/NOS-Dark/metacity-1/metacity-theme-1.xml \
    && xvfb-run -a /opt/picom-v12/picom --config /tmp/picom-v12.conf --backend xrender --diagnostics \
    && xvfb-run -a python3 -c 'import ctypes; gtk=ctypes.CDLL("libgtk-3.so.0"); gtk.gtk_init(None, None); m=ctypes.CDLL("libmarco-private.so.2"); m.meta_theme_set_current.argtypes=[ctypes.c_char_p, ctypes.c_int]; m.meta_theme_get_current.restype=ctypes.c_void_p; m.meta_theme_set_current(b"NOS-Dark", 1); cur=m.meta_theme_get_current(); print("[NOS] libmarco-private.so.2 verified NOS-Dark:", hex(cur or 0)); assert cur, "libmarco rejected NOS-Dark!"' \
    && rm -rf /tmp/picom-v12.conf /usr/share/themes/NOS-Dark

WORKDIR /workspace
ENTRYPOINT ["bash", "/workspace/build.sh"]
