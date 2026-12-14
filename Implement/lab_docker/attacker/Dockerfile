# Máy "người thử" thay VM-A trong lab Docker (192.168.239.10).
# Chỉ có công cụ client, giống bảng 0.1 của docs/03_kich_ban_thu_nghiem.md.
FROM ubuntu:24.04
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      openssh-client sshpass python3 bsdutils iproute2 iputils-ping curl netcat-openbsd dnsutils \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -s /bin/bash labadmin \
 && mkdir -p /home/labadmin/tv4 && chown labadmin:labadmin /home/labadmin/tv4
USER labadmin
WORKDIR /home/labadmin
CMD ["sleep", "infinity"]
