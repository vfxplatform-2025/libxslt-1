# rezbuild.py
# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess

def run_cmd(cmd, cwd=None):
    print(f"[RUN] {cmd}")
    subprocess.run(cmd, shell=True, cwd=cwd, check=True)

def clean_dir(path):
    """
    path 안의 모든 항목을 삭제하되,
    *.rxt 마커 파일은 보존합니다.
    """
    if os.path.isdir(path):
        print(f"[CLEAN] Cleaning directory: {path}")
        for name in os.listdir(path):
            p = os.path.join(path, name)
            # build.rxt 같은 마커는 보존
            if os.path.isfile(p) and p.endswith(".rxt"):
                print(f"🔒 Preserving marker: {p}")
                continue
            # 나머지는 삭제
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                try:
                    os.remove(p)
                except Exception as e:
                    print(f"⚠️ Failed to remove {p}: {e}")

def ensure_source(version, source_path):
    """
    libxslt 소스 디렉터리가 없으면 get_source.sh 로 받아오고,
    기존 configure 흔적이 있으면 distclean을 수행합니다.
    """
    src = os.path.join(source_path, "source", f"libxslt-{version}")
    if not os.path.isdir(src):
        print(f"🔁 Source missing: {src}, running get_source.sh")
        run_cmd(f"bash {os.path.join(source_path, 'get_source.sh')}", cwd=source_path)
    else:
        print(f"✅ Source present: {src}")
    # 이전 configure 잔해 제거
    print(f"[CLEAN] Running distclean in source: {src}")
    subprocess.run("make distclean", shell=True, cwd=src, check=False)
    return src

def copy_package_py(source_path, install_path):
    pkg = os.path.join(source_path, "package.py")
    if os.path.isfile(pkg):
        dst = os.path.join(install_path, "package.py")
        print(f"📄 Copying package.py → {dst}")
        shutil.copy(pkg, dst)

def copy_license(src_dir, install_path):
    for fname in ("COPYING", "LICENSE", "LICENSE.md"):
        lic = os.path.join(src_dir, fname)
        if os.path.isfile(lic):
            dst = os.path.join(install_path, "LICENSE")
            print(f"📄 Copying {fname} → {dst}")
            shutil.copy(lic, dst)
            break

def rewrite_paths(path, old_prefix, new_prefix):
    if not os.path.isfile(path):
        return
    data = open(path, "r", encoding="utf-8").read()
    if old_prefix in data:
        new_data = data.replace(old_prefix, new_prefix)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_data)
        print(f"✂ Rewriting paths in {path}: {old_prefix} → {new_prefix}")

def write_build_marker(build_path):
    marker = os.path.join(build_path, "build.rxt")
    print(f"📝 Touching build marker: {marker}")
    open(marker, "a").close()

def build(source_path, build_path, install_path, targets):
    version     = os.environ.get("REZ_BUILD_PROJECT_VERSION", "1.1.39")
    src_dir     = ensure_source(version, source_path)
    zlib_prefix = "/core/Linux/APPZ/packages/zlib/1.2.13"
    xml2_prefix = "/core/Linux/APPZ/packages/libxml2/2.11.7"

    # install 단계에서만 override
    if "install" in targets:
        install_root = f"/core/Linux/APPZ/packages/libxslt/{version}"
        clean_dir(install_root)
    else:
        install_root = install_path

    # build 디렉터리 클린 & 준비
    clean_dir(build_path)
    os.makedirs(build_path, exist_ok=True)
    os.chdir(build_path)

    # 의존성 경로 설정
    os.environ["PKG_CONFIG_PATH"] = (
        f"{xml2_prefix}/lib/pkgconfig:"
        f"{zlib_prefix}/lib/pkgconfig:"
        + os.environ.get("PKG_CONFIG_PATH", "")
    )
    os.environ["LDFLAGS"] = (
        f"-L{xml2_prefix}/lib -L{zlib_prefix}/lib "
        + os.environ.get("LDFLAGS", "")
    )
    os.environ["CPPFLAGS"] = (
        f"-I{xml2_prefix}/include -I{zlib_prefix}/include "
        + os.environ.get("CPPFLAGS", "")
    )

    # Configure 단계: Python 바인딩 제외 (--without-python)
    run_cmd(
        f"{src_dir}/configure "
        f"--prefix={install_root} "
        f"--with-libxml-prefix={xml2_prefix} "
        f"--without-python"
    )
    # 빌드
    run_cmd("make -j$(nproc)")
    # 테스트는 생략 (make check 제거)

    # Install & 후처리
    if "install" in targets:
        run_cmd("make install")
        copy_license(src_dir, install_root)
        copy_package_py(source_path, install_root)

        old = "/home/m83/packages"
        new = "/core/Linux/APPZ/packages"
        # xslt-config, .pc, .la 파일 경로 보정
        paths = [os.path.join(install_root, "bin", "xslt-config")]
        pcdir = os.path.join(install_root, "lib", "pkgconfig")
        if os.path.isdir(pcdir):
            paths += [os.path.join(pcdir, f) for f in os.listdir(pcdir) if f.endswith(".pc")]
        libdir = os.path.join(install_root, "lib")
        paths += [os.path.join(libdir, f) for f in os.listdir(libdir) if f.endswith(".la")]
        for p in paths:
            rewrite_paths(p, old, new)

        # build.rxt 마커 생성
        write_build_marker(build_path)

    print(f"✅ libxslt {version} build & install completed.")

if __name__ == "__main__":
    build(
        source_path  = os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path   = os.environ["REZ_BUILD_PATH"],
        install_path = os.environ["REZ_BUILD_INSTALL_PATH"],
        targets      = sys.argv[1:]
    )

