# The PRNTR U AI setter

Built 2026-12-11. It does the same job as Eclipse (tryeclipse.com), the AI setter that William Rivera and Mateo Echeverry sell to webinar operators. Eclipse costs $997–$1,997 a month, plus calls and texts. Ours runs inside the bot we already have (`excellentnqtct/setter.py`), so we only pay Twilio for calls and texts and Claude for the AI.

## What it does, Eclipse vs us

| Moment | Eclipse | PRNTR U setter |
|---|---|---|
| They register | Calls and texts within seconds | Text with their own join link right away (nurture w1). AI call within 15 minutes if they ticked the box |
| Before the training | Reminders, answers questions | Timed reminder texts and emails. Any reply gets an AI answer |
| Doors open, they're missing | Calls or texts within seconds | AI call 7–25 minutes after the start, only to people who haven't opened their join link |
| They drop off mid-training | Calls them back in | With Zoom Webinars: anyone who leaves and isn't back within 2 minutes gets an AI call (up to 95 minutes in), then a text with their link |
| After the training | Follows up until the call is booked | AI call the next day to anyone who watched but didn't apply. Every reply gets an AI answer. Replay and encore texts |
| Booked call, not confirmed | Reminder an hour before | AI call 1.5–2 hours before if they haven't replied YES |
| No-show on the sales call | Follow-up | AI call 10 minutes to 2 hours after the closer marks the no-show, to rebook |
| They call our number | (not listed) | The AI picks up. No missed calls. A stranger still gets the AI, and you get a ping |
| No answer | Text | One text: "just tried to call you" plus the right link |
| Dashboard and transcripts | Yes | `/setter` on the bot: every text and call, with pause buttons for AI texts and AI calls |

## Rules built in (what makes it safe)

- **Consent.** It calls only people who ticked the new box on webinar.html, which names AI voice calls. People who registered before this change get texts only, never calls.
- **AI disclosure.** Every call opens with "this is the AI assistant calling from PRNTR U." If asked, it says it is an AI.
- **Hours.** Calls go out only inside the text window (11 AM–8 PM ET in winter). That is inside the 8 AM–9 PM rule in every mainland US time zone.
- **Limits.** One call per reason, ever, and at most 2 calls a day to one person.
- **Stopping.** STOP, "don't call me" or "leave me alone" stops calls and texts everywhere.
- **No money talk.** No income promises, win rates, profit numbers or trading advice. It doesn't quote prices: "that's what the free call is for."
- **Handoff.** A refund, complaint, anger, a legal word, under 18, or a request for a real person goes to you. You get a 🚨 Discord ping, they get one holding reply, and the AI stays quiet in that thread for 24 hours.
- **Failures.** If the AI fails, it never makes something up: it hands off.
- **Voicemail.** When an answering machine picks up, it hangs up and sends the text instead.

## To turn it on (owner)

Add these keys on the **excellentnqtct-va** Render service:

1. `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM`. You need these for the reminder texts anyway. `TWILIO_FROM` must be a number that can make **voice** calls.
2. `ANTHROPIC_API_KEY`, a key from console.anthropic.com. It runs the AI. A text reply costs well under a cent.
3. `ZOOM_WEBHOOK_SECRET`, for drop-off calls. In the Zoom App Marketplace, choose Develop, then Build App, then Webhook only. Add the events "Webinar participant joined" and "Webinar participant left", set the endpoint to `https://excellentnqtct-va.onrender.com/api/zoom`, and copy its Secret Token into this key. Put your Zoom webinar link in `room` in config.js. Attendees are matched by email or by the name we pass into Zoom from their join link.

Then set up the number in Twilio:

4. **Messaging webhook**: `https://excellentnqtct-va.onrender.com/api/sms` (POST).
5. **Voice webhook** ("A call comes in"): `https://excellentnqtct-va.onrender.com/api/voice/in` (POST).
6. Register the number for A2P 10DLC. Use the webinar.html consent text as your opt-in proof: it names calls, texts and AI.
7. Open `/setter` on the bot. It lists anything still missing. Text the number yourself and watch the reply come in.

You can pause AI texts or AI calls on `/setter` at any time. To switch the whole setter off, set `SETTER=0`.

## Rough cost

| What | Cost |
|---|---|
| A 2-minute AI call | About $0.05–$0.15 (Twilio voice, speech recognition and Claude) |
| A text | About a cent |
| 300 registrants a week, ~2 calls each | Roughly $50–$100 a month |

Eclipse's lowest plan is $997 a month before usage.

## Not built yet (next)

- **Booking inside the call.** Today the AI texts the booking link. Booking a time directly needs the closer calendar's API (Calendly's scheduling API or iClosed).
- **A choice of voice.** The voice is `Polly.Joanna-Neural`. Change `VOICE` in setter.py for another one.
