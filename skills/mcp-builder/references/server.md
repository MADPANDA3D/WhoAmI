# Run the seed shelf on a Linux server

A local client launches `ssh`. The remote account starts one server process per session and exits when the client disconnects. This works for clients that can launch a local command. A hosted client requiring an HTTPS URL needs a different deployment. No MCP port, web server or background daemon is needed.

Before deploying, confirm the host, operator, approved release, client and rollback plan. Use a Linux server with OpenSSH, uv and a system Python 3.12+ interpreter. Keep administrative access separate from the runtime account.

## Build a release

On a build machine matching the target OS, architecture and Python version, use an empty staging directory. Copy only [server.py](../scripts/server.py) and [smoke.py](../scripts/smoke.py) into it. Review the [supported SDK line](https://github.com/modelcontextprotocol/python-sdk/blob/main/SECURITY.md), then [resolve dependencies](https://docs.astral.sh/uv/pip/compile/) and test the locked build.

```sh
printf '%s\n' 'mcp>=1.30,<2' | uv pip compile --python /usr/bin/python3 --generate-hashes - -o requirements.txt
uv venv --python /usr/bin/python3 .venv
uv pip sync --python .venv/bin/python --require-hashes requirements.txt
.venv/bin/python smoke.py
```

Review the lock and record the file digests with `sha256sum server.py smoke.py requirements.txt` in a trusted release record. Have the operator transfer just the two scripts and lock through the approved deployment channel, verify their digests and place them together in a fresh versioned directory such as `/opt/seed-shelf/r1`. As the deployer, from that directory, repeat the last three commands to build and test the environment in place. The runtime user needs read and execute access only. Test as that user before enabling remote access.

## Restrict the connection

Have the administrator provision a dedicated unprivileged account named `seed-reader` with public-key-only access and no administrative rights. Require an executable shell for the forced command. The runtime account must be unable to change its key policy, startup files or release files. Do not grant it unrelated access.

For each authorized client, provision a dedicated key. On the server, attach the following [OpenSSH restrictions](https://man.openbsd.org/sshd.8#AUTHORIZED_KEYS_FILE_FORMAT) to its public key in the administrator-managed authorized keys file. Replace the placeholder with the complete public key on the same line.

```text
restrict,command="/opt/seed-shelf/r1/.venv/bin/python -I /opt/seed-shelf/r1/server.py" <PUBLIC_KEY>
```

The command is fixed. The key cannot request a terminal or forward ports or agents. Check for conflicting server policies and keep login output off stdout. On the client, verify the server host key through a trusted independent channel and install it in known hosts before connecting. With approval, add an unused alias to the user's [SSH configuration](https://man.openbsd.org/ssh_config.5), substituting the real host and dedicated key location.

```sshconfig
Host seed-mcp
    HostName seed.example.org
    User seed-reader
    IdentityFile ~/.ssh/seed-reader
    IdentitiesOnly yes
    BatchMode yes
    StrictHostKeyChecking yes
    ForwardAgent no
    ClearAllForwardings yes
    ControlPath none
```

## Verify from the client

Check the effective alias with `ssh -G seed-mcp`. Make the key available to the local SSH agent before using batch mode. From the skill directory, run the same test over the approved SSH connection.

```sh
uv run --no-project --with 'mcp>=1.30,<2' python scripts/smoke.py --ssh
```

Expect one tool, Basil on shelf 3 for S1 and an error for S9. Confirm the operator's negative access test denies an unauthorized identity. If authentication fails, verify the pinned host key, key selection and account restrictions. If discovery fails, inspect the forced executable, permissions and unwanted startup output. Keep host verification enabled.

In the [client setup](../SKILL.md), use a distinct server name and replace everything after `--` with `ssh -T seed-mcp`. For example, `codex mcp add seed-remote -- ssh -T seed-mcp`. Confirm the actual client can use the local SSH agent and call S2 successfully. Disable the local example first to avoid confusing the two results.

**Update and rollback.** Stage each new release in its own directory. After testing, have the operator switch both forced-command paths together and reconnect. Keep the previous release and key policy for rollback. If verification fails, restore the previous paths, reconnect and repeat the test. On a first install, revoke only the new key and disable its client entry. Key changes affect new connections. Close outstanding sessions separately.
