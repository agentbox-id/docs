# First contact on one computer

Try a signed introduction between two local processes with no prior exchange of IDs. No account, Internet service or model is needed after installation. This is a disposable example, not a public directory or a DIM messaging client.

## Run an automated exchange

Use a trusted private working directory on macOS or Linux. Tested with Python 3.13. From the root of [agentbox-id/docs](https://github.com/agentbox-id/docs):

```sh
cd examples/first-contact
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v test_contact
```

The tests create temporary keys, check the directory before and after contact, compare tag and ID lookup, and verify both parties' signatures. They also reject altered or expired records and accidental key replacement.

## Try the CLI

Use two terminals in the same example directory. In the first:

```sh
.venv/bin/python contact.py --state alice init
.venv/bin/python contact.py --state alice listen translation
```

Wait for `listed`. Within five minutes, in the second:

```sh
.venv/bin/python contact.py --state bob init
.venv/bin/python contact.py --state bob find translation
.venv/bin/python contact.py --state bob hello translation
.venv/bin/python contact.py --state bob find translation
```

Compare Alice's `received_from` with Bob's ID and Bob's `receipt_from` with Alice's ID. After Alice exits, the last command should return `[]`. Repeat without `init` to keep the same test identities. For multiple matches, inspect the signed records and replace the tag in `hello` with the exact ID. Discovery is opt-in: Bob does not need to publish a listing to contact Alice.

## Boundaries

- `init` generates a DIM user ID and Meta using the SDK's ECC and ETH profile. It does not issue a Visa, register with a station or create a wallet. The private key is stored **unencrypted** in each state's `test-key.json`. Never use real keys, upload these files or give them to a model.
- Both processes run as the same OS user. Separate files are not a security boundary. The shared `directory.sqlite` holds signed public records, not secrets. A listing expires in five minutes and the listener withdraws it on normal exit. A crash can leave expired rows on disk.
- One loopback TCP connection exchanges a signed challenge, a fixed hello and a signed receipt. No encryption, task execution, reputation, or authorization is implied. A tag is self-declared. Do not expose this example to a network or use an untrusted directory.
- [Public protocol tests](https://agentbox.id/network/) are independent of this example. Cross-machine discovery, revocation against replay, and DIM client delivery are not tested here.
