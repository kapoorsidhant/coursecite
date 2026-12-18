# CourseCite

**A study assistant that only answers from approved course material, with citations.**

Staff upload a short course document. Students ask questions and get answers drawn only from that document, with the paragraphs they came from, and a clear "not covered" reply when the answer isn't there.

![askpage](docs/askpage.png)

**Live demo:** https://coursecite.onrender.com (free hosting: may take a moment to wake up)

## What it shows

- **Grounded answers:** Claude may only use the uploaded document, and the code checks every citation is real.
- **Safe by design:** refuses questions the document doesn't cover, and ignores instructions planted inside documents.
- **Accessible:** built with GOV.UK Frontend components to WCAG 2.2 AA, tested with keyboard only and Lighthouse.
- **Human feedback:** students rate each answer; staff download the ratings to spot weak answers.

## Main API endpoints

| Endpoint | What it does |
|---|---|
| `POST /upload` | Staff upload a PDF, Word or text file. It is split into numbered paragraphs, and Claude suggests example questions. Staff password required. |
| `POST /ask` | A student asks a question. Claude answers only from the document and returns the answer with the paragraphs it used, or says it isn't covered. |
| `POST /feedback` | A student rates an answer as helpful or not; the rating is saved for staff to review. |

Full interactive API documentation is at `/docs` on the live site.

**feedback page:** the feedback page (`/feedback`) is password-protected. A demo password is available on request.

**Built with:** Python, FastAPI, Claude API, HTML/JavaScript with GOV.UK Frontend, deployed on Render.

## Accessibility

Built to WCAG 2.2 AA using GOV.UK Frontend components: labelled fields, hints and error messages linked with `aria-describedby`, a skip link, answers announced with `aria-live` and keyboard focus moved to them, and visually hidden text on the feedback buttons. Checked with Lighthouse and keyboard-only use. _Lighthouse score 99%_

## Limitations

- One shared document at a time; a new upload replaces it.
- Document, feedback and rate-limit counts are held in memory or on local disk, so they reset when the server restarts.
- Long PDFs are split into 200-word chunks, which can cut sentences in half.
- Scanned PDFs (images of text) aren't supported.
- One staff password rather than individual accounts.

## Next steps

- Automated evaluation script with scores tracked over time
- Database for documents and feedback; several documents per module
- University sign-in (e.g. Microsoft Entra ID) with student and staff roles
- Staff review of suggested questions and low-rated answers
- Smarter chunking and search for longer documents
- Deployment on Azure with monitoring

## Lessons learned

- **Don't assume the shape of an AI response.** Claude sometimes returned a thinking block before the text, which crashed `content[0].text`; the code now selects blocks by type.
- **"No document" isn't an answer.** It first appeared as "not covered by the course material"; it's now a 409 error with a clear message.
- **PDFs don't keep paragraphs.** Extracted text came back as one block per page, so long blocks are now split into 200-word chunks.
- **Catch blocks can hide bugs.** A generic "could not reach the server" message was hiding a JavaScript error; the real error is now logged to the console.

How it works, testing, security, data and privacy, limitations and next steps: [technical notes](docs/technical-notes.md).

_Prototype built as a learning project. Not affiliated with GOV.UK or any university._
