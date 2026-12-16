# DevPulse Security Governance

This directory explores the integration of the OpenSSF Gemara framework into DevPulse, a Spring Boot-based GitHub analytics platform.

## Control Catalog

The control catalog defines security requirements covering:

- JWT authentication
- OAuth credential protection
- User data isolation
- Redis cache security
- WebSocket access control
- Dependency vulnerability management

The catalog uses the Gemara Layer 2 ControlCatalog specification (v1.6.0).

## Validation

Validate the catalog from the repository root using CUE:

```sh
cue vet -c -d '#ControlCatalog' github.com/gemaraproj/gemara@v1.6.0 governance/control-catalog.yaml
```

## Scope

Catalog validation verifies schema conformance. It does not establish that the application satisfies every assessment requirement.

## Future Work

- Programmatic catalog processing using the Python SDK.
- Automated catalog validation through GitHub Actions.
- Mapping assessment requirements to application security tests.
- Generating Gemara evaluation logs.

## References

- [OpenSSF Gemara](https://gemara.openssf.org/)
- [Gemara Specification](https://github.com/gemaraproj/gemara)