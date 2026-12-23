# Bauumgebung mit glibc 2.34: Die Pakete laufen damit auf allen Distributionen ab etwa 2022.
FROM quay.io/pypa/manylinux_2_34_x86_64
RUN dnf install -y -q --setopt=tsflags= nasm squashfs-tools xz \
    libxcb libX11-xcb xcb-util xcb-util-cursor xcb-util-image xcb-util-keysyms xcb-util-renderutil xcb-util-wm \
    libxkbcommon libxkbcommon-x11 libwayland-client libwayland-cursor \
    mesa-libGL mesa-libEGL fontconfig dbus-libs glib2 krb5-libs \
 && dnf reinstall -y -q --setopt=tsflags= libxcb libX11-common
