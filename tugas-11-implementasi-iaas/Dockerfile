FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        cron \
        rsync \
        curl \
        ca-certificates \
        procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .

RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

ENTRYPOINT ["./provision.sh"]
