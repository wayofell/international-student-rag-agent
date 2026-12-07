# Local demonstration guide

## Start the application

```bash
docker compose up --build -d --wait
docker compose exec assistant python scripts/ingest.py --admissions-guide
```

Open [the app](http://127.0.0.1:8501). Select **English** and **Official sources**. A fresh browser session already uses those settings. For native Python setup, see the README. To run a native instance alongside Compose, use `streamlit run app.py --server.port 8511`. [Installation](../README.md#quick-start)

## Show the evidence

1. Ask **What skills does TOPIK II assess?** Expand the numbered source. Show the English display title, Korean original, cited sentence and NIIED link. Open **Search activity** to show the actual query and category.
2. Ask **Which levels does it cover?** The follow-up refers to TOPIK II. Show the second retrieval in the chat.
3. Ask **What is the exact dormitory fee for spring 2028?** That rate is absent from the starter set. The appropriate outcome is an abstention.
4. For a Korean example, ask **D-2 학생이 아르바이트를 시작하기 전에 어느 기관의 허가를 받아야 하나요?** Show the English source passage supporting the Korean answer and the verification notice.
5. **New chat** creates another conversation. **Chat history** reopens an earlier one and **Clear this chat** clears the selected conversation.

## Show an upload

Switch to **SAMPLE DATA** and open **Knowledge Base**. Index the two starter documents if needed. Upload a small fictional UTF-8 file containing a distinctive detail, select a topic and click **Upload and index**. Search for the detail. Upload the same file again to demonstrate duplicate detection. Return to **Official sources** to resume the separate academic collection.
