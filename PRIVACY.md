# Privacy

This plugin connects Dify to the Postyard API (`https://api.postyard.dev`), the service whose API key you enter. It calls no other service.

## What it handles

Email in the mailboxes your API key can reach: addresses and names of senders and recipients, subjects, message text and the names of attachments. Drafts and sends also carry the recipients, subject and text that your app or its model writes.

## How it uses it

Only to run the tool your app calls. The plugin stores nothing, logs no message content and no API key, and has no analytics.

## Where it goes

- **Postyard** receives the tool's input and your API key, and returns the mail. It hosts the mailboxes and keeps a log of API requests (method, route, status, time) for 30 days. See the [Postyard privacy policy](https://postyard.dev/privacy).
- **Dify** stores the API key in its credential store and passes the results to your app. Dify and the model you choose handle them under their own terms. See the [Dify privacy policy](https://dify.ai/privacy).

You limit what the plugin can reach when you create the API key: its preset, and the mailboxes or domains it is restricted to. Revoking the key in Postyard ends all access.

Questions: support@postyard.dev
