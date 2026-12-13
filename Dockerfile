FROM rust:1-bookworm AS builder
WORKDIR /build
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo test --locked && cargo build --release --locked

FROM python:3.12-slim-bookworm
LABEL org.opencontainers.image.source="https://github.com/abrarjawadabir2/Me-Humanizer"
LABEL org.opencontainers.image.description="Offline formal English style checker"
LABEL org.opencontainers.image.licenses="MIT"
COPY --from=builder /build/target/release/me-humanizer /usr/local/bin/me-humanizer
COPY scripts/me_humanizer.py /opt/me-humanizer/me_humanizer.py
USER 65532:65532
ENTRYPOINT ["/usr/local/bin/me-humanizer"]
CMD ["--check"]
