FROM debian:bookworm-slim

RUN sed -i \
    -e 's|^URIs: http://deb.debian.org/debian$|URIs: http://debian.mirror.net.in/debian|' \
    -e 's|^URIs: http://deb.debian.org/debian-security$|URIs: http://cloudfront.debian.net/debian-security|' \
    /etc/apt/sources.list.d/debian.sources \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
       ca-certificates \
       cowsay \
       fortune-mod \
       fortunes-min \
       netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/games:${PATH}"

RUN useradd --create-home --uid 10001 wisecow

WORKDIR /home/wisecow

COPY --chown=wisecow:wisecow wisecow.sh .

RUN chmod +x wisecow.sh

USER 10001

EXPOSE 4499

CMD ["./wisecow.sh"]