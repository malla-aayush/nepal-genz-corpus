# Nepal Gen-Z Movement Social Media Corpus

*Post Text and Derived Labels from Instagram and TikTok, 2025–2026*

Version 1.0.0\
DOI: [10.5281/zenodo.25271820](https://doi.org/10.5281/zenodo.25271820)

## About the dataset

This dataset brings together public Instagram and TikTok posts collected around Nepal’s Gen-Z protest movement of September 2025. It covers posts published between June 2025 and June 2026, including the months leading up to the protests, the protests themselves, and their aftermath.

For each post, the dataset gives the text we could find in three places: the caption, text shown in images, and speech in videos. Each source is kept in its own column and also combined into one text column. The dataset also includes:

- an English version of the text;
- basic post information, with some details made less precise to protect privacy (for example, likes and views are given as ranges, not exact numbers);
- how each post was collected; and
- labels we added, such as whether a post is about the movement, which political phase it belongs to, its language and script, and whether it is a near-copy of other posts.

The dataset can support research on protest communication, posts in more than one language, the link between text, images and speech, differences between Instagram and TikTok, and how the way data is collected shapes what a dataset contains.

## Files

| File | Description |
|---|---|
| `nepal_genz_posts_public.parquet` | Full dataset in Parquet format. |
| `nepal_genz_posts_public.csv.gz` | The same rows as a compressed CSV file. |
| `nepal_genz_posts_public_sample.csv` | The first 500 rows, uncompressed, for quick inspection. |
| `CODEBOOK.md` | Column definitions, data types, coverage, and value ranges. |

The files can be opened with standard data-analysis software. No custom software is required.

## Dataset size and coverage

The dataset contains 86,099 posts:

- 42,756 Instagram posts
- 43,343 TikTok posts

Among these, 23,713 posts are labelled as movement-related, indicated by `is_relevant_ontopic = 1`.

The posts come from 18,987 accounts, each identified by a code instead of a username. The posts run from ISO week 2025-W22 (the week starting 26 May 2025) to 2026-W25 (the week ending 21 June 2026). Each row is one post, and the dataset has 49 columns.

## Data collection

We collected the posts between 27 May and 18 June 2026, after the events, using Apify scraping tools for public Instagram and TikTok content. Because of this, the dataset only contains posts that were still public when we collected them. Posts that had been deleted or made private by then are missing.

We used four collection routes:

- 41 Instagram and 36 TikTok accounts from a manually curated seed list;
- the same 23 hashtags on both platforms;
- 19 TikTok keyword searches covering English, Romanised Nepali, and Nepali written in Devanagari; and
- 31 TikTok sounds repeatedly used in movement-related posts.

The account lists included public figures, institutional and news accounts, accounts created around the movement, and pre-existing public pages that became active during it. Public figures and pre-existing pages were included only when they were relevant to the movement and had at least 20,000 followers.

The `collection_route` column records how each post entered the dataset. Some posts were found through more than one route. We kept only one copy of each post, and `collection_route` gives the route of the copy we kept, so it does not list every route that found the post.

## Text from captions, images, and speech

A post’s message may be in its caption, in text shown in an image, or in what someone says in a video. The dataset keeps these separate, so they can be studied on their own or together.

Text in images was read automatically with EasyOCR (optical character recognition), using its English and Nepali Devanagari models. Speech was turned into text automatically with Whisper large-v3, run through faster-whisper.

The combined `text` field contains all available text for a post:

- caption text appears first;
- text extracted from images follows an `[OCR]` marker; and
- transcribed speech follows a `[TRANSCRIPT]` marker.

Image text and speech transcripts are also given on their own in `text_ocr` and `text_transcript`. The `text_source` column shows which of the three sources each post has.

## English translation

Captions, image text and speech transcripts were translated into English automatically with NLLB-200 (the smaller, 600-million-parameter version). Each of the three was translated on its own and then joined together, so that the image text and speech after the `[OCR]` and `[TRANSCRIPT]` markers were also translated.

Text that was already in English was copied over without translation. The English version is in `text_english`, and the original text stays in `text` for comparison. 1,411 posts have no English version; 1,410 of them have no text at all. The `translation_status` column shows which case applies to each post.

## Language and script labels

Each post has a language label and a script (writing system) label, both assigned automatically. A set of hand-written rules first looks for Nepali, in Devanagari or in Latin letters (Romanised Nepali). If the rules cannot decide, we used the language reported by the platform or a general language-detection tool instead. The `language_source` column shows which method gave each label.

The language was detected on the whole caption, hashtags included. A Nepali caption with English hashtags may therefore be labelled as English. Treat counts by language as approximate, and see the note on `language` in the codebook.

## Movement-relevance labels

Many posts in the collection are not about the movement. To find the ones that are, we used an automatic classifier and then two separate checks on its results. Each result is kept in its own column.

1. **Automatic classifier.** A model trained on hand-labelled posts (a logistic-regression classifier on multilingual E5 text embeddings, trained separately for each platform) marked 24,926 posts as about the movement. Result: `is_relevant_classifier`. Its score for each post is in `relevance_prob`.

The two checks below were each applied to these 24,926 posts. They were run separately, not one after the other.

2. **Topic check (used for the final label).** A language model (Qwen2.5-14B, run on our own computer) read the posts. We removed a post only when the model judged it off-topic and there was a second clear sign, such as a reference to protests in another country. 23,713 posts remain. Result: `is_relevant_ontopic`. **This is the main label. Use `is_relevant_ontopic = 1` for most analyses.**
3. **Language and keyword check (optional, stricter).** This check removes posts that are not in Nepali, English or Hindi, unless they contain a movement keyword or come from one of our seed accounts. 24,617 posts remain. Result: `is_relevant_clean`. It is not part of the main label, because language detection is unreliable on short captions made mostly of hashtags (see "Language and script labels"). Of the 309 posts it removes, 289 pass the topic check. Most of these are captions made only of hashtags, such as `#nepal #genz`, or news about Nepal in other languages, but a few are clearly off-topic.

If you want a stricter set, keep only posts with both `is_relevant_ontopic = 1` and `is_relevant_clean = 1`. This gives 23,424 posts.

These labels come from models and rules, so they will contain mistakes. How well they work is reported in the accompanying paper.

## Other labels we added

- **Near-copies.** Posts with almost the same text or images are grouped together. Groups were found automatically, by comparing text (MinHash) and images (perceptual hashing).
- **Account role.** `author_actor_role` gives a role we coded by hand for 69 prominent accounts on our seed list, such as public figure or news outlet. All other accounts are blank.
- **Location.** `location_bucket` gives a rough guess, from hashtags and text, of whether a post was made inside or outside Nepal.

The codebook explains each of these columns.

## Political phases

We placed each post in one of six political phases, based on the date it was posted (in Nepal time). We chose the phases and their dates ourselves, based on events; the platforms do not provide them. They are the same phases used in the accompanying paper.

| Phase | Dates (Nepal time) | Posts | Movement-related posts | What marks it |
|---|---|---:|---:|---|
| `before_ban` | 1 Jun 2025 – 3 Sep 2025 | 9,826 | 1,047 | Before the government restricted social media |
| `before_protest` | 4 Sep 2025 – 7 Sep 2025 | 1,265 | 672 | Social media restrictions begin on 4 September; street protests have not yet started |
| `active_protest` | 8 Sep 2025 – 12 Sep 2025 | 10,118 | 7,737 | Street protests begin on 8 September; the ban is lifted and the prime minister resigns on 9 September; an interim government is formed on 12 September |
| `political_transition` | 13 Sep 2025 – 30 Sep 2025 | 5,299 | 2,789 | The weeks after the interim government was formed |
| `post_transition` | 1 Oct 2025 – 26 Mar 2026 | 34,983 | 6,864 | The months under the interim government |
| `aftermath` | 27 Mar 2026 – 18 Jun 2026 | 24,608 | 4,604 | A new prime minister is appointed on 27 March 2026 |

"Movement-related posts" are those with `is_relevant_ontopic = 1`.

The paper's analysis window ends on 12 June 2026, but our collection ran until 18 June. The dataset keeps the 389 posts from 13–18 June (all from TikTok; 24 of them movement-related) in the `aftermath` phase. To match the paper exactly, leave them out.

As a check, we used a statistical method (changepoint detection) to find days when the number of posts per day changed sharply. It found changes on:

- 4 September 2025;
- 29 September 2025;
- 26 February 2026; and
- 27 May 2026.

The start of `before_protest` falls on exactly one of these dates. The starts of `active_protest`, `political_transition` and `post_transition` are within two to nine days of one. The start of `aftermath` is 29 days from the nearest change, because it marks a political event, not a change in how much people posted.

## Pseudonymisation and privacy

Usernames are replaced with codes, made with a one-way method (a salted hash). An account has the same code in every row, so all posts from one account can be grouped together. The secret value used to make the codes (the salt) is not shared, so the codes cannot be turned back into usernames.

Usernames mentioned inside the text are replaced with codes such as `@user_<code>`. We also replaced:

- web links with `[URL]`;
- email addresses with `[EMAIL]`;
- telephone numbers with `[PHONE]`;
- long card or account numbers with `[NUMBER]`; and
- passcodes and similar sensitive strings with `[REDACTED]`.

These replacements were made automatically by matching patterns, and text read from images can be messy. Contact details written in unusual ways may therefore remain. Please tell us if you find anything that should have been removed.

To make posts harder to trace, some information is less precise than on the platforms:

- **Time of posting** is given as a six-hour block (for example, `06-11 morning`), not the exact time. The date is given as an ISO week (for example, `2025-W37`) and a day of the week (`dow_npt`). Together these give the exact date of each post, so the dataset does **not** hide posting dates.
- **Likes, views, shares, comments and followers** are grouped into ranges (buckets) instead of exact counts. For example, a post with 4,732 likes is shown as `1k-10k`.
- **Hashtags** used by fewer than 50 posts are left out, because rare hashtags can identify people. `hashtag_count_rare_dropped` shows how many were left out of each post.

### Pseudonymised does not mean anonymous

Pseudonymised means usernames are replaced with codes. It does not mean people cannot be identified. The post text is still included, and about 95% of captions appear only once in the dataset. Searching online for a caption may therefore lead back to the original post and account. Please treat the dataset as personal data. See "Licence and responsible use" below for how we ask you to use it.

## Potential research uses

The dataset may be useful for studying:

- communication across different phases of a protest movement;
- differences between Instagram and TikTok;
- Nepali, English, Romanised Nepali, and code-switched text;
- relationships between captions, image text, and speech;
- how collection routes shape the contents of social media datasets;
- uncertainty when a small number of accounts contribute a large share of posts; and
- the circulation of repeated or near-duplicate material during rapidly changing political events.

## Important considerations for analysis

Several features of the dataset can produce misleading results if they are ignored.

### Account concentration

A few accounts posted a great deal. The most active 1% of accounts made 42% (Instagram) and 53% (TikTok) of movement-related posts. Posts from the same account are not independent, so treating every row as separate makes results look more certain than they are. Group by `author_pseudonym` when calculating confidence intervals or standard errors.

### Collection routes

Posts found through accounts, hashtags, keyword searches and sounds are different kinds of samples. Each route picks up a different part of a platform, so results can differ by route.

A figure calculated over the whole dataset mixes all four routes. It is not an estimate for Instagram, TikTok or Nepali social media as a whole.

To compare Instagram with TikTok, use only the two routes used on both platforms (accounts and hashtags), or report results separately for each `collection_route`.

### Engagement

Likes, views, shares, comments and followers are given as ranges (buckets), not exact numbers. You can use them to rank or roughly compare posts, but not to add up or average exact figures.

These numbers were recorded on the day we collected each post. Posts from the protests had been online for about nine months by then, while posts from the aftermath had been online for ten weeks at most. Older posts have had more time to gather likes and views, so compare engagement across phases with care.

Followers, shares and the verified badge are available for TikTok only. Views and comments are missing for many Instagram posts.

### Text availability

Not every post has all three kinds of text. Image text is much more common on Instagram, and speech much more common on TikTok. A difference between platforms in the combined `text` column may therefore come from what we could extract, not only from what people posted. Use `text_source`, `text_ocr` and `text_transcript` to see what each post had.

## Known limitations

- We have not measured how accurate the language labels are. A sample has been set aside for checking but not yet labelled, so treat counts by language as approximate.
- Near-copy groups were found automatically and have not been checked by hand.
- `author_actor_role` is filled in only for 69 accounts from our seed list. A blank means the account was not coded, not that it is an ordinary or unaffiliated account.
- `location_bucket` is a guess from hashtags and text, not a confirmed location.
- We have not checked the speech transcripts against correct versions. Nepali, mixed-language and chanting audio may be transcribed wrongly, and those mistakes carry into the English translations.
- Posts deleted or made private before we collected them are missing.
- The relevance labels and other labels we added come from rules or models, so they will contain mistakes.

Further methodological and validation details are provided in the accompanying paper.

## Licence and responsible use

This dataset is released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). Attribution is required.

The licence covers the dataset as we release it, including its structure, the labels we added, this README and the codebook. The dataset contains public social media text, so you are responsible for making sure your work follows the law, platform rules, your institution's ethics requirements and the privacy guidance here.

The posts concern participation in a politically sensitive movement. Please do not:

- attempt to identify people represented in the dataset;
- contact users based on information in the dataset;
- create profiles of individual users; or
- publish text or examples that could reasonably lead to someone’s identification.

## Citation

Please cite the dataset using its DOI: [https://doi.org/10.5281/zenodo.25271820](https://doi.org/10.5281/zenodo.25271820)

If you use the dataset together with the accompanying paper, please cite both the dataset and the paper.

## Corrections and removal requests

Corrections will be released as new versions of the dataset record, with a note describing what changed. Privacy and removal requests will be reviewed when the relevant records can be identified.

## Contact

Aayush Malla\
mallaaayush59@gmail.com
