#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
umask 077
mkdir -p .runtime/pki

if [ ! -f .runtime/pki/ca.crt ]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 30 \
        -keyout .runtime/pki/ca.key -out .runtime/pki/ca.crt \
        -subj '/CN=Local Mesh CA' -config certs/ca.cnf
fi

serial=1
for service in exchange-api rate-analyst; do
    if [ ! -f ".runtime/pki/$service.crt" ]; then
        openssl req -new -newkey rsa:2048 -nodes \
            -keyout ".runtime/pki/$service.key" -out ".runtime/pki/$service.csr" \
            -subj "/CN=$service"
        openssl x509 -req -in ".runtime/pki/$service.csr" \
            -CA .runtime/pki/ca.crt -CAkey .runtime/pki/ca.key \
            -set_serial "$serial" -days 7 -sha256 -extfile "certs/$service.cnf" \
            -out ".runtime/pki/$service.crt"
        rm ".runtime/pki/$service.csr"
    fi
    serial=$((serial + 1))
done
