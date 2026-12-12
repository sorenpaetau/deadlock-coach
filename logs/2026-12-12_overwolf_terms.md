# Overwolf developer terms: what they mean for deadlock-coach (read 2026-12-12)

Close reading, not legal advice. Paraphrased; short quotes only where wording matters.
Abbreviations: **DT** = Developer Terms, **MT** = Monetization Terms, **DPP** = Developer Privacy Policy,
**GL** = App Guidelines page, **GC** = Game Compliance overview (linked from GL as "the full rules").

## Pages fetched

| # | Page | Loaded | Last updated (as stated) |
|---|------|--------|--------------------------|
| 1 | https://legal.overwolf.com/docs/overwolf/developers/developer-terms | Yes, fully (sections 1-19, Exhibits A and B) | November 15, 2026 |
| 2 | https://legal.overwolf.com/docs/overwolf/monetization-terms/ | Yes, fully (short: 3 sections) | November 23, 2025 |
| 3 | https://legal.overwolf.com/docs/overwolf/developers/developer-privacy-policy | Yes, fully (sections 1-2.6) | July 09, 2024 |
| 4 | https://dev.overwolf.com/ow-electron/getting-started/guidelines-and-requirements | Yes, fully | No date shown on the page |
| 4a | https://dev.overwolf.com/ow-electron/guides/game-compliance/per-game-requirements (linked from 4) | Yes | No date |
| 4b | https://dev.overwolf.com/ow-electron/guides/game-compliance/overview (linked from 4a as the general rules) | Yes | No date |
| 4c | https://dev.overwolf.com/ow-electron/getting-started/become-a-developer (linked from 4) | Yes (marketing page, little substance) | No date |

Not fetched, but incorporated by reference into DT: Overwolf Data Processing Agreement (DT 16.5.1), Community
Guidelines and Advertising Policy (DT preamble, 9), Tebex creator terms and refund policy (DT 2.7, 8), the CCPA
notice (DPP 2.1), and the product-guideline sub-pages (app identity, user support, front-app window).

## Headline

The documents, as written today, exclude this project in its current shape on two separate grounds, before any
question about AI or game data:
1. **GL "App requirements"**: Overwolf won't approve "Personal-use apps"; the app must be built for release to all
   players on the Overwolf Appstore. DT 3.8(f) lets Overwolf reject or remove an app that is not "generally available
   to the public" (example given: private, internal or closed-group use).
2. **Monetization is mandatory** since Nov 1, 2026: DT 2.5 and GL "Monetization requirements" say every app must
   integrate Overwolf Ads and/or Overwolf (Tebex) Subscriptions before approval and keep it active. GL lists
   "Non-monetized apps" as not approved.

Plus a design-level conflict: GC says overlays must not show during active gameplay (see e).

## a. Fees

- **Document says:** DT 2.7: one-time **US$20** "Account Creation Fee", excluding taxes, per developer account (not
  per app), for accounts created on/after Nov 1, 2026. Collected via Tebex and subject to Tebex's terms and refund
  policy. You pay it after submitting your first app idea; Overwolf starts reviewing only once paid. It buys review
  of ideas, not approval; unlimited resubmissions of ideas and apps at no extra fee.
- **Refundable?** Non-refundable whether or not anything is approved, and even if the account is closed, suspended or
  terminated. Two exceptions: (a) charged in error (duplicate, technical failure); (b) it is repaid on top of your
  first earnings payout under DT 6.2. For ads, payouts have a $200 minimum (DT 6.2 table, Ads, (b)), so in practice
  you get it back only once the app has earned at least ~$200 net to you. By paying you ask for immediate review and
  waive any statutory withdrawal right once that review is complete. GL "What to know about your account" restates
  this ("one-time, non-refundable"; refunded with first earnings payment).
- Overwolf may change the fee amount (DT 2.7 via 18.5), but only for accounts created after the change.
- Other money flows: ads revenue share 30% to Overwolf; Subscriptions no Overwolf cut but Tebex 5% platform fee plus
  gateway fees and taxes (DT 6.2, 8). Bank/wire fees on payouts are yours (DT 6.1).
- **Unclear:** the Tebex refund policy itself was not read; how "charged in error" is determined (Overwolf decides).

## b. Never-published, non-monetized hobby app

- **Document says:**
  - Personal or closed-group apps are not approved (GL "App requirements"; DT 3.8(f)).
  - Monetization is a hard approval requirement and must stay "active and functioning" while distributed (DT 2.5;
    GL). Non-Overwolf monetization does not count unless approved in writing (DT 2.5; DT 6.2(iii)).
  - Using Overwolf's APIs requires an approved app idea; unapproved apps are "non-compliant or non-approved"
    (GL "What to know about your account"; GC note). So "build privately against the game events API without
    approval" is not a sanctioned route according to these pages.
  - **Exclusivity** (MT 2): apps "submitted to and published on" Overwolf must remain exclusive to Overwolf; to publish
    the app or "any variant thereof" elsewhere you must give 6 months' prior written notice (12 months if Overwolf gave
    marketing/acceleration support), and you may not monetize it outside Overwolf until that notice period passes.
    MT 2 is said to prevail over DT on conflict (MT intro, MT 3).
  - Contradictory with that: DT Exhibit B 2.1 says an OW-Electron app may be available "through a third-party
    distributor" as well.
  - No minimum-activity, minimum-user or minimum-revenue clause found. Term auto-renews for 12-month periods unless
    you give written notice **at least 180 days before** the end of the current term (DT 15.1).
- **Unclear:** Whether MT 2 exclusivity bites on an app that was never "published on" Overwolf (the wording is
  "submitted to and published on"). Whether Exhibit B's third-party distribution right survives MT 2. Whether a
  local dev build used only by the developer before approval is tolerated in practice (the documents don't carve
  out development/testing use; DT 2.2 licenses the API "to develop, test ... and operate your Applications", but GL
  ties API use to an approved idea).

## c. Users bringing their own LLM API key

- **Document says:** Nothing mentions API keys, BYO keys, LLM providers or AI. The relevant hooks:
  - GL "Monetization requirements": "Third-party monetization, or any other conflicting or external business model,
    isn't permitted."
  - DT 1.5 defines Revenues as money from End-Users for the app, in-app content or ads; DT 6.2(iii) requires written
    approval for "Other Monetization Solutions" (in-app purchases etc.).
  - DT Exhibit B 6: claims from using third-party services are your responsibility; you must comply with their terms.
- **Reading:** Users paying Anthropic directly is not money paid to the developer, so on the text it is not
  "Revenues" or a monetization solution. But "external business model" is undefined and broad, and a reviewer could
  read "app requires a paid third-party subscription/key to work" as one. Not addressed either way.
- Exhibit A (EULA minimum terms, "Third Party Services") already expects you to tell users third-party services are
  at their own risk and subject to those parties' terms, which fits a BYO-key disclosure.

## d. Sending game-event data to an external LLM API; AI/ML clauses

- **Document says:**
  - No clause restricts where Overwolf game-event data may be sent, stored or processed. No clause mentions AI,
    machine learning, LLMs, model training or scraping in any of the four documents or the linked guideline pages.
  - DT 3.7: if Overwolf gives you aggregated/anonymized End-User Information (usage metrics), you may use it only
    internally and may not share it with any third party or try to re-identify users. This is about Overwolf's
    analytics data, not game events, but it is the only data-sharing restriction.
  - DT 4.1.12: only use documented APIs and access API data "consistent with these Terms".
  - GL "App requirements": "Telemetry, WebSocket, or bridge apps" are not approved, including apps that "only direct
    users or data to external websites or third-party apps". Value must come from the desktop app itself.
  - DT 16.3 and Exhibit A: your privacy policy must disclose third parties you share personal data with.
- **Reading:** Sending match state to Anthropic isn't prohibited, but the app must not look like a pipe that ships
  game data to an external service; the recommendation must be shown in the app's own full desktop window. The
  match state includes other players' heroes and stats (roster): whether that is "personal data" needing
  disclosure is not addressed.
- **Unclear:** Whether game events are "End-User data"; any retention rule for game events; any rule on using
  collected game data to train models (relevant to the roadmap's fine-tuning idea). Not addressed.

## e. App guidelines that touch this idea

- **Unfair advantage:** GL "App requirements" excludes apps that "give a competitive advantage"; GL "Game and
  partner compliance" says the app shouldn't give "an unfair advantage or interfere with a game developer's
  intentions"; GC "General guidelines" says the app shouldn't interfere with "gameplay, competitiveness, and game
  developer intentions" and must follow the game's EULA/ToS. No definition of what counts as unfair. Item advice built
  only from information the player can already see is not discussed.
- **Real-time advice during a match / overlays:** GC "Required in-game user experience": do not cover or interfere
  with the game UI; "Avoid displaying overlays during active gameplay"; overlays only at loading screens, after a
  match, or between rounds; "Apps that display persistent overlays during gameplay will not be approved"; overlays
  must be easy to dismiss. Deadlock's shop is used mid-match, so an in-match overlay on `shop_open` is squarely in
  tension with this. A **second window** (not an overlay) is not separately addressed; it might fit, but the
  documents don't say.
- **Automation:** nothing specific about input automation found in the pages read (the project does none anyway).
- **Per-game rules:** per-game requirements page lists Riot titles, CoD Warzone, Dota 2, New World, Rainbow 6 Siege.
  **Nothing about Valve generally or Deadlock specifically.** For games not listed, "the general app compliance
  guidelines are all you need" (4a). Dota 2's page (Valve) was not read; it may hint at Valve's stance.
- **Required features:** full desktop window (no "faceless" background/overlay-only apps, GL); app name and window
  header so the player can tell app from game, own visual identity, no imitation of game UI (GC); a support
  channel (GC; DT 3.3, 10.2: contact info displayed on the app page); your own EULA and privacy policy meeting
  Exhibit A, shown prominently in the app (DT 16.2-16.3, Exhibit B 5); built entirely on ow-native or ow-electron
  (GL); ads integration rules if ads chosen, including IAB-approved consent management platform (Exhibit B 3.3).
  No requirement about settings screens or hotkeys found in the pages read (may be in sub-pages not read).
- **Performance:** no concrete performance requirements found; only general "run smoothly alongside the game"
  marketing language (4c) and DT 3.8(c) quality guidelines at Overwolf's sole discretion.
- **Review process:** two stages: app idea review (after paying the fee), then app review when built (DT 2.7;
  GL; 4c). Rejections come with reasons and unlimited resubmission (DT 2.7). App name becomes permanent once
  submitted for review (GL). Before submitting, tell Overwolf in writing all material functionality (DT 3.6).
  **No timelines stated anywhere.** Appeals to developers@overwolf.com (DT 3.8).
- Content policy (GL): own code/design, no copying other apps (also DT 4.1.5).

## f. Privacy obligations

- **Document says:**
  - The app needs its own privacy policy and EULA, consistent with Exhibit A minimums, explaining collection, use,
    sharing, retention and deletion of End-User or device data (DT 16.2, 16.3), displayed prominently in the app
    (Exhibit B 5). Must notify users of data breaches per applicable law (DT 16.3).
  - Exhibit A privacy minimums: say what personal data you collect and why; **disclose that you share End-Users'
    email, single-sign-on info and advertising data with Overwolf** (as applicable); disclose third parties you share
    or sell personal data with; give contact details.
  - If you use Overwolf ads in an OW-Electron app: obtain and be able to prove user consent, use an IAB-approved CMP,
    record consents/opt-outs, let users reopen the CMP (Exhibit B 3.3). If no monetization services, that clause and
    the DPA don't apply (Exhibit B 3.4); but monetization is now mandatory, so in practice it does.
  - Overwolf's processing of End-User data is governed by the DPA (DT 16.5.1), not read.
- **What Overwolf collects about you (DPP 1.3):** account data (name, email, and payment details such as bank
  account number, billing address, country); online identifiers (IP, machine ID, cookie ID, agent ID) and usage data
  (features, duration, click stream, errors); marketing emails (opt-out possible, invoices still sent); support
  correspondence. Cookies incl. analytics (1.5). Shared with service providers (all data), any acquirer, and
  authorities on request (1.6). Servers in US/EU/UK, accessed from Israel (1.9). Retained as long as needed (1.7).
  Not for under-18s (1.11). Changes take effect 30 days after posting (1.1).
- Also DT 17 (Publicity): Overwolf may name you, your logo and your app in its marketing.
- **Unclear:** what counts as End-User personal data for a game-events app (e.g. other players' names in the
  roster); whether storing the user's API key locally needs disclosure (probably good practice, not addressed).

## g. IP and open source

- **Document says:**
  - You own your app, subject to Overwolf's rights in the platform/API (DT 5.3).
  - **DT 2.3: you grant Overwolf an "unrestricted, worldwide, exclusive, royalty-free" licence** to use, reproduce,
    distribute, modify and make derivative works of your app, for operating/improving the platform, marketing and
    distributing apps, hosting, using and sharing usage data, and compliance; and appoint Overwolf your agent for
    that. The word "exclusive" is notable: read literally it conflicts with licensing the same code to everyone
    under an open-source licence.
  - Overwolf may keep copies on its servers after termination for already-downloaded installs (DT 15.3).
  - You must include required open-source attributions and notices (DT 4.1.10; Exhibit B 3.1 for Electron).
  - You may not copy, modify, decompile or redistribute the Platform API except as allowed; sample code marked as
    such may be incorporated and modified (DT 2.2, 3.5). So publishing Overwolf SDK code itself in a repo is limited
    to what the docs mark as distributable.
  - MT 2 exclusivity restricts distributing the app "or any variant thereof" on another platform without 6-12 months'
    notice; DT Exhibit B 2.1 says OW-Electron apps may also be distributed by third parties.
  - Confidential information from Overwolf must not be disclosed (DT 11).
- **Not addressed:** publishing source code on GitHub is not mentioned anywhere. Whether a public repo counts as
  "distributing a variant on another platform" under MT 2 is unclear. Whether the "exclusive" licence in DT 2.3 is
  compatible with an MIT/Apache licence on the same code is unclear (it is limited to listed purposes, but
  "exclusive" is not explained). Reusing the non-Overwolf parts (ontology, prompt, checker) elsewhere seems
  unaffected as they aren't "the Application", but that is a reading, not text.

## h. Clauses worth knowing before ticking

- **Termination:** Overwolf may terminate or suspend at any time, for any or no reason, with or without notice
  (DT 15.2); may stop distributing any app without reasons (DT 2.4); may stop the API at any time (DT 13). You can
  only exit at renewal with **180 days' written notice** before the 12-month term ends (DT 15.1), or by stopping use
  when terms change (DT 18.5). On termination: stop using the API and stop all distribution (DT 15.3).
- **Liability cap:** Overwolf's liability capped at what you paid Overwolf in the prior year (so about $20), no
  indirect/consequential damages (DT 14). Platform "as-is" (DT 13).
- **Indemnity:** you defend and indemnify Overwolf against third-party and government claims arising from misuse,
  your breach, or "the performance, promotion, sale, or distribution" of your app (DT 12), uncapped. With an app
  that sends data to Anthropic and gives in-game advice, a game-publisher or user claim would sit with you.
- **Unilateral changes:** Overwolf can amend any part at any time, effective on posting; continued use = acceptance;
  your only recourse is to stop (DT 18.5). DPP changes effective 30 days after posting (DPP 1.1).
- **Governing law and disputes:** Israeli law (DT 18.7); binding arbitration in Tel Aviv under the Israeli Institute
  of Commercial Arbitration, class-action and jury waiver (DT 18.6); 30-day informal negotiation first (18.6.2);
  claims must be brought within 1 year (DT 18.1, 18.6.7). **Opt-out of arbitration by written notice to
  developers@overwolf.com within 30 days of first use of the Platform** (DT 18.6.10). Mandatory consumer protections
  of your home country preserved (DT 18.7.2). Overwolf can still sue in court over IP (18.6.9).
- **Taxes/payment even without revenue:** the $20 is exclusive of tax (DT 2.7). Revenue-related duties (records kept
  2 years, audit rights, tax collection on sales and ads, DT 6.2 table, DT 7) only bite if there is revenue. If ads
  are integrated, OW-Electron apps must give Overwolf real-time access to ad-performance reports (Exhibit B 7).
- Other: you must be of legal age (DT 4.1.1; DPP 1.11 says the platform is for 18+); you represent the app breaks no
  law or third-party right, including the game's ToS (DT 4.1.4, 4.1.7); you must keep contact details public on the
  app page (DT 3.3); EULA must name your name and address and contact details (Exhibit A 7) - relevant for a
  one-person hobby project; Overwolf may withhold payments or reduce visibility on breach (DT 3.8, 4.1.15).
- Drafting quality: DT cross-references are stale (18.4 survival list cites old numbers; 18.6.1 refers to
  "Section 15.6"; Exhibit B cites "section 13.5.1 8.1" and "Sections 13.2-13.3"), so some clauses point at the
  wrong place.

## i. Real obstacles and open questions

**Obstacles (as written):**
1. Personal-use / never-published apps are not approved (GL; DT 3.8(f)). The project's "may never be published"
   option has no sanctioned path that uses Overwolf APIs, because API use requires an approved idea.
2. Monetization with Overwolf Ads or Subscriptions is mandatory (DT 2.5; GL). "No plan to charge money" is still
   possible with ads only, but ads bring the IAB CMP/consent stack, Ads Policy and reporting duties (Exhibit B 3.3, 7).
3. In-match overlays are against GC; Deadlock shopping happens during active play. A second-window design is the
   only shape that might fit, and the docs don't confirm it.
4. "Competitive advantage" exclusion (GL; GC) is undefined; a live "what to buy now" coach is the kind of app a
   reviewer might question.
5. Exclusivity (MT 2) and the "exclusive" licence (DT 2.3) sit awkwardly with a public GitHub repo and with using the
   same app outside Overwolf.
6. "Bridge" exclusion (GL) if the app looks like it just forwards game data to an external API.

**Unclear / not addressed:** BYO LLM key as "external business model"; any rule on sending game events to third
parties or AI/ML/training; whether other players' roster data is personal data; Valve/Deadlock-specific rules
(none listed); review timelines (none stated); performance requirements (none concrete); settings/hotkey
requirements (not in pages read); whether a local, unpublished dev build is tolerated; MT 2 vs Exhibit B 2.1 on
third-party distribution; scope of the DT 2.3 "exclusive" licence; Tebex refund policy details; DPA contents.
