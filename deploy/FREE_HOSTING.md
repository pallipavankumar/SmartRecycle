# Free hosting with no payment-card verification

Checked against provider documentation on 15 October 2026. Nothing has been
deployed, no subscription has been purchased, and the phone has no live cloud
endpoint yet.

## Suitable paths to investigate

### Azure for Students, if eligible

[Microsoft's student offer](https://azure.microsoft.com/en-us/free/students)
requires student verification instead of a payment card and includes $100 of
credit usable within 12 months. It is a credit-limited prototype option, not a
promise of a free Blender server running continuously for a year. When credit
runs out or expires, [the student subscription is disabled](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/azurestudents-subscription-disabled).

The current backend can use a Windows VM under this offer without changing its
Blender AppContainer isolation. Before provisioning anything:

1. Register for **Azure for Students**, rather than the standard free trial or
   Pay As You Go. Complete eligibility verification directly with Microsoft.
   Do not share login credentials, student documents or card details in chat.
2. Confirm the student subscription is active and its remaining credit. Keep
   the [spending limit](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/spending-limit)
   enabled. Do not upgrade to paid billing or choose paid Marketplace products.
3. Check Windows VM availability, quota and the full estimate for compute,
   Windows licensing, disk, public IP and network use in your allowed region.
   A small memory-limited free VM is not automatically suitable for Blender.
   The prepared deployment suggests benchmarking 4 vCPU / 8 GB RAM; its real
   credit consumption must be reviewed before creating it.
4. A separately purchased domain is optional: Azure public IP resources support
   a [DNS name label and assigned FQDN](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/public-ip-addresses).
   Use the actual assigned hostname for HTTPS; include the public IP resource
   itself in the credit estimate.
5. Deploy using [the existing Windows instructions](README.md). Run the real
   export and isolation probes on that VM under its service identity before
   exposing it. Keep API port 8000 private; publish only authenticated HTTPS.
6. Configure the app with the actual working HTTPS origin using
   `npm run android:server -- https://YOUR-SERVER`, sync/install the Android
   update, enter the separate app access code once, and test with the laptop off.

No Docker is required. AI provider quota remains separate from hosting credit.
Do not assume free hosting removes Gemini, Groq or Reka account limits.

### A school/college-provided Windows host

If your institution can allocate an existing always-on Windows machine or VM
with internet access, persistent storage and permission to publish an HTTPS
service, the same deployment can run there. Confirm access with its
administrator. This avoids a personal payment card and new personal hosting
charges, but availability depends on the institution. The machine must remain
online independently of your laptop. A lab PC that is switched off nightly will
not provide continuous service.

## Why the other checked offers are not selected

| Offer | Current restriction relevant to this project |
| --- | --- |
| [Oracle Always Free](https://www.oracle.com/cloud/free/faq/) | Standard signup uses payment-card verification, which you have excluded. Its free VM also requires a Linux worker port; the current worker is Windows-only. |
| [Render Free](https://render.com/docs/free) | Sleeps after inactivity and loses local generated files on restart/spin-down; no persistent disk on the free plan. |
| [Koyeb Free](https://www.koyeb.com/docs/reference/instances) | 512 MB RAM, 0.1 vCPU, no persistent volume, and idle scale-to-zero. This is not enough for the current isolated Blender workload. |
| [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces-overview) | Current documentation requires a paid plan to create compute-backed Gradio/Docker Spaces. The CPU Basic hourly price alone does not mean a new compute Space is free to create. |
| [PythonAnywhere Free](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/) | A constrained Python web account does not provide the Windows AppContainer worker required by this build. |

I have not verified a general-purpose, indefinitely free, no-card service that
can run this exact backend reliably. A URL change or laptop tunnel cannot fix
that infrastructure gap. Keep Materials and Practice available offline while
arranging either student credits or an institution-provided host. New scans,
AI chat and generated GLBs require the working hosted service.
