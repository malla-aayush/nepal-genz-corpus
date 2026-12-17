# Codebook

This file explains every column in `nepal_genz_posts_public` (the Parquet, CSV and sample files all have the same columns).

The dataset has **86,099 rows** (one per post), **49 columns** and **18,987 accounts**, each identified by a code instead of a username.

How to read the table:

- **Type**: `text` or `number`. Columns with values 0–1 are yes/no flags (1 = yes).
- **Filled**: the share of rows that have a value. A low figure usually means the column exists on only one platform (for example, followers and shares are TikTok only) or applies only to some posts (for example, posts with text in images).
- **Values / range**: the possible values, or the lowest and highest value.
- **†**: see the extra note on this column under "Additional notes" below.

All counts and figures were measured from the released data.

## Variables

| Variable | Type | Filled | Values / range | Meaning |
|---|---:|---:|---|---|
| `row_id` | text | 100% | 86,099 distinct | Unique ID for each row. It has no other meaning. |
| `author_pseudonym` † | text | 100% | 18,987 distinct | Code for the account that posted. The same account has the same code in every row. It cannot be turned back into a username. |
| `platform` | text | 100% | `tiktok`, `instagram` | Source platform. |
| `phase` † | text | 100% | `before_ban`, `before_protest`, `active_protest`, `political_transition`, `post_transition`, `aftermath` | Political phase, based on the posting date. The phases and their dates are listed in `README.md`. |
| `iso_year_week` | text | 100% | 56 distinct, e.g. `2025-W37` | Week of posting (ISO year and week number). Combined with `dow_npt`, it gives the exact posting date. |
| `hour_block_npt` | text | 100% | `00-05 night`, `06-11 morning`, `12-17 afternoon`, `18-23 evening` | Six-hour block of the posting time in Nepal time. |
| `dow_npt` | text | 100% | `Mon`, `Tue`, `Wed`, `Thu`, `Fri`, `Sat`, `Sun` | Day of the week in Nepal time. Combined with `iso_year_week`, it gives the exact posting date. |
| `language` † | text | 94% | 101 distinct | Language of the caption, detected automatically. Read the note below before counting posts by language. |
| `language_source` | text | 100% | `rule`, `fallback`, `platform`, `none` | How `language` was decided: our Nepali rules (`rule`), a general language-detection tool (`fallback`), the platform's own label (`platform`), or no label (`none`). |
| `script` | text | 100% | `devanagari`, `latin`, `mixed` | Writing system of the caption. |
| `translation_source_language` | text | 98% | 101 distinct | Language the translation tool detected before translating. |
| `caption_char_len` | number | 100% | 0–4060 | Number of characters in the caption. |
| `ocr_char_len` | number | 100% | 0–17183 | Number of characters of text read from images. |
| `transcript_char_len` | number | 100% | 0–22266 | Number of characters of transcribed speech. |
| `has_ocr` | number | 100% | 0–1 | 1 if any text was read from the post's images. |
| `has_transcript` | number | 100% | 0–1 | 1 if any speech was transcribed. |
| `text_source` | text | 98% | e.g. `caption`, `caption,ocr`, `caption,transcript`, `caption,ocr,transcript` | Which kinds of text the post has: caption, image text (`ocr`), speech (`transcript`), or a mix. Blank for the 1,410 posts with no text. |
| `text` | text | 98% | 84,018 distinct | All of the post's text in one column: the caption first, then image text after an `[OCR]` marker, then speech after a `[TRANSCRIPT]` marker. The text is as posted, except that usernames are replaced with codes and contact details with `[URL]`, `[EMAIL]`, `[PHONE]`, `[NUMBER]` or `[REDACTED]`. |
| `text_english` | text | 98% | 83,801 distinct | English version of `text`: a machine translation, or a copy of the original when it was already in English. See `translation_status`. |
| `text_ocr` | text | 46% | 38,225 distinct | Text read from the post's images. Also included in `text`. |
| `text_transcript` | text | 17% | 13,776 distinct | Speech transcribed from the post's audio or video. Also included in `text`. |
| `emoji_count` | number | 100% | 0–581 | Number of emoji in the caption. |
| `emoji_unique_count` | number | 100% | 0–257 | Number of different emoji in the caption. |
| `has_flag_np` | number | 100% | 0–1 | 1 if the caption contains the Nepali flag emoji. |
| `is_emoji_only` | number | 100% | 0–1 | 1 if the caption has emoji but no words. |
| `hashtags_common` | text | 66% | 16,204 distinct | The post's hashtags, keeping only those used by 50 or more posts. Rarer hashtags are left out because they can identify people. |
| `hashtag_count_total` | number | 100% | 0–101 | Number of hashtags the post had, including the ones left out. |
| `hashtag_count_rare_dropped` | number | 100% | 0–84 | Number of the post's hashtags left out because fewer than 50 posts used them. |
| `author_actor_role` † | text | 61% | `A`, `B`, `C`, `D` | Role of the account, coded by hand for 69 seed accounts only: `A` public figure, `B` movement organising account, `C` public commentary hub, `D` news or state institution. Blank means not coded. |
| `author_verified` | number | 50% | 0–1 | 1 if the account had the platform's verified badge. TikTok only. |
| `author_follower_bucket` | text | 50% | `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | The account's follower count, grouped into a range (bucket). TikTok only. |
| `likes_bucket` | text | 95% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Number of likes, grouped into a range (bucket). Blank where likes were hidden or not available. |
| `shares_bucket` | text | 50% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Number of shares, grouped into a range (bucket). TikTok only. |
| `comments_count_bucket` | text | 76% | `0`, `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M` | Number of comments, grouped into a range (bucket). Missing for about half of Instagram posts. |
| `views_bucket` | text | 64% | `1-10`, `11-100`, `101-1k`, `1k-10k`, `10k-100k`, `100k-1M`, `>1M` | Number of views, grouped into a range (bucket). All TikTok posts; about a quarter of Instagram posts. |
| `collection_route` † | text | 100% | `account`, `hashtag`, `sound`, `search` | How the post was found: from a seed account, a hashtag, a keyword search or a TikTok sound. `search` and `sound` are TikTok only. If a post was found more than once, this is the route of the copy we kept. |
| `location_bucket` | text | 100% | `inside_nepal`, `outside_nepal` | Rough guess, from hashtags and text, of whether the post was made inside or outside Nepal. Not a confirmed location. |
| `relevance_prob` | number | 100% | 0.1331–0.8581 | The classifier's score (0 to 1) for how likely the post is about the movement. Higher means more likely. |
| `is_relevant_classifier` | number | 100% | 0–1 | 1 if the classifier marked the post as about the movement (24,926 posts). The two labels below both start from these posts. |
| `is_relevant_ontopic` | number | 100% | 0–1 | **Main label.** 1 if the post is about the movement: the classifier's posts minus those removed by the topic check (23,713 posts). Use this one for most analyses. |
| `is_relevant_clean` | number | 100% | 0–1 | Optional, stricter check: the classifier's posts minus those removed by the language and keyword check (24,617 posts). Not used in the main label. For a stricter set, require both this and `is_relevant_ontopic` (23,424 posts). See `README.md`. |
| `translation_status` | text | 100% | `translated`, `passthrough`, `pending` | Whether the post was translated. `translated`: `text_english` is a machine translation. `passthrough`: the text was already in English, so `text_english` is a copy of `text`. `pending`: not translated; 1,410 of these 1,411 posts have no text. |
| `near_duplicate_cluster_id` | text | 3% | 713 distinct | ID of the group of near-copies the post belongs to. Posts with the same ID are near-copies of each other. Blank if the post is not in a group. |
| `near_duplicate_cluster_size` | number | 3% | 2–122 | Number of posts in the group. |
| `near_duplicate_cluster_authors` | number | 3% | 1–66 | Number of different accounts in the group. |
| `near_duplicate_position` | number | 3% | 1–122 | Order of the post within its group by posting time. 1 is the earliest post we saw. |
| `in_near_duplicate_cluster` | number | 100% | 0–1 | 1 if the post is in a group of near-copies. Groups were found automatically and not checked by hand. |
| `mention_public_actor_categories` | text | 1% | 28 distinct, e.g. `["movement account"]` | Types of public figures or organisations tagged in the post, as a list. Names are not included. |
| `n_mentions_public_actors` | number | 100% | 0–11 | Number of public figures or organisations tagged in the post. |

## Additional notes

### `author_pseudonym`

A few accounts posted a great deal: the busiest 1% made **42% (Instagram) and 53% (TikTok)** of movement-related posts. Posts from one account are not independent, so group by `author_pseudonym` when calculating confidence intervals or standard errors. Otherwise results will look more certain than they are.

### `phase`

We assigned the phases ourselves; the platforms do not provide them. They are the six phases used in the accompanying paper. The dates and events behind each phase, and a statistical check on them, are in the phase section of `README.md`.

The paper's analysis ends on 12 June 2026, but `aftermath` here runs to 18 June, the end of our collection. This adds 389 TikTok posts that the paper does not cover.

Because `iso_year_week` and `dow_npt` together give the exact date, `phase` adds no further date detail.

### `collection_route`

How a post was found affects what ends up in the dataset. Posts found through seed accounts, hashtags, keyword searches and TikTok sounds are different kinds of samples.

Instagram posts come from two routes only, `account` and `hashtag`. `search` and `sound` exist on TikTok only. To compare the two platforms, use only `account` and `hashtag` posts, or report results separately for each route.

### `language`

Use this column with care. Our Nepali rules run first, so Nepali in Devanagari and in Latin letters (`ne-Latn`) is not mistaken for Hindi or English. But the language was detected on the whole caption, hashtags included, so a Nepali caption with English hashtags may be labelled English.

This is not the language measure used in the accompanying paper. The paper removes hashtags, mentions and links before detecting the language. `language_source` shows which method gave each label.

### `author_actor_role`

We coded 69 prominent accounts by hand into four roles:

| Code | Role | Accounts | Posts | What it covers |
|---|---|---:|---:|---|
| `A` | Public figure | 29 | 7,488 | Named individuals with a public profile: elected officials, candidates, and well-known commentators and creators posting under their own name. |
| `B` | Movement organising account | 8 | 3,079 | Accounts run by or for the movement itself, used for coordination and announcements rather than personal expression. |
| `C` | Public commentary hub | 13 | 19,746 | High-volume aggregator and commentary accounts that circulate movement content without being news organisations or movement bodies. |
| `D` | News or state institution | 19 | 21,807 | Domestic and international news organisations, and official state accounts. |

Two cautions:

- These 69 accounts were chosen because they are prominent, so this is not a classification of all accounts. They post a lot, so they make up 61% of all posts, while the other 18,918 accounts are blank. A blank means *not coded*, not *ordinary account*.
- The line between `C` and `D` is a judgement call. Both share news-like content. `D` is for organisations that present themselves as news outlets or state bodies; `C` is for accounts that collect and comment on content without being either.

### Engagement buckets (likes, views, shares, comments, followers)

To make posts harder to trace, these numbers are grouped into ranges (buckets) instead of exact counts. Each range is ten times larger than the one before. For example, a post with 4,732 likes has `likes_bucket` = `1k-10k`.

You can use these columns to rank or roughly compare posts, for example to see whether one group of posts tends to get more views. You cannot add up or average exact numbers from them.

The numbers were recorded when we collected each post, so older posts have had more time to gather likes and views. See "Engagement" in `README.md`.

### Near-copy columns

Groups of near-copies were found automatically, by comparing text and images. Being in the same group means the posts look very similar. It does not show that one copied another, that the accounts worked together, or who posted first on the platform.

### Mention columns

`mention_public_actor_categories` and `n_mentions_public_actors` count only tags of known public figures and organisations. Most tags in posts are of other accounts, and are not counted here.
