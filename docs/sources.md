# Source inventory and reuse

The bundled official collection contains short curated notes on verifiable facts and one extract of Korean statutory text. Note titles in the catalogue identify the publisher's page. The UI labels each item's material type. The notes use the original language of the facts checked. PDF pagination is added only for an actual uploaded PDF. All nine entries were checked on 29 November 2026. An empty publication date means the cited page did not supply a publication date used by this project. Review dates and index dates have separate fields. [Machine-readable catalogue](../data/sources.csv)

| File | Coverage | Publisher |
| --- | --- | --- |
| `campus.md` | Campus address, postal code and switchboard | [Inha Technical College](https://cstem.inhatc.ac.kr/kr/index.do) |
| `academics.md` | Registration, credit recognition and academic records contact points from the notice published 25 August 2025 | [College academic notice](https://cstem.inhatc.ac.kr/bbs/kr/11/102378/artclView.do) |
| `housing.md` | ID use, room changes and overnight absences | [College residence rules](https://dorm.inhatc.ac.kr/dorm/3827/subview.do) |
| `topik.md` | Skills and levels for TOPIK I and II, separate speaking test | [National Institute for International Education](https://www.niied.go.kr/web/niied/contents/niied_topik) |
| `study-visa.md` | D-2 categories, D-4-1 and visa application authority | [Study in Korea visa guide](https://www.studyinkorea.go.kr/en/plan/visaAndStay.do) |
| `employment.md` | Permission for student part-time work and relevant offices | [Study in Korea employment guide](https://www.studyinkorea.go.kr/en/work/aboutForeignerEmploymentSystem.do) |
| `registration.md` | Initial foreign resident registration and examples of documentation | [Study in Korea residence guide](https://www.studyinkorea.go.kr/en/life/residenceAndStayInfo.do) |
| `contact.md` | Domestic 1345 telephone service, hours and languages | [Korea Immigration Service](https://www.immigration.go.kr/immigration_eng/1862/subview.do) |
| `article20.txt` | Korean text of the operative sentence of Article 20. Act No. 21857 was promulgated 4 August 2026 and took effect 2 October 2026 | [National Law Information Center](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1035220467) |

Korean Copyright Act Article 7 lists statutes among the works excluded from copyright protection. Site design, images and full third-party guides are outside the project distribution. [Korean Copyright Act, Article 7](https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029423769)

## Materials to add manually

| Needed material | Where to obtain the current public version |
| --- | --- |
| Current academic calendar and semester-specific registration notices | [Inha Technical College](https://www.inhatc.ac.kr/) |
| Semester residence fees, current admission notice and room allocation conditions | [College residence hall](https://dorm.inhatc.ac.kr/) |
| Current TOPIK registration window and assigned locations | [TOPIK official examination portal](https://www.topik.go.kr/) |
| Current D-2 application checklist and part-time work forms | [Hi Korea](https://www.hikorea.go.kr/) · [Korea Immigration Service](https://www.immigration.go.kr/) |

The public Hi Korea and TOPIK landing pages render dynamically and did not expose plain downloadable document text. Where a publisher permits local processing, download its public PDF and upload it with its title, URL and dates through the Knowledge Base. Use the separate sample collection for custom test documents.

### 2027 international admissions guide

For the multi-page example, download the [college's Korean guide for 2027 international admissions](https://opmajors.inhatc.ac.kr/viewer/ipsi/22/fileDown1/fileDownload.do). In **Knowledge Base**, select **Official sources** and upload the file as `inhatc-2027-international-admissions.pdf`. Use the title **2027학년도 외국인 특별전형 모집요강**, the **Campus** topic and the publisher's PDF link. The review date was 3 December 2026. The 2027 edition read on that date had 21 pages and produced 34 passages. The starter evaluation uses its original nine documents. On a fresh installation, run `python scripts/ingest.py --admissions-guide` to fetch and verify that edition. An updated publisher file needs a new review.

To check a citation, ask **According to the 2027 International Admissions Guide, which office and room should I send my application documents to?** PDF page 4 identifies the Office of International Affairs in Room 412 of the main building. Compare the displayed passage and page with [the original, page 4](https://opmajors.inhatc.ac.kr/viewer/ipsi/22/fileDown1/fileDownload.do#page=4).

Before the retrieval update, in a two-question spot check on 3 December 2026, the English response cited page 18 and omitted the room. The Korean response cited pages 17 and 6 and reported that the details were unavailable. Neither response cited page 4. These observations concern the added guide and are separate from the original benchmark.

The updated agent completed eight English and Korean checks in Docker. The application destination was cited on page 4 and the computing programmes on page 2. It asked for clarification when the type of documents was unspecified. [Recorded questions, answers and expected pages](admissions-check.json)

## Model

The base model is multilingual E5-small. The application uses the quantized ONNX conversion at revision `761b726dd34fb83930e26aab4e9ac3899aa1fa78`. The download contains the tokenizer and the INT8 graph. The model card documents query and passage prefixes and pooling. [E5 model card and MIT license](https://huggingface.co/intfloat/multilingual-e5-small) · [Pinned ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78)
