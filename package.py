# package.py
# -*- coding: utf-8 -*-
name        = "libxslt"
version     = "1.1.39"
authors     = ["Daniel Veillard"]
description = "XSLT C library developed for the GNOME project"

requires = [
    "libxml2-2.11.7",
    "zlib-1.2.13",
]

build_requires = [
    "gcc-11.5.0",
]

build_command = 'python {root}/rezbuild.py {install}'

def commands():
    # 바이너리 검색 경로
    env.PATH.prepend("{root}/bin")
    # 런타임 라이브러리 로딩
    env.LD_LIBRARY_PATH.prepend("{root}/lib")
    # pkg-config 검색 경로
    env.PKG_CONFIG_PATH.prepend("{root}/lib/pkgconfig")
