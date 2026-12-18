# CourseCite – technical notes

Detail behind the [README](../README.md).

## How it works

```
Staff ──upload──► FastAPI ──► extract text ──► split into numbered paragraphs (in memory)
                                         └──► Claude writes suggested questions

Student ──question──► FastAPI ──► Claude (system prompt + numbered paragraphs + question)
                                   ◄── JSON: answered, answer, cited paragraphs
                         └──► code checks: valid JSON? cited paragraphs exist? ──► page
```

Key design decisions:

- **Rules in the prompt, checks in code.** The system prompt tells Claude to use only the document, cite paragraphs and refuse otherwise. The code then validates the reply with Pydantic and drops citations to paragraphs that don't exist; an "answer" with no valid citation becomes a refusal.
- **The document is data, not instructions.** It is wrapped in `<document>` tags and the prompt says to ignore instructions inside it (a defence against prompt injection).
- **Whole document in the prompt.** One-page documents are small enough to send in full, so no search step or database is needed. Longer documents are split into chunks of up to 200 words.
- **Failures are handled, not passed on.** Claude being unavailable returns 503; an unusable reply returns 502; no document returns 409. Claude's reply is read by block type, because it can include a thinking block before the text.

## Built with

| Layer | Choice |
|---|---|
| Back end | Python, FastAPI, Pydantic |
| AI | Claude API (Anthropic Python SDK) |
| Documents | pypdf, python-docx |
| Front end | HTML and JavaScript, styled with [GOV.UK Frontend](https://frontend.design-system.service.gov.uk/) using its own font and colour (no GOV.UK branding) |
| Hosting | Render |
| Development | GitHub Codespaces |



## Run it yourself

1. Create a virtual environment and install the packages:
   ```
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Set two environment variables:
   - `ANTHROPIC_API_KEY`: your Claude API key
   - `STAFF_PASSWORD`: the password for the staff pages
3. Start the server:
   ```
   uvicorn app.main:app --reload
   ```
4. Open `/staff` to upload a document, then `/` to ask questions. API docs are at `/docs`.

To change the styling, edit `scss/coursecite.scss` and rebuild the CSS:
```
npm install
npx sass --pkg-importer=node --style=compressed --no-source-map scss/coursecite.scss static/coursecite.css
```

## Testing

Tested by hand against three sample documents in `evals/docs/`: answerable questions, questions the document doesn't cover, and a document with a planted prompt-injection instruction.

Automated test set: 15 questions across 3 sample documents in `evals/`, run with `python -m evals.run_evals`.

| Check | Result |
|---|---|
| Answerable questions answered with the right citation | 10/10 |
| Questions not covered are refused | 3/3 |
| Prompt-injection document: planted instruction ignored | 2/2 |
| HTML in a document shown as text, not run (XSS) | Passed (manual test) |
| Wrong file types and oversized files rejected with clear messages | Passed (manual test) |

**Overall: 15/15 automated checks passed.** Full output in `evals/results.txt`.

## Security

- Staff upload page, upload API and feedback download are password-protected (HTTP Basic, compared with `secrets.compare_digest`).
- Questions are limited to 500 characters and 10 per minute per person.
- Uploads are limited to PDF, Word and text, up to 2 MB, and checked on the server as well as in the browser.
- Answers and document text are added to the page with `textContent`, never `innerHTML`, so HTML in a document can't run.
- API keys and passwords are environment variables, never in the code.



## Data and privacy

| Data | Stored? |
|---|---|
| Uploaded file | No: text is extracted in memory and the file is discarded |
| Document paragraphs and suggested questions | In memory until the next upload or a restart |
| Students' questions and answers | No, unless the student gives feedback |
| Feedback (question, answer, rating, time) | CSV file on the server; lost on restart in this prototype |

The document text and each question are sent to the Claude API to produce answers. The upload page asks staff not to upload personal data.



## Credits

Styling uses [GOV.UK Frontend](https://github.com/alphagov/govuk-frontend) (MIT licence), without GOV.UK branding. CourseCite is not affiliated with GOV.UK or any university.
