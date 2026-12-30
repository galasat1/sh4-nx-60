#!/bin/bash
# build_sh4_wsl.sh : build sh4-nx.nro co LSFG. Log ~/sh4_lsfg/build.log
F=~/sh4_lsfg/ff/opt/devkitpro/portlibs/switch
sed -i "s#/opt/devkitpro/portlibs/switch#$F#g; s#$HOME/sh4_lsfg/ff$HOME/sh4_lsfg/ff#$HOME/sh4_lsfg/ff#g" $F/lib/pkgconfig/lib{av,sw,post}*.pc
export DEVKITPRO=/opt/devkitpro PATH=/opt/devkitpro/devkitA64/bin:/opt/devkitpro/tools/bin:/opt/devkitpro/portlibs/switch/bin:$PATH PKG_CONFIG_PATH=$F/lib/pkgconfig
cd ~/sh4_lsfg/src
cat > ~/sh4_lsfg/pkgcfg <<E
#!/bin/bash
export PKG_CONFIG_PATH=$F/lib/pkgconfig PKG_CONFIG_LIBDIR=/opt/devkitpro/portlibs/switch/lib/pkgconfig PKG_CONFIG_SYSROOT_DIR=
exec pkg-config --static "\$@"
E
chmod +x ~/sh4_lsfg/pkgcfg
cmake -DPKG_CONFIG_EXECUTABLE=$HOME/sh4_lsfg/pkgcfg -S . -B build/switch -G Ninja -DCMAKE_TOOLCHAIN_FILE=$DEVKITPRO/cmake/Switch.cmake -DCMAKE_BUILD_TYPE=Release || { echo CONFIG_LOI; exit 1; }
cmake --build build/switch -j ${JOBS:-6} -- -k 20 && { ls -la build/switch/*.nro; echo BUILD_XONG; } || echo BUILD_LOI