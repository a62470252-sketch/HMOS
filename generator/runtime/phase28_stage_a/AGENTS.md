# Phase 28 Stage A observation boundary

- Pure exact-built-in validation and in-memory observation only.
- No filesystem I/O, network implementation, native API, process, profile, ACL,
  extraction, image, decoder, OCR, serialization, or persistence.
- Inputs are exact `InjectedArtifact` records; arbitrary callbacks are forbidden.
- Live acquisition and extraction/build surfaces fixed-fail first statement.
- All errors are fixed codes; aggregate records contain no URL, path, raw byte,
  member name, caller value, credential, traceback, or native error.
- Observation does not accept archive topology and does not unlock later stages.
