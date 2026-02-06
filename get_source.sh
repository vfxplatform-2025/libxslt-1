#!/bin/bash
set -e

VERSION=1.1.39
TAR_NAME=libxslt-${VERSION}.tar.xz
URL=https://download.gnome.org/sources/libxslt/1.1/${TAR_NAME}

mkdir -p source
cd source

if [ ! -f "$TAR_NAME" ]; then
    echo "⬇️ Downloading libxslt ${VERSION}"
    wget "$URL" -O "$TAR_NAME"
fi

if [ ! -d "libxslt-${VERSION}" ]; then
    echo "📦 Extracting..."
    tar -xJf "$TAR_NAME"
fi

echo "✅ libxslt source ready at source/libxslt-${VERSION}"

