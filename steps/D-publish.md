# Phase D: Title, description, tags (and thumbnail)

**Inputs:** main and secondary keywords, the competitors' titles and thumbnails (from `analysis/`), `script/script.md`,
`voice/words.json` or the final render (for chapter timestamps), `script/sources.md`, and the user's description template if any.
Can be written right after B1b; chapter times wait until the final video exists.

## Description template (if the user has one)

The user pastes a sample description. Mark each block and send the marking for approval:

```
<!-- KEEP -->  fixed block: social links, disclaimer, subscribe line  <!-- /KEEP -->
<!-- CHANGE: first 2 sentences, contains the main keyword -->
<!-- CHANGE: chapters -->
<!-- CHANGE: hashtags -->
```

KEEP blocks are copied character for character, line breaks and emoji included.

## Title: 5 options
- Main keyword near the start; about 60-70 characters so it is not cut on phones.
- Use the title patterns that worked for the competitors (question, number, comparison, warning...) but the title must be **true to the video**: no misleading bait.
- For each option: character count, pattern, why.

## Description
- First two sentences (about 150 characters, shown in search): main keyword, what the viewer gets.
- One or two short paragraphs, secondary keywords placed naturally.
- **Chapters:** first line `00:00`, at least 3, at least 10 s apart, named after the script sections. Times come from the final video, never estimated.
- Credits for CC BY / CC BY-SA images (from `assets/SOURCES.md`). Main sources from `script/sources.md` if the user wants them listed.
- 3 hashtags, then the KEEP blocks from the template in their original position.

## Tags
10-15 tags under 500 characters in total: main keyword, secondary keywords, spelling variants, proper names in the video.

## Send (`seo/seo.md`)
5 titles, the finished description (changed parts marked), tags, and what you could not verify. **Stop.**
Gate: the user picks the title and approves description and tags.

## D2 (optional): Thumbnail ideas
`seo/thumbnail.md`: three ideas. Each: on-image text (4 words or fewer, not a repeat of the title), layout, subject and
expression, colours; based on the competitors' thumbnails but not copying them. If asked, make a draft frame with the
production tooling. Gate: the user chooses.
