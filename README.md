# libxslt 1.1.39 (Major v1)

VFX Platform 2025 compatible build package for libxslt.

## Package Information

- **Package Name**: libxslt
- **Version**: 1.1.39
- **Major Version**: 1
- **Repository**: vfxplatform-2025/libxslt-1
- **Description**: XSLT C library developed for the GNOME project

## Build Instructions

```bash
rez-build -i
```

## Package Structure

```
libxslt/
├── 1.1.39/
│   ├── package.py      # Rez package configuration
│   ├── rezbuild.py     # Build script
│   ├── get_source.sh   # Source download script (if applicable)
│   └── README.md       # This file
```

## Installation

When built with `install` target, installs to: `/core/Linux/APPZ/packages/libxslt/1.1.39`

## Version Strategy

This repository contains **Major Version 1** of libxslt. Different major versions are maintained in separate repositories:

- Major v1: `vfxplatform-2025/libxslt-1`

## VFX Platform 2025

This package is part of the VFX Platform 2025 initiative, ensuring compatibility across the VFX industry standard software stack.
