FROM alpine:3.24.3@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a
RUN apk add --no-cache coreutils gcc libc-dev make python3
WORKDIR /opt/test-runner
# Compile the track's Unity once, so runs can link it instead of compiling unity.c each time.
ARG UNITY_URL=https://raw.githubusercontent.com/exercism/c/fd2897b353504d778f308a88ab0244f8ede8e582/exercises/practice/hello-world/test-framework
ADD ${UNITY_URL}/unity.c ${UNITY_URL}/unity.h ${UNITY_URL}/unity_internals.h test-framework/
RUN gcc -std=c99 -g -Wall -Wextra -pedantic -Werror -Wmissing-declarations -DUNITY_SUPPORT_64 -DUNITY_OUTPUT_COLOR -c test-framework/unity.c -o unity.o
COPY . .
ENTRYPOINT ["/opt/test-runner/bin/run.sh"]
