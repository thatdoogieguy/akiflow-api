# User endpoints

## GET /user/me

- **Method**: GET
- **Path**: `/user/me`
- **Purpose**: Get current authenticated user profile.

**Request**

- Headers: Standard API headers (Bearer token, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `origin`, `referer`).
- Body: none

**Response**

- Success: 200, JSON object with `data` key containing user object:
  - `id` (int), `name`, `email`, `phone_normalized`, `inbound_email`
  - `settings`: `ai`, `calendar`, `timezone`, `dayStartTime`, `dayEndTime`, `subscriptionStatus`, `firstWorkingDayOfWeek`, `twentyFourHoursFormat`, etc.
  - `entitlements`: e.g. `transcripts` with state, quota, trial info
  - `etag` (string)
- Errors: 401 if token invalid/expired.

**Example**

```http
GET /user/me HTTP/1.1
Host: aki.akiflow.com
accept: application/json
authorization: Bearer <token>
akiflow-client-id: 7a513f56-b4c4-4ab9-93aa-c19957985e56
akiflow-platform: mac
akiflow-version: 2.67.9
origin: https://web.akiflow.com
referer: https://web.akiflow.com/
```

---

## GET /api/v2/user

- **Method**: GET
- **Path**: `/api/v2/user`
- **Host**: `https://web.akiflow.com` (web app origin).
- **Purpose**: Get current user (v2 endpoint; may differ from `/user/me` on aki.akiflow.com).

**Request**

- Headers: Standard API headers (Bearer, `akiflow-client-id`, `akiflow-platform`, `akiflow-version`, `referer`). No `origin` (same-origin).
- **Web-only**: Session cookies (e.g. `akiflow_web_session`, `akiflow_web_token`, `XSRF-TOKEN`) and **`x-xsrf-token`** header (value = `XSRF-TOKEN` cookie, URL-decoded). Required if the app enforces CSRF/session.
- Body: none

**Response**

- Success: 200, JSON user object (no wrapper; flat):
  - `id`, `name`, `surname`, `email`, `email_verified`, `avatar`
  - `intercom_hash`, `intercom_hash_ios`, `intercom_hash_android`
  - `phone_country_code`, `phone_formatted`, `phone_normalized`, `phone_verified_at`
  - `ever_used_clients` (e.g. `["web","desktop","mobile"]`)
  - `ab_config` – feature flags (e.g. `aki_cs_enabled`, `aki_automations_v1`)
  - `referral_url`, `channel`, `trials_extended`, `has_payment_method`
  - `onboarding_answers` – work-clear-mind, improvement-wish, role, ideal-workday, sources, tools
  - `autologin_url`
  - `features` – boolean flags (aiProjects, phone, assistant202401, assistantVersion, gmailServerSide, etc.)
  - `products` – `akiflow` and `aki` with name, is_believer, is_trial, is_cancelled, plan_upgrades, activation_date, expiration_date
  - `onboarding_call`, `onboarding_call_booked`
  - `created_at`
  - `subscriptions` – array of { owner_id, owner_type, channel, subscription_id, status, plan_id, expiration_date }
  - `teams` – array (often empty)
- Errors: 401/403 if auth or CSRF invalid.

---

## PATCH /v5/user/settings

- **Method**: PATCH
- **Path**: `/v5/user/settings`
- **Host**: `https://api.akiflow.com` (v5 API, not aki.akiflow.com).
- **Purpose**: Update user settings (timezone, etc.).

**Request**

- Headers: Standard API headers + `content-type: application/json`.
- Body (JSON):
  - `client_id` (string): same as `akiflow-client-id` header, e.g. `7a513f56-b4c4-4ab9-93aa-c19957985e56`.
  - `settings`: object with at least:
    - `general`: array of `{ "key": string, "value": string | number, "updatedAt": number }` (e.g. `timezoneName`, `timezoneOffset`).

**Example body**

```json
{
  "client_id": "7a513f56-b4c4-4ab9-93aa-c19957985e56",
  "settings": {
    "general": [
      { "key": "timezoneName", "value": "Australia/Melbourne", "updatedAt": 1771122255635 },
      { "key": "timezoneOffset", "value": -660, "updatedAt": 1771122255635 }
    ]
  }
}
```

**Response**

- Success: 200, JSON:
  - `success` (bool), `message` (null or string)
  - `data`: object with `schemaVersion`, `updatedBy` (client id), and category arrays of `{ key, value, updatedAt }`:
    - `general` – timezone, onboarding, UI (e.g. timezoneName, timezoneOffset, menuBarIconOnly)
    - `tasks` – defaultCalendarForLock, defaultTasksDuration, compactViewMode, etc.
    - `ai` – autoProjects, aki, allowedSenders
    - `sidebars` – leftIsFloating, tutorial steps, sidebarMenuItemVisible_*
    - `notifications` – footer banners, reminder times, hasSeenWhatsNewForVersion
    - `planner` – sortings, lastTrackedInboxTasksCountDay, inboxEmptiedLastOn, etc.
    - `calendar` – dayStartStandardTime, timeFormat, conferenceSolution, calendarDensity, etc.
    - `timeSlots` – defaultCalendarForLock
    - `shareAvailability` – conferenceSolution, baseUrlPath, manual/recurrent buffers, eventTitle
    - `pinned_sections` – pinned_sections (e.g. week, month)
    - `meetWith` – pinnedContacts
    - `popups` – version popups, tooltips, survey.nps, productSurveysEnabled
    - `accordions` – menu/list/folder accordion state, ritual accordions
    - `rituals` – dailyShutdownLastShownOn, daysRatings, weeklyPlanningLastShownOn, etc.
    - `dailyStreaks` – inboxZeroStrikes, streaks, doneTasksThreshold, longestStreak, counters
    - `globalShortcuts` – global_primaryMeta_mac, global_primaryKey_mac, aki_startRecordingEnabled_*
    - `shortcuts` – meta_1, meta_2, meta_3 (list/calendar ids)
- Errors: 401 if auth invalid/expired.
