# Sources — `dsgvo/` category

Attribution and license notices for third-party material adapted into the
`dsgvo/` skill category. Per the collection policy, attribution is kept out of
the skill headers and bodies; this file is the canonical credit record for the
imported material. Nothing here changes the license of this repository.

All source material was **reworked, condensed and re-organized** for this
collection (terminology unified to "DSGVO", "TDDDG", "DDG"; broken or
tool-specific references removed; long legal reference material moved into
package references). Templates were adapted more closely than prose, but are
not verbatim copies.

## Sources used

| Source | License | Author | Adapted into |
|---|---|---|---|
| [lxhelili/dsgvo-audit](https://github.com/lxhelili/dsgvo-audit) | MIT — Copyright (c) 2026 Lavdim Xhelili | Lavdim Xhelili | `dsgvo/website-privacy-audit`, `dsgvo/impressum-dse`, `dsgvo/privacy-codebase-audit`, `dsgvo/avv-vendors`, `dsgvo/datenpanne-dsar` |
| [waldo-van-der-code/gdpr-dsgvo-audit](https://github.com/waldo-van-der-code/gdpr-dsgvo-audit) | MIT — Copyright (c) 2026 Waldo Vanderhaeghen | Waldo Vanderhaeghen | `dsgvo/website-privacy-audit`, `dsgvo/impressum-dse`, `dsgvo/privacy-codebase-audit`, `dsgvo/avv-vendors`, `dsgvo/agb`, `dsgvo/agb-saas`, `dsgvo/bfsg-accessibility`, `dsgvo/datenpanne-dsar` |
| [Klotzkette/claude-fuer-deutsches-recht](https://github.com/Klotzkette/claude-fuer-deutsches-recht) | Apache-2.0 OR MIT (dual; MIT terms applied here) — Copyright 2026 Klotzkette | Klotzkette | `dsgvo/datenpanne-dsar` (data-protection parts: `datenschutzrecht`); `dsgvo/agb` (AGB/e-commerce law parts: `agb-recht-pruefer`, `ecommerce-recht`) |
| [mukul975/Privacy-Data-Protection-Skills](https://github.com/mukul975/Privacy-Data-Protection-Skills) | Apache-2.0 | mukul975 | GDPR/DSGVO-relevant procedures in `dsgvo/website-privacy-audit`, `dsgvo/impressum-dse`, `dsgvo/privacy-codebase-audit`, `dsgvo/avv-vendors`, `dsgvo/datenpanne-dsar` |
| [ccplugins/awesome-claude-code-plugins](https://github.com/ccplugins/awesome-claude-code-plugins) | Apache-2.0 | ccplugins contributors | Payment-data handling rules in `dsgvo/avv-vendors` (`references/payment-prozessoren.md`) |

## License notices

### lxhelili/dsgvo-audit — MIT

> MIT License
>
> Copyright (c) 2026 Lavdim Xhelili
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

### waldo-van-der-code/gdpr-dsgvo-audit — MIT

> MIT License
>
> Copyright (c) 2026 Waldo Vanderhaeghen
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

### Klotzkette/claude-fuer-deutsches-recht — Apache-2.0 OR MIT

Dual-licensed `Apache-2.0 OR MIT`; this collection uses it under the MIT terms.

> Klotzkette German Legal Skills
> Copyright 2026 Klotzkette
>
> This product contains software developed at Klotzkette.
>
> Inspired by and adapted from Anthropic's "claude-for-legal"
> (https://github.com/anthropics/claude-for-legal), originally released under
> the MIT License, Copyright Anthropic.

Full license texts: [LICENSE-MIT](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/LICENSE-MIT),
[NOTICE](https://github.com/Klotzkette/claude-fuer-deutsches-recht/blob/main/NOTICE).

### mukul975/Privacy-Data-Protection-Skills — Apache-2.0

> Apache License, Version 2.0 (the "License"); you may not use this file except
> in compliance with the License. You may obtain a copy of the License at
> http://www.apache.org/licenses/LICENSE-2.0
>
> Unless required by applicable law or agreed to in writing, software
> distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
> WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
> License for the specific language governing permissions and limitations under
> the License.

Only GDPR/DSGVO-relevant procedures were adapted; US-state-law, HIPAA and
non-EU-jurisdiction skill material from that repository is out of scope and was
not used.

### ccplugins/awesome-claude-code-plugins — Apache-2.0

> Apache License, Version 2.0 (the "License"); you may not use this file except
> in compliance with the License. You may obtain a copy of the License at
> http://www.apache.org/licenses/LICENSE-2.0
>
> Unless required by applicable law or agreed to in writing, software
> distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
> WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
> License for the specific language governing permissions and limitations under
> the License.

Only the `privacy-pagamenti` skill (payment-data handling) informed
`references/payment-prozessoren.md` in `dsgvo/avv-vendors`.

## Scope notes

- From `Klotzkette/claude-fuer-deutsches-recht` the data-protection material
  (`datenschutzrecht`) and — per the 2026-10-30 extension for the non-SaaS AGB
  skill — the AGB/e-commerce material (`agb-recht-pruefer`, `ecommerce-recht`)
  were used; other legal domains in that repository were not.
- From `waldo-van-der-code/gdpr-dsgvo-audit` the consumer-law parts of
  `shop-check` (PAngV, Button-Lösung, Widerrufsbelehrung) informed
  `dsgvo/impressum-dse`, `dsgvo/agb-saas` and — per the 2026-10-30 extension —
  `dsgvo/agb`.
- Reference only, **not adapted**: `vasilyu1983/ai-agents-public`
  (`software-payments` platform comparison) has no license file; no content was
  copied from it. Payment-provider facts in `references/payment-prozessoren.md`
  must be re-verified against current provider documentation anyway.
- Statutory texts (DSGVO, TDDDG, DDG, BDSG, BFSG, BGB) are public law and not
  subject to the licenses above; checklists cite norms rather than reprinting
  consolidated legal texts.
