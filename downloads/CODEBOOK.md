# Codebook

This file describes the variables in `nepal_genz_posts_public`.

The dataset contains **86,099 rows**, one row per post, **49 variables**, and **18,987 pseudonymous accounts**.

`Filled` is the share of rows with a non-empty value. Variables with low filled rates usually apply only to the movement-related subset, defined by `is_relevant_ontopic = 1`, or to posts where the relevant media or metadata were available.

Counts, value ranges, and filled rates were measured from the released data file.

## Variables

| Variable | Type | Filled | Values / range | Meaning |
|---|---:|---:|---|---|
| `row_id` | text | 100% | 86,099 distinct | Row identifier. Carries no analytic meaning. |
| `author_pseudonym` † | text | 100% | 18,987 distinct | Pseudonymised account identifier. The same account has the same value across posts. The value is a salted hash and cannot be reversed without the project salt, which is not distributed. |
| `platform` | text | 100% | `tiktok`, `instagram` | Source platform. |
| `phase` † | text | 100% | 7 distinct | Movement phase assigned from the posting date. See the phase table in `README.md`. |
| `iso_year_week` | text | 100% | 56 distinct | Calendar week of posting, reported as ISO year-week instead of exact date. |
| `hour_block_npt` | text | 100% | `00-05 night`, `06-11 morning`, `12-17 afternoon`, `18-23 evening` | Six-hour block of the posting time in Nepal time. |
| `dow_npt` | text | 100% | `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat`, `Sun` | Day of week in Nepal time. |
| `language` † | text | 94% | 101 distinct | Language label from processing. See note below before using this field for language analysis. |
| `language_source` | text | 100% | `rule`, `fallback`, `platform`, `none` | Method used to assign the language label. |
| `script` | text | 100% | `devanagari`, `latin`, `mixed` | Writing system detected in the caption. |
| `translation_source_language` | text | 98% | 101 distinct | Source language detected by the translation system. |
| `caption_char_len` | number | 100% | 0–4060 | Character length of the caption. |
| `ocr_char_len` | number | 100% | 0–17183 | Character length of text recognised from images. |
| `transcript_char_len` | number | 100% | 0–22266 | Character length of speech transcribed from audio. |
| `has_ocr` | number | 100% | 0–1 | Whether any image text was recognised. |
| `has_transcript` | number | 100% | 0–1 | Whether any speech was transcribed from audio. |
| `text_source` | text | 98% | 8 distinct | Text layers available for the post and used in processing. |
| `text` | text | 98% | 84,018 distinct | Caption, image text, and speech transcript combined into one field. Image text appears after an `[OCR]` marker and speech after a `[TRANSCRIPT]` marker. Text is otherwise verbatim except for pseudonymised mentions and handles, and contact details replaced by `[URL]`, `[EMAIL]`, `[PHONE]`, `[NUMBER]` or `[REDACTED]`. |
| `text_english` | text | 98% | 83,801 distinct | English version of `text`: a machine translation, or the original text when it was already in English. See `translation_status`. |
| `text_ocr` | text | 46% | 38,225 distinct | Text recognised from the post’s images. This text is also included inside `text` when available. |
| `text_transcript` | text | 17% | 13,776 distinct | Speech transcribed from the post’s audio. This text is also included inside `text` when available. |
| `emoji_count` | number | 100% | 0–581 | Total number of emoji in the caption. |
| `emoji_unique_count` | number | 100% | 0–257 | Number of distinct emoji in the caption. |
| `has_flag_np` | number | 100% | 0–1 | Whether the Nepali flag emoji appears in the caption. |
| `is_emoji_only` | number | 100% | 0–1 | Whether the caption contains emoji but no words. |
| `hashtags_common` | text | 66% | 16,204 distinct | Hashtags retained after the rarity filter. Only hashtags used by 50 or more posts are shown. Rarer hashtags are withheld because they may be identifying. |
| `hashtag_count_total` | number | 100% | 0–101 | Number of hashtags on the post before the rarity filter. |
| `hashtag_count_rare_dropped` | number | 100% | 0–84 | Number of hashtags removed from the post because they were used by fewer than 50 posts. |
| `author_actor_role` † | text | 61% | `A`, `B`, `C`, `D` | Coded account role from the curated seedlist: `A` public figure, `B` movement organising account, `C` public commentary hub, `D` news or state institution. See the note below. Blank means the account was not classified, not that it was ordinary or unaffiliated. |
| `author_verified` | number | 50% | 0–1 | Whether the account had a platform verification badge. TikTok only; blank on Instagram, where the flag was not collected. |
| `author_follower_bucket` | text | 50% | `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Account follower count reported as a band. |
| `likes_bucket` | text | 95% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Likes reported as a band. Blank where the count was unavailable or hidden. |
| `shares_bucket` | text | 50% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Shares reported as a band. |
| `comments_count_bucket` | text | 76% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M` | Comment count reported as a band. |
| `views_bucket` | text | 64% | `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Views reported as a band. Available mainly for TikTok. |
| `collection_route` † | text | 100% | `account`, `hashtag`, `sound`, `search` | Route through which the post entered the dataset. `search` and `sound` occur on TikTok only. When the same post was found through more than one route, one record was kept and this field gives the route of that record. |
| `location_bucket` | text | 100% | `inside_nepal`, `outside_nepal` | Rough inferred location category based on hashtags and text. This is not a verified user location. |
| `relevance_prob` | number | 100% | 0.1331–0.8581 | Classifier score for whether the post is about the movement, from 0 to 1. |
| `is_relevant_classifier` | number | 100% | 0–1 | Raw classifier decision for movement relevance. |
| `is_relevant_clean` | number | 100% | 0–1 | Relevance decision after basic quality filtering. |
| `is_relevant_ontopic` | number | 100% | 0–1 | Final movement-related indicator used to define the main analysis subset. |
| `translation_status` | text | 100% | `translated`, `passthrough`, `pending` | Translation outcome. `translated`: `text_english` is a machine translation. `passthrough`: the text was judged to be English already, so `text_english` repeats the original text. `pending`: no translation; 1,410 of these 1,411 posts have no text at all. |
| `near_duplicate_cluster_id` | text | 3% | 713 distinct | Identifier for a group of near-identical posts. Posts with the same value belong to the same near-duplicate group. |
| `near_duplicate_cluster_size` | number | 3% | 2–122 | Number of posts in the near-duplicate group. |
| `near_duplicate_cluster_authors` | number | 3% | 1–66 | Number of distinct accounts represented in the near-duplicate group. |
| `near_duplicate_position` | number | 3% | 1–122 | Position of the post within the near-duplicate group by observed posting time. A value of 1 is the earliest observed post in the group. |
| `in_near_duplicate_cluster` | number | 100% | 0–1 | Whether the post belongs to a near-duplicate group. Groups are algorithmic and have not been manually validated. |
| `mention_public_actor_categories` | text | 1% | 28 distinct | Categories of public figures or organisations tagged in the post, stored as a list. Names are not included. |
| `n_mentions_public_actors` | number | 100% | 0–11 | Number of public figures or organisations tagged in the post. |

## Additional notes

### `author_pseudonym`

Use `author_pseudonym` when estimating uncertainty or clustering standard errors. The busiest 1% of accounts produced **42% to 53%** of movement-related posts, so treating rows as independent will produce uncertainty estimates that are too narrow.

### `phase`

The `phase` column was assigned by the authors. It is not a platform field. Boundary dates, defining events, and a check against statistically detected shifts in posting volume are given in the phase section of `README.md`.

This variable identifies dates more precisely than `iso_year_week`. For example, a `ban_active` post falls within a four-day window, even though the public date field is reported only as an ISO week.

### `collection_route`

The collection route affects what appears in the dataset. Posts entered through account seedlists, hashtags, keyword search, and shared audio tracks are not equivalent sampling frames.

Instagram posts entered through two routes only, `account` and `hashtag`; `search` and `sound` exist on TikTok only. Cross-platform comparisons should therefore be restricted to, or stratified by, the shared routes.

### `language`

The `language` field should be used with caution. A rule-based Nepali detector runs first, so Devanagari Nepali and Romanised Nepali (`ne-Latn`) are not mislabelled as Hindi or English, but detection runs on the full caption including hashtags, so the field may still over-report English when Latin-script hashtags are present. It is not the corrected caption-language measure used in the accompanying paper, which removes hashtags, mentions, and links before detection. `language_source` records which method assigned each label.

### `author_actor_role`

A small number of accounts were hand-coded into four roles. The codes are:

| Code | Role | Accounts | Posts | What it covers |
|---|---|---:|---:|---|
| `A` | Public figure | 29 | 7,488 | Named individuals with a public profile: elected officials, candidates, and well-known commentators and creators posting under their own name. |
| `B` | Movement organising account | 8 | 3,079 | Accounts run by or for the movement itself, used for coordination and announcements rather than personal expression. |
| `C` | Public commentary hub | 13 | 19,746 | High-volume aggregator and commentary accounts that circulate movement content without being news organisations or movement bodies. |
| `D` | News or state institution | 19 | 21,807 | Domestic and international news organisations, and official state accounts. |

Two cautions. The coding is a hand-built list covering 69 accounts in total, so
it is a deliberate sample of prominent actors rather than a classification of
the corpus. Those 69 accounts are unusually prolific, so they account for 61% of
all posts while the remaining 18,918 accounts are blank. A blank therefore means
*not classified*, not *ordinary account*.

The boundary between `C` and `D` is a judgement. Both circulate news-like
content; `D` was reserved for organisations that identify as news outlets or as
state bodies, and `C` for accounts that aggregate and comment without that
status.

### Engagement buckets

Engagement variables are reported in bands rather than exact counts. These fields support broad comparison and ranking, but not exact arithmetic on engagement totals.

### Near-duplicate fields

Near-duplicate groups are generated algorithmically using text and image similarity methods. They identify posts with highly similar content, but they do not prove copying, coordination, or direction of influence.

### Mention fields

`mention_public_actor_categories` and `n_mentions_public_actors` describe mentions of identifiable public actors only. Most mentions do not name identifiable public actors and are not included in these fields.
