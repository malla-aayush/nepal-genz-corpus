# Nepal Gen-Z Movement Social Media Corpus

*Post Text and Derived Labels from Instagram and TikTok, 2025–2026*

Version 1.0.0\
DOI: [10.5281/zenodo.25271820](https://doi.org/10.5281/zenodo.25271820)

## About the dataset

This dataset brings together public Instagram and TikTok posts collected around Nepal’s Gen-Z protest movement of September 2025. It covers posts published between June 2025 and June 2026, including the months leading up to the protests, the protests themselves, and their aftermath.

For each post, the dataset provides available text from the caption, images, and speech. These sources are stored separately and combined into a single text field. The release also includes English machine translations, coarsened metadata, the route through which each post was collected, and derived variables describing movement relevance, political phase, language and script, account role, and near-duplicate grouping.

The dataset can support research on protest communication, multilingual and multimodal social media, cross-platform comparison, and the effects of collection methods on the composition of social media corpora.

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

The posts come from 18,987 pseudonymous accounts. Coverage extends from ISO week 2025-W22 to 2026-W25. Each row represents one post, and the main dataset contains 49 columns.

## Data collection

We collected the posts retrospectively between 27 May and 18 June 2026 using Apify scrapers for public Instagram and TikTok content. Because collection took place after the events, the dataset includes only posts that were still publicly accessible at the time of retrieval. Posts deleted or made private before collection are not included.

We used four collection routes:

- 41 Instagram and 36 TikTok accounts from a manually curated seed list;
- the same 23 hashtags on both platforms;
- 19 TikTok keyword searches covering English, Romanised Nepali, and Nepali written in Devanagari; and
- 31 TikTok sounds repeatedly used in movement-related posts.

The account lists included public figures, institutional and news accounts, accounts created around the movement, and pre-existing public pages that became active during it. Public figures and pre-existing pages were included only when they were relevant to the movement and had at least 20,000 followers.

The `collection_route` field records how each retained post entered the dataset. When more than one route returned the same post, we kept one record and retained the collection route attached to that record.

## Text from captions, images, and speech

A post’s message may appear in its caption, in text displayed in an image, or in speech. The dataset preserves these sources separately so researchers can study them individually or together.

Image text was extracted with EasyOCR using its English and Nepali Devanagari models. Speech was transcribed with Whisper large-v3 through faster-whisper.

The combined `text` field contains all available text for a post:

- caption text appears first;
- text extracted from images follows an `[OCR]` marker; and
- transcribed speech follows a `[TRANSCRIPT]` marker.

Image text and speech transcripts are also available separately in `text_ocr` and `text_transcript`. The `text_source` field records which sources are available for each post.

## English translation

Caption text, image text, and speech transcripts were translated into English using the distilled 600-million-parameter version of NLLB-200. The three text sources were translated separately and then combined so that material appearing after the `[OCR]` and `[TRANSCRIPT]` markers was not lost.

Text identified as English was copied without translation. The English rendering is stored in `text_english`, while the original-language text remains available for comparison.

## Language and script labels

The dataset includes derived labels for language and writing system. A rule-based detector identifies Devanagari Nepali and Romanised Nepali. When the rule-based system cannot assign a language, the pipeline uses the platform-provided language label or a statistical detector as a fallback. The `language_source` field records which method produced the label.

Language detection was performed on the full caption, including hashtags. Captions containing English or Latin-script hashtags may therefore be labelled as English even when the main text is in Nepali. Language distributions should be interpreted with this limitation in mind and alongside the language guidance in the codebook.

## Movement-relevance labels

The full collection includes posts that are not directly related to the movement. We assigned movement relevance in three stages and retained the result of each stage as a separate field.

1. **Initial classifier.** A logistic-regression classifier was trained separately for each platform using multilingual E5 sentence embeddings and hand-labelled posts. It labelled 24,926 posts as relevant. The result is stored in `is_relevant_classifier`.
2. **Language and keyword filtering.** We removed posts written in languages other than Nepali, English, or Hindi when they contained no movement keyword and did not come from a seed-list account. This left 24,617 posts, recorded in `is_relevant_clean`.
3. **On-topic filtering.** A post was removed only when a locally run Qwen2.5-14B model judged it to be off-topic and additional evidence supported that decision, such as an explicit reference to protests in another country. The final label identifies 23,713 movement-related posts and is stored in `is_relevant_ontopic`.

These labels are model- and rule-derived estimates, not ground truth. Their validation and limitations are discussed in the accompanying paper.

## Other derived variables

Near-duplicate groups were created using MinHash text similarity and perceptual image hashing. The `author_actor_role` field gives a hand-coded role for 69 accounts on the curated seed list, and `location_bucket` gives a rough inside-or-outside-Nepal category inferred from hashtags and text. The codebook describes each of these fields in detail.

## Political phases

We assigned each post to a political phase using its publication date in Nepal time. The `phase` field is therefore author-defined rather than directly measured from the platforms. The seven phases, their boundaries, and the events used to define them are listed below.

| Phase | Dates (Nepal time) | Posts | Defining event |
|---|---|---:|---|
| `pre_ban_baseline` | 1 Jun 2025 – 31 Aug 2025 | 9,474 | Baseline period before movement activity |
| `pre_ban_buildup` | 1 Sep 2025 – 3 Sep 2025 | 352 | Corruption discourse intensifies ahead of the ban |
| `ban_active` | 4 Sep 2025 – 7 Sep 2025 | 1,265 | Government blocks 26 social platforms |
| `protest_active` | 8 Sep 2025 – 12 Sep 2025 | 10,118 | Street protests; 9 Sept resignation of the prime minister |
| `transition` | 13 Sep 2025 – 30 Sep 2025 | 5,299 | Interim government formed under Sushila Karki |
| `post_consolidation` | 1 Oct 2025 – 31 Mar 2026 | 37,006 | Politics settles into ordinary contention |
| `aftermath` | 1 Apr 2026 – 18 Jun 2026 | 22,585 | Long tail of commemoration and electoral politics |

As an independent check, we applied changepoint detection to daily posting volume. The analysis identified shifts on:

- 4 September 2025;
- 29 September 2025;
- 26 February 2026; and
- 27 May 2026.

The beginning of the platform-ban phase coincides exactly with a detected shift. Most other phase boundaries fall within two to nine days of a detected change. The aftermath boundary is 34 days from the nearest shift because it marks a political development rather than a change in posting volume.

## Pseudonymisation and privacy

Usernames are replaced with salted hashes. The same account receives the same pseudonymous code throughout the dataset, allowing posts from one account to be linked across rows. The salt is not distributed, so the original usernames cannot be recovered directly from the released identifiers.

Mentions inside post text are replaced with pseudonymous handles such as `@user_<code>`. The processing pipeline also replaces:

- web links with `[URL]`;
- email addresses with `[EMAIL]`;
- telephone numbers with `[PHONE]`;
- long card or account numbers with `[NUMBER]`; and
- passcodes and similar sensitive strings with `[REDACTED]`.

This replacement is pattern-based, and OCR output can be noisy. Contact information written in unusual formats may therefore remain. Please notify us if you find information that should have been removed.

Exact timestamps are replaced with ISO weeks, and engagement values are reported in order-of-magnitude bands. Hashtags used by fewer than 50 posts are withheld. The `hashtag_count_rare_dropped` field records how many hashtags were removed from each post.

### Pseudonymised does not mean anonymous

This dataset is pseudonymised, not anonymised. The distinction is important because the post text remains available and approximately 95% of non-empty captions appear only once in the dataset. Searching for a distinctive passage online may lead back to the original post and account. Researchers should therefore treat the dataset as containing personal data. See "Licence and responsible use" below for how we ask the data to be used.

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

Use `author_pseudonym` when estimating uncertainty or resampling the data. The most active 1% of accounts produced between 42% and 53% of movement-related posts. Treating every row as independent will therefore produce uncertainty estimates that are too narrow.

### Collection routes

Posts collected through accounts, hashtags, keyword searches, and shared sounds do not represent equivalent samples. Each route captures a different part of a platform, and estimated rates can vary across routes.

A rate calculated over the entire corpus is a weighted mixture of these collection routes. It should not be interpreted as an estimate for Instagram, TikTok, or Nepali social media as a whole.

For cross-platform comparisons, restrict the analysis to the two routes used on both platforms (accounts and hashtags), or report results separately by `collection_route`.

### Engagement

Engagement values are reported in bands. These fields support ranking and broad comparison, but they should not be used to calculate exact engagement totals or differences.

Engagement was measured when the posts were collected. Posts from the protest period had been online for approximately nine months, whereas posts from the aftermath had been online for no more than about ten weeks. Cumulative engagement is therefore not directly comparable across phases unless the difference in observation time is addressed.

### Text availability

Not every post contains all three sources of text. Image text is much more common on Instagram, while speech transcripts are much more common on TikTok. Cross-platform differences in the combined `text` field may therefore reflect what could be extracted from each platform as well as differences in what users posted. Use `text_source`, `text_ocr`, and `text_transcript` when evaluating which material was available for each post.

## Known limitations

- The language detector has no measured accuracy. A validation sample was drawn but has not yet been labelled, so language distributions should be treated as approximate.
- Near-duplicate groups were generated algorithmically and have not been manually validated.
- `author_actor_role` is populated only for accounts on the curated seed list. A blank value means that the account was not classified, not that it was ordinary or unaffiliated.
- `location_bucket` is inferred from hashtags and text. It is not a verified user location.
- Speech-transcript quality has not been evaluated against reference transcripts. Nepali, mixed-language, and chant-heavy audio may contain transcription errors, and these errors carry into the English translations.
- Retrospective collection excludes posts deleted or made private before retrieval.
- Relevance labels and other derived variables are outputs of rules or models and should not be treated as ground truth.

Further methodological and validation details are provided in the accompanying paper.

## Licence and responsible use

This dataset is released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). Attribution is required.

The licence covers the released dataset, including its curated structure, metadata, derived labels, documentation, and codebook. Because the dataset contains pseudonymised public social media text, users remain responsible for ensuring that their work complies with applicable laws, platform terms, institutional ethics requirements, and the privacy guidance provided here.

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
