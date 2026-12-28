# Cases and sources

Checked on 2026-12-28. "Verified" means the file, API record, or paper was opened, not only a search result.

## Real projects

| Source | Contents | License | Use |
|---|---|---|---|
| [Project Portfolio Dataset](https://doi.org/10.6084/m9.figshare.12998822) ([paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC7770534/)) | Australian civil works, 2011-2012. Eight project workbooks, each with a `Program Links` sheet of 10 to 403 rows. The one inspected (P04) has durations, predecessors, successors, and progress. No optimistic/pessimistic ranges. | The paper is CC BY 4.0. Its author owns the data and gave permission to publish the budget, cost, and productivity data; "No permission is required to re-publish this data" refers to the revenue data. The Figshare record has **no license set**. | Not used in the published data, because of the missing licence |
| [PUCE thesis, F. Osejo, 2023](https://repositorio.puce.edu.ec/bitstreams/89cc5335-9d5c-4246-8207-e0acd49313d7/download) | In Spanish. Automation work for the new Quito airport, 2011-2013. 18 schedule records with optimistic, most likely, and pessimistic durations; 21 budget records. Its listed fields do not include predecessors. | Not found. The thesis mentions confidentiality. | Reference for realistic ranges and vocabulary. **Do not redistribute** |
| [JOSSE](https://zenodo.org/records/7022735) | Jira tasks from Apache, JBoss, and Spring. All have actual effort; 19% have expert estimates. | CC BY 4.0 | Calibrate how far software estimates miss. Effort is not calendar duration |
| [TAWOS](https://github.com/solar-group/tawos) | About 458,000 issues from 39 agile open source projects. | Apache 2.0 (from search results, not verified) | Realistic software task names |

### Leads not verified

- [Construction Economics and Building 18(2), 2018](https://epress.lib.uts.edu.au/journals/index.php/AJCEB/article/view/5842): a public university building in Colombia, Monte Carlo compared with the real history. CC BY 4.0. Only the abstract was read.
- Batselier and Vanhoucke (Ghent University): reported as 51 real projects, mostly construction. Download address and terms not confirmed.
- [PSPLIB](https://www.om-db.wi.tum.de/psplib/): synthetic networks with fixed durations. Redistribution terms not found.
- [UJAT Hitos article](https://revistahitos.ujat.mx/hitos/en/article/download/6397/4636/36765): PERT and Monte Carlo, Mexico. The download failed.

## Prior work

| Benchmark | Task | Language | Durations | License |
|---|---|---|---|---|
| [TCP](https://huggingface.co/datasets/Beanbagdzf/TCP) | 600 project dialogues → earliest completion time | English | Fixed | MIT |
| [SCHEDBench](https://huggingface.co/datasets/SCHEDBench/SCHEDBench) | 1,132 scheduling problems → full schedule | English | Fixed | CC BY 4.0 |
| [AsyncHow](https://github.com/fangru-lin/graph-llm-asynchow-plan) | About 1,600 everyday plans → shortest total time | English | Fixed | MIT (repository) |

All three ask the model to solve the schedule. No evaluation of missing information was found in any of them.

## Gap this project targets

1. Latin American Spanish.
2. Uncertain durations expressed as ranges.
3. Extraction of the plan, leaving the calculation to code.
4. Detecting missing data instead of inventing it.

This is based on a small search, not a systematic review.

## Simulation cases

| Case | Basis | What it exercises |
|---|---|---|
| `software-release` | Written by hand | Two equally long paths, start-to-start link |
| `conference` | Written by hand | Several near-critical paths |
| `house-move` | Written by hand, test only | Unseen domain, short tasks |
| `cafe-opening-ar` | Buenos Aires City permit guides, test only | Building work and paperwork in parallel |
| `restaurant-opening-mx` | Mexican permit guides, test only | Long permit at the end, narrow published range |

All deadlines and nearly all minimum and maximum durations are assumptions. The exceptions are listed under `from_source` in the two permit cases. JOSSE has not been used to calibrate them yet.

## Descriptions

All twelve validation texts were written by an LLM (`"author": "llm"`). None copies text from a source. Regional wording comes from the pages below plus the model's own knowledge, and no native speaker has reviewed it.

| Country | Descriptions | Pages consulted |
|---|---|---|
| Argentina | `house-move-chat`, `software-release-ar-voice`, both `cafe-opening-ar` | [Roomix](https://roomix.ai/blog/mudanza-larga-distancia-argentina) (house move), [Buenos Aires City](https://buenosaires.gob.ar/tramites/como-habilitar-tu-local-comercial-en-la-ciudad), [El Cronista](https://www.cronista.com/economia-politica/habilitaciones-comerciales-en-caba-que-tener-en-cuenta-para-abrir-un-local-y-evitar-demoras/), [Roomix renovation guide](https://roomix.ai/blog/refaccionar-departamento-guia-costos) (café) |
| Colombia | `house-move-voice-missing` | [Colombia Move](https://colombiamove.com/blog/trasteos-conjuntos-residenciales-permisos-horarios-danos/) |
| Costa Rica | `software-release-notes-missing` | [El Financiero](https://www.elfinancierocr.com/tecnologia/plataforma-creada-por-abogado-y-experto-en/STUVK3M3YVC27D25ZPJUDGS3LQ/story/) |
| Ecuador | `software-release-chat` | [PUCE thesis](https://repositorio.puce.edu.ec/bitstreams/086f678d-d2e2-42ab-b68f-85928cb7daef/download) |
| Mexico | `conference-voice-missing`, `house-move-mx-chat`, both `restaurant-opening-mx` | [Milenio](https://amp.milenio.com/comunidad/tramites-y-permisos-para-abrir-un-local-en-tamaulipas), [Elyex](https://elyex.com/los-permisos-que-necesitas-para-abrir-un-negocio-de-comida/) (restaurant), [ACAT congress guide](https://acat.org.mx/docs/GUÍA_Organización_CMC_2024%20vf.pdf) |
| Uruguay | `conference-formal` | [Montevideo Portal](https://www.montevideo.com.uy/Ciencia-y-Tecnologia/Ya-estan-a-la-venta-las-entradas-para-el-Punta-Tech-Meetup-uc331215) |

The café and restaurant pages were opened. The others were read through search results. No forum or first-person account could be read.

The 5 to 20 day range for internet installation is still an assumption, but it is in line with two references: 5 to 10 business days to move a Telmex line ([Expansión](https://expansion.mx/finanzas-personales/2019/10/30/te-mudas-y-quieres-llevar-el-internet-fijo-contigo-no-es-tan-sencillo), 2019) and 1 to 3 weeks in Argentina (Roomix, a commercial blog).

The permit cases simplify real procedures and are not advice. Requirements change by city: the Mexican licence time comes from Tamaulipas, and El Cronista and the city site disagree on whether a professional must sign the Buenos Aires application.
