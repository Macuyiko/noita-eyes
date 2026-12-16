# N116: frozen GPU target/control comparison, no recovered plaintext

All59scheduled fits completed with exit0and owned processes reaped; no timeout or budget change. N113separately records calibration:7/8plants passed, exact deck identity in all7, Englishletters failed its two-plant gate. This target phase used English with spaces and both Finnish modes, each against the same16full raw-renaming controls. No remaining English-letter target/control fit was run.

| Mode | Actual reserved score/char | Control range | Controls >= actual | Selected seed/orientation |
|---|---:|---|---:|---|
| en_space | -4.580555 | -5.259368 .. -4.886478 | 0/16 | 42542/0 |
| fi_space | -4.372819 | -4.795456 .. -3.981021 | 5/16 | 3351/0 |
| fi_letters | -3.701805 | -3.917565 .. -3.568237 | 5/16 | 10664/1 |

The frozen maximum-over-admitted-mode constant-score margin has5/16controls at least actual. These scores do not identify plaintext. Every complete target reading below is incoherent. The three different selected seeds do not identify a common recovered deck. No post-evaluation key correction, respacing, extra pool, seed trial or fitting time was added.

The complete conditional model and budgets were frozen before synthetic generation: PM16807draw-order83card deck, seeds1..65535and reversal, shared initial reset before each body, first symbols retained as unmodeled metadata, MTFselected rank>=1 and shared82rank-to-character map. These are hypotheses, not properties established by developer ownership or the11card/dice public source.

Each prefix-valid seed/orientation received2independent50000move map fits, then the training-selected top256received8x250000refinement, warm start only from its own screen map. Each saved map was freshly CPU-rescored before selection. Every target/control has identical130271valid candidates and the same optimization/selection budget. Reserved348symbols were decoded with frozen keys after679training symbols; full1036raw symbols were retained. All target data were previously inspected, so this is retrospective validation.

Total proposed moves including no-ops:788993600000; accepted:62418662856. Sum of sequential owned-process durations:2460.304s; individual range:36.609..50.854s. Worker1200s/parent1500s caps not reached. One GPU fit at once; <=1000moves per launch.

Independent audit: 15296544saved screen/refinement map profiles fully rescored;5167869literal deck rank cells checked across128/129sampled candidates per fit. Input/model/initial map/RNG/warm-start/top256/winner/whole-decoding/control/budget hashes checked; damaged payload/winner/suffix-score fixtures rejected. Completed case audits were reused only after exact artifact/code/model rehashing; audit_reuse_receipt.json binds all59. This does not replay every rejected full-size move or certify a global optimum.

Controls preserve full raw equality/motif/copy contexts and fix headers/66/5. Their numeric initial seed-family base stays0..82, so the comparison probes that numeric prior. Multiple language fits share the same corpus; overlapping patterns are not independent replications. This follows many historically inspected hypotheses; no global p-value, mechanism identification, language exclusion or authoring claim follows from outperforming16controls.

Nominal key parameter costs are17+82log2(A)bits, before model/code/LM/header/selection costs. The displayed score is an objective, not an established compression/authorship win. An incoherent reading cannot be converted to success through a chosen fragment. Broader initial decks, encoders, languages and mechanisms remain unresolved.

## Complete frozen readings

en_space

```text
E1: rong a mor as inst procuows t imestatese i tate telep tha fant itdetnos aee idtsoasie ieiedin tese
W1: rong a mor as inst procu goi rietasotest i tale litteet u e to sen sre s tare titt gs ole rer msirfsdt
E2: rong a mor as inst procursidesigsdat titsee olt tase litnatefene naens i reomocaoetlaee titnf rweoil  rm ee ussotctst
W2: roes deep eis resnoo earspp on onlesee irreiter lee noore i crangerrsecr f r teg h stoirsnlila enuafi
E3: roes lent see o sewepcot st a gu les iliershotonld ofesswo o tes te eithe toeddeetie is rtrtao hhess he ea er mon o ssn seoit tarimeethe
W3: roes the de in errs heedirtateenwhr sensts onna iiii sepilittle se t dea tesharne fe umgeas peeanlfldensieias suswlio ooear
E4: roes lent or madelool effrest sciercid rettrs nar edsi shriose re eaciiope e fatnnann tedle s sp o eetrens lts n etier
W4: roes lent or madelooresuedisrdiers teen to futtera wilagres insee e n aunmoof e oo   noo a asesf sr otehini i ihh  einf
E5: roes lent or madeloohus freeeto raoora sm ite hoan s re to itseh etsrepi henh m  seegs etrsrdd sm for  sneeetwio 
```

fi_space

```text
E1: skn te ei ja sin auta aja kauaistäki sata kuu ta i unta nenen lauimnnviäu taie  as esntei i  ae ts
W1: skn te ei ja sin auta ajaa niiasaama saia kuuntaneultain kokaa vark jäiniaujtareuiihin nontäiea ihnteä
E2: skn te ei ja sin auta ajatue t ti nulta  asivnuluuntameutaertokulitaa tiit aarakmsm umtaseu  ktioainiljaissln a ukeie
W2: sk siikali n etslpätpä htivileimien uoatilt aurt o kiaahan atienhtiaas tt paakoh il    aimiiniikanu i
E3: sk sitä li osana kas n aitti ettenätis moaassa elekanatavaman erii a terälainenäilmaainiiahst niiä iteämeu tjla  ami     oaa iuäi aeaaei
W3: sk sinnut viiat si iiätenai sais iiinta u laa aisi ikkanin telekautaasanlkeaa vaaan knahea nntä ti meiäaat a  inoimmn nksuv
E4: sk sitä lapinlahan vai inimailliikia kai lakaitaittstittäjeä siit kan oonelka äeatktsllinnspaaaniastp hut ina ät sa  v
W4: sk sitä lapinlahan vain nemai esitkäiihaihita usmaanonalti nen silenti neaaa riaa ilk sälkkaas  aatiaate tplaameekkaeon
E5: sk sitä lapinlahan vvi in toi sikaa iiaantis seralvilaiikkiet siltlatin aikakaaklmtehilmevtjnkaaai aaalae itaienl
```

fi_letters

```text
E1: oumaanminsamitääollutvaioaliesounaisinäsinkehinkieiltanseataliimeroissmahinkknisäasieeetkiiiislske
W1: oumaanminsamitääollutvaikiltiltinlieinäsankehenkenenastaneikerästakiuaeoaehunkinerräiemeiennattikntkni
E2: oumaanminsamitääollutvaitaasikinnenetaipiiniteeiehenkanemelatillaanneslkinastasaaepthmnkmneaaknaiäkelautinaipiäveilsl
W2: oumpiipisanoseonkoeeinjnkutaniinaiaieiasaaniellaairkiäänpaikaalaänatinnniaatkaiätsisrvntamikeaiipphas
E3: oumpienaikainenkiaankäinsitijasiaeekisititäiseiminkätnkäläläsittapikisittalannansseokkoiaeneivessaionralthinuttvmasissaiiiämiiemaittnnrm
W3: oumpititaatameeiseiinainatajaimaaiaitaeiestäemmapaikkiätkensiitkäliekineietäajataktmiptänmsetnsjatainspäennmsiopiaanlilneha
E4: oumpienaikattiselivenpaittastitelaaniikaieiääsamaanäkkakaunoinianoamantottiskaolnaeastsaaeeaäkätiäpnainlasteestaieenia
W4: oumpienaikattiselivetpiianoelsinakasattkaassaoeilmänleianiseniinpitiaiapitääaiokäviikllatptsäsnakäniännrnamaitarrkksnit
E5: oumpienaikattiselivellintolilimeikävaikälasneesemestinseisaniiniinsänttiroaeiktkaiatäotelaauaakätiaätltäiinneanpi
```

## Evidence

Final report SHA256:cc70fa5ad96387e471859bee6ed56f949bb4cf666b87c8389c3f2e55d3681d68
Independent audit SHA256:c67eeda52f9ff1edc20a36712fb49d5d24bdb55ec32e07fb4b3d3f2702a9473c
Reuse receipt SHA256:2dcdb958e408f3ecf526912d97a2a69c971720c488823fee070db20a1ad86e75

No plaintext, historical key, mechanism or language is established. The full solving goal remains active.
