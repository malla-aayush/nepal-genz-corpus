# Nepal Gen-Z Movement Social Media Corpus — website

This repository holds the website for the **Nepal Gen-Z Movement Social Media Corpus**, a dataset of 86,099 public Instagram and TikTok posts about Nepal's September 2025 Gen-Z movement and the months around it.

- **Website:** https://malla-aayush.github.io/nepal-genz-corpus/
- **Dataset DOI:** [10.5281/zenodo.25271820](https://doi.org/10.5281/zenodo.25271820) (the Zenodo record is not public yet)

The site is plain HTML, CSS and JavaScript with no build step, served by GitHub Pages. The data files themselves are not stored here; they will be available from the Zenodo record. `downloads/` holds the dataset README and codebook.

`tools/build_site.py` regenerates the tables on the Data and About pages from the codebook, `assets/config.js` and a local copy of the data, and checks every number quoted on the pages.

Please read the [responsible use](responsible-use.html) page before using the data. Contact: mallaaayush59@gmail.com
