Translation Proofreader 0.11.19 narrows false yellow alignment rows around a missing translation paragraph.

Download **Translation-Proofreader-0.11.19.zip** under Assets and install it via **Calibre → Preferences → Plugins → Load plugin from file**. Do not install GitHub's automatic **Source code** ZIP.

When one source paragraph is missing from a translation chapter, and independent anchors establish a stable prefix and suffix, the plugin now marks only the uncertain gap yellow instead of the entire chapter. The warning points to the likely missing source paragraph and states that editing another row cannot create a missing EPUB paragraph. The omission still needs to be repaired in an EPUB editor; the plugin does not invent or silently insert text. Version 0.11.18's multiword glossary inflection fix is included. See the [installation guide](https://github.com/yarovyiao/translation-proofreader-calibre/blob/main/docs/USER_GUIDE.md) and [full changelog](https://github.com/yarovyiao/translation-proofreader-calibre/blob/main/CHANGELOG.md).

Requires Calibre 7.0+. Tested with Calibre 9.12 on Windows; other operating systems have not been verified to the same extent. Bring your own AI provider or local model. Review all AI output before use.
