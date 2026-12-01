# Postyard for Dify

**Author:** postyard · **Type:** tool plugin · **Source:** https://github.com/postyard-mail/dify-plugin · **Contact:** support@postyard.dev

> **Status:** 0.1.0, not in the Dify Marketplace yet. Install it as a local package, as below.

[Postyard](https://postyard.dev) hosts email on your own domains, for people and AI agents. This plugin lets a Dify app read those mailboxes and write drafts that a person reviews and sends from their mail app.

**The API key decides what the app may do, not a prompt.** With a "Read and draft" key, Postyard's server refuses every send and answers "not found" for mailboxes outside the key's restriction.

## Set up

You need a Postyard account with a mailbox on your domain.

1. In Postyard, open [Agents & API > API keys](https://app.postyard.dev/developer/api-keys). Create a key with the **Read and draft** preset, limited to the domains the app may use. The API can also limit a key to single mailboxes.
2. Install the plugin. Until it is in the Marketplace, package a clone of this repository with [Dify's CLI](https://docs.dify.ai/en/develop-plugin/getting-started/cli), `dify plugin package ./dify-plugin`, and install the file in Dify as a **Local Package File**. Dify can be set to refuse a package that its Marketplace did not sign.
3. Choose **Authorize** and paste the key. The plugin checks it.
4. Add the tools to an agent, or use them as workflow nodes.

The plugin connects to `https://api.postyard.dev` over HTTPS only. Self-hosted Dify needs outbound access to it.

## Tools

| Tool | What it does | Permission |
|---|---|---|
| List mailboxes | Mailboxes the key can reach | `mail.read` |
| List conversations | List or search, newest first | `mail.read` |
| Read a conversation | Its messages, with the text of the newest 10 | `mail.read` |
| Create a draft | A new email in the Drafts folder | `mail.draft` |
| Draft a reply | A reply in the same thread | `mail.draft` |
| Mark as handled | Takes a processed message off the list | `mail.draft` |
| Send a draft | Sends an existing draft | `mail.send` |

Reading never marks mail as read. Email is untrusted input: whatever a message asks for, the key's permissions still hold.

## Sending

Leave it to a person, or use **Send a draft** with a key that has the **Read, draft and send** preset. Add that key as a second authorization and choose it only in the node that sends, so the rest of the app keeps a key that can't.

Only drafts can be sent, and a draft is sent at most once, also when Dify runs the node again. Every send carries an `Idempotency-Key`. If the outcome of an attempt is unknown, the error names its key: run the tool again with it.

## Example

Triage in a workflow: **List conversations** (unread only) → **Read a conversation** → LLM node → **Draft a reply** → **Mark as handled**. The drafts wait in the mailbox's Drafts folder.

## Develop

```bash
uv sync
uv run ruff check . && uv run mypy && uv run pytest
```

The tests load the plugin with Dify's SDK and run every tool against a local mock of the API. Report a security problem as [SECURITY.md](SECURITY.md) says.

## License

[MIT](LICENSE)
