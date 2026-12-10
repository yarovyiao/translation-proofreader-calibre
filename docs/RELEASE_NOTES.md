Translation Proofreader 0.11.20 can propose and insert a missing translated EPUB paragraph.

Download **Translation-Proofreader-0.11.20.zip** under Assets and install it via **Calibre → Preferences → Plugins → Load plugin from file**. Do not install GitHub's automatic **Source code** ZIP.

When a single missing source paragraph is localized, a separate red **missing translation — insert** row is included in **Review all**. The AI receives that source paragraph plus its preceding and following bilingual context, then proposes a translation in the right-hand pane. Review and **Accept suggestion** for that row before saving: the output EPUB will gain a new XHTML paragraph in the estimated position. **Accept all suggestions** deliberately skips this structural repair, and loading a book alone never sends a paid request. If the gap cannot be localized safely, the previous conservative warning remains. See the [installation guide](https://github.com/yarovyiao/translation-proofreader-calibre/blob/main/docs/USER_GUIDE.md) and [full changelog](https://github.com/yarovyiao/translation-proofreader-calibre/blob/main/CHANGELOG.md).

Requires Calibre 7.0+. Tested with Calibre 9.12 on Windows; other operating systems have not been verified to the same extent. Bring your own AI provider or local model. Review all AI output before use.
