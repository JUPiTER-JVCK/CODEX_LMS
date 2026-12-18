# The book's lab PKI

Everything here was made by `tools/make_itp_samples.py` for P02 · Why Does This HTTPS Connection Fail?. The keys are published,
so they protect nothing: use them only on your own machine, and never add `ca.pem` to your everyday trust store.

| Case | Serve it with | What a careful client says |
|---|---|---|
| healthy | `python3 serve.py` | trusted, if (and only if) you trust `ca.pem` for this test |
| incomplete chain | `python3 serve.py leaf-only` | cannot build a path to a trusted root (the intermediate is missing) |
| expired | `python3 serve.py expired` | the certificate's validity ended on 2026-02-01 |
| not yet valid | `python3 serve.py future` | the certificate is not valid before 2040-01-01 |
| wrong host | `python3 serve.py wronghost` | the certificate is for intranet.example, not localhost |
| untrusted | `python3 serve.py selfsigned` | self-signed by an issuer nobody trusts |

Compare with `openssl verify -CAfile ca.pem -untrusted issuing-ca.pem leaf-localhost.pem`.
