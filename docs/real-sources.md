# Real project sources

Searched on 2026-12-28. Goal: projects of real organisations, to test the models on data nobody wrote for this project.

| Source | What it has | Licence seen | Use |
|---|---|---|---|
| [Cooperativa Ambato, Ecuador, marketing campaign](https://revistas.uv.cl/index.php/IACE/article/view/2969) (Revista IACE, 2021) | 18 activities, three times each, links | Article page: CC Attribution 4.0 (its badge links to 3.0) | Publishable with credit |
| [HVAC qualification, Mexico](https://ru.dgb.unam.mx/server/api/core/bitstreams/5110940c-2ae2-4ec1-9fe8-af1f2f247fc5/content) (UNAM thesis, 2025) | 12 activities, three times each, links; client called "company X", so it may be invented | All rights reserved | Local tests only |
| [Press repair, Peru](https://repositorio.ucv.edu.pe/bitstream/handle/20.500.12692/30105/cerna_pi.pdf?sequence=1&isAllowed=y) (UCV thesis) | 20 activities, single times and links; three times in an annex, not read | Not found | Local tests only until checked |
| [Mining company, Peru](http://hdl.handle.net/20.500.12894/3866) (UNCP thesis) | Not read: server unreachable | Catalogue: CC BY 4.0 | Retry |
| [Polo del Conocimiento article](https://polodelconocimiento.com/ojs/index.php/es/article/download/2575/5378) | Durations and predecessors, not reviewed in detail | CC BY-NC-SA 4.0 | Would restrict the dataset licence |

Four Argentine municipal and provincial tender documents (Mercedes, Coronel Suárez, Reconquista, OPISU) and one Mexican one (CPA Metapa) were checked by searching for duration lines: only overall deadlines and administrative terms were seen, no task durations.

These sources are tables, not people describing a project in their own words. The informal style still has to come from people who agree to publish it.

## Hugging Face and Zenodo

Searched on 2026-12-28 by keywords, plus a scan of the user messages in three downloaded datasets.

| Dataset | Licence | Scanned | Useful |
|---|---|---|---|
| [david735/wildchat-latam-conversaciones](https://huggingface.co/datasets/david735/wildchat-latam-conversaciones) | ODC-BY | 9,909 real chats from Latin American users | 1 pasted project schedule (Peru, conversation `b105dbd4…`): one duration per task, no ranges |
| [Maverz/reddit-hispano-mundial-2026](https://huggingface.co/datasets/Maverz/reddit-hispano-mundial-2026) | CC BY-NC 4.0; posts belong to their authors | 9,500 posts | None seen among the matches |
| [OpenAssistant/oasst2](https://huggingface.co/datasets/OpenAssistant/oasst2) | Apache 2.0 | Spanish prompts | No matches |

- The scans use keywords and durations, so they can miss plans written another way.
- No Spanish dataset of project plans turned up in either catalogue.
- Two Mexican users asked for a schedule without listing any tasks ("Hasme un cronograma de actividades sobre un proyecto de cambios de equipo de computo en 6 meses").
- Not scanned: WildChat-4.8M (15.3 GB).
- WildChat messages can contain names and other personal data: review each one before publishing.

### WildChat-1M

All 14 files of [allenai/WildChat-1M](https://huggingface.co/datasets/allenai/WildChat-1M) (ODC-BY) were filtered: 20,446 Spanish conversations, 148 distinct candidate messages. All were skimmed by their opening; the ones about a project were read in more detail.

- 2 messages list tasks with durations, both with one value per task and no range: `b105dbd45b48fef9d7aeac12e63eb2dc` (Peru, pasted software schedule) and `558739bf8f614e66c35e44fd6633b186` (Cuba, medical study protocol, six tasks).
- 12 conversations ask for a schedule or work plan without task durations.
- Many candidates contained names, addresses or ID numbers. The downloaded messages were deleted; only the two identifiers above are kept.
