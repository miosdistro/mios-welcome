#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PACKAGE=mios-bienvenido
VERSION=${VERSION:-2.0.0}
ARCH=all
OUTPUT_DIR=${OUTPUT_DIR:-"$ROOT/dist"}

case "$VERSION" in
    ""|*[!0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.+~-]*)
        printf 'Versión Debian no válida: %s\n' "$VERSION" >&2
        exit 1
        ;;
esac

case "$OUTPUT_DIR" in
    /*) ;;
    *) OUTPUT_DIR="$ROOT/$OUTPUT_DIR" ;;
esac

for tool in ar tar gzip install; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        printf 'Falta la herramienta requerida: %s\n' "$tool" >&2
        exit 1
    fi
done

if [ ! -f "$ROOT/mios_bienvenido.py" ] || [ ! -d "$ROOT/assets" ]; then
    printf 'Se requieren mios_bienvenido.py y la carpeta assets/.\n' >&2
    exit 1
fi

for asset in logo.png performance.png desktop.png youtube.png instagram.png mastodon.png telegram.png website.png; do
    if [ ! -f "$ROOT/assets/$asset" ]; then
        printf 'Falta el recurso requerido: assets/%s\n' "$asset" >&2
        exit 1
    fi
done

WORK_DIR=$(mktemp -d "${TMPDIR:-/tmp}/mios-bienvenido-deb.XXXXXX")
trap 'rm -rf "$WORK_DIR"' EXIT HUP INT TERM

STAGE="$WORK_DIR/package"
CONTROL_DIR="$STAGE/DEBIAN"
ROOTFS="$STAGE/root"
OUTPUT="$OUTPUT_DIR/${PACKAGE}_${VERSION}_${ARCH}.deb"

install -d \
    "$CONTROL_DIR" \
    "$ROOTFS/usr/bin" \
    "$ROOTFS/usr/lib/$PACKAGE/assets" \
    "$ROOTFS/usr/share/applications" \
    "$ROOTFS/usr/share/icons/hicolor/256x256/apps"

sed "s/@VERSION@/$VERSION/" "$ROOT/packaging/control.in" > "$CONTROL_DIR/control"
install -m 0755 "$ROOT/mios_bienvenido.py" \
    "$ROOTFS/usr/lib/$PACKAGE/mios_bienvenido.py"
cp -a "$ROOT/assets/." "$ROOTFS/usr/lib/$PACKAGE/assets/"
install -m 0755 "$ROOT/packaging/launcher" "$ROOTFS/usr/bin/$PACKAGE"
install -m 0644 "$ROOT/packaging/$PACKAGE.desktop" \
    "$ROOTFS/usr/share/applications/$PACKAGE.desktop"
install -m 0644 "$ROOT/assets/logo.png" \
    "$ROOTFS/usr/share/icons/hicolor/256x256/apps/$PACKAGE.png"

mkdir -p "$OUTPUT_DIR"
rm -f "$OUTPUT"

if command -v dpkg-deb >/dev/null 2>&1; then
    dpkg-deb --build --root-owner-group "$STAGE" "$OUTPUT"
else
    SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-0}
    (
        cd "$CONTROL_DIR"
        tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 \
            --numeric-owner -cf - .
    ) | gzip -n > "$WORK_DIR/control.tar.gz"
    (
        cd "$ROOTFS"
        tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 \
            --numeric-owner -cf - .
    ) | gzip -n > "$WORK_DIR/data.tar.gz"
    printf '2.0\n' > "$WORK_DIR/debian-binary"
    (
        cd "$WORK_DIR"
        ar cr "$OUTPUT" debian-binary control.tar.gz data.tar.gz
    )
fi

if command -v dpkg-deb >/dev/null 2>&1; then
    dpkg-deb --info "$OUTPUT"
else
    ar t "$OUTPUT"
    gzip -t < "$WORK_DIR/control.tar.gz"
    gzip -t < "$WORK_DIR/data.tar.gz"
fi

printf 'Paquete creado: %s\n' "$OUTPUT"