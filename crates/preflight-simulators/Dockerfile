FROM rust:1.96-slim AS build
WORKDIR /workspace
COPY . .
RUN cargo build --release -p preflight-simulators

FROM debian:bookworm-slim
RUN useradd --create-home --uid 10001 preflight
COPY --from=build /workspace/target/release/preflight-simulators /usr/local/bin/preflight-simulators
USER preflight
EXPOSE 8789
ENTRYPOINT ["preflight-simulators"]
