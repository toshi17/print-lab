FROM debian:trixie-slim

COPY --chmod=755 bambu-studio /usr/local/bin/bambu-studio

ENV BAMBU_RESOURCES=/opt/bambu-studio/resources \
    XDG_CACHE_HOME=/tmp/print-lab-cache \
    XDG_CONFIG_HOME=/tmp/print-lab-config

WORKDIR /workspace/print-lab

# Keep installation in one layer for Docker storage drivers that copy each layer.
RUN --mount=type=secret,id=build_ca set -eux; \
    if [ -f /run/secrets/build_ca ]; then export CURL_CA_BUNDLE=/run/secrets/build_ca; fi; \
    apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates curl git squashfs-tools \
        python3 python3-pil \
        libwebkit2gtk-4.1-0 libhidapi-hidraw0 libgstreamer-plugins-base1.0-0 \
        libegl1 libgles2 libgl1-mesa-dri mesa-vulkan-drivers \
    && rm -rf /var/lib/apt/lists/*; \
    asset=solidcraft-cli-0.53.0-linux-x86_64; \
    curl --fail --location --retry 3 --output /tmp/solidcraft.tar.gz \
        "https://github.com/tangency-labs/solidcraft/releases/download/v0.53.0/${asset}.tar.gz"; \
    echo '7431509bd9d964dd952c09aed3409335933bad82e632e98ae2eccb96ff9a4ec4  /tmp/solidcraft.tar.gz' | sha256sum -c -; \
    tar -xzf /tmp/solidcraft.tar.gz --strip-components=1 -C /usr/local/bin "${asset}/solidcraft-cli"; \
    rm /tmp/solidcraft.tar.gz; \
    curl --fail --location --retry 3 --output /tmp/bambu.AppImage \
        'https://github.com/bambulab/BambuStudio/releases/download/v02.09.02.62/BambuStudio_ubu24-v02.09.02.62-20261124164959.AppImage'; \
    echo '01a9d25179df6495ecb3d402628232b31a10cff1f8991f052988383adf680eea  /tmp/bambu.AppImage' | sha256sum -c -; \
    chmod +x /tmp/bambu.AppImage; \
    offset=$(/tmp/bambu.AppImage --appimage-offset); \
    unsquashfs -no-progress -processors 1 -offset "$offset" -dest /opt/bambu-studio \
        /tmp/bambu.AppImage bin resources/profiles resources/printers resources/model \
        resources/info resources/calib resources/data resources/filament_mixing; \
    chmod -R a+rX /opt/bambu-studio; \
    rm /tmp/bambu.AppImage; \
    useradd --create-home --shell /bin/bash printlab \
    && cd /tmp \
    && solidcraft-cli --version \
    && runuser -u printlab -- test -r "$BAMBU_RESOURCES/profiles/BBL/machine/Bambu Lab A1 mini 0.4 nozzle.json" \
    && runuser -u printlab -- bambu-studio --help > /dev/null \
    && rm -rf /tmp/print-lab-cache /tmp/print-lab-config /tmp/result.json
