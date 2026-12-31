#!/bin/sh
set -e
cd "$(dirname "$0")"
rm -rf build dist; mkdir -p build/app build/wheels dist
curl -sfL "https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz" -o build/py.tgz
echo "51ce1061f62891598a63d3adefd55d4e6381ac82f2d2dbc7fe352511789831da  build/py.tgz" | sha256sum -c
tar xzf build/py.tgz -C build/app
SP=build/app/python/Lib/site-packages
pip download -q -d build/wheels --no-deps --platform win_amd64 --python-version 3.12 --only-binary=:all: \
  pywebview==5.4 pythonnet==3.2.1 clr_loader==0.3.1 cffi==2.1.1 pycparser==3.12 bottle==0.13.5 typing_extensions==4.16.0
pip download -q -d build/wheels --no-deps --no-binary=:all: proxy_tools==0.1.0
mkdir -p $SP
for w in build/wheels/*.whl; do unzip -qo "$w" -d $SP; done
tar xzf build/wheels/proxy_tools-0.1.0.tar.gz -C build/wheels && cp -r build/wheels/proxy_tools-0.1.0/proxy_tools $SP/
cp -r src/* config.json build/app/
makensis -V2 installer.nsi
