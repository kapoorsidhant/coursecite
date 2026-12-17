// Find elements on the page by their id.
const form = document.getElementById("ask-form");
const questionBox = document.getElementById("question");
const questionGroup = document.getElementById("question-group");
const questionError = document.getElementById("question-error");
const askButton = document.getElementById("ask-button");
const result = document.getElementById("result");
const documentStatus = document.getElementById("document-status");

// The current document's paragraphs, kept for showing sources later.
let paragraphs = {};

// Ask the server which document is loaded, and show it on the page.
async function loadDocument() {
  const response = await fetch("/document");
  const data = await response.json();
  paragraphs = data.paragraphs;
  documentStatus.textContent = data.paragraph_count > 0
    ? `A document with ${data.paragraph_count} paragraphs is loaded.`
    : "No document has been uploaded yet.";
    showSuggestions(data.suggested_questions || []);
}

// ---------- NEW FROM HERE ----------

// Helper: create a page element with a CSS class and some text.
function element(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text) el.textContent = text; // textContent, never innerHTML: stops injected HTML running
  return el;
}

// Show or hide the red "Enter a question" error.
function showQuestionError(show) {
  questionError.style.display = show ? "block" : "none";
  questionGroup.classList.toggle("govuk-form-group--error", show);
  questionBox.classList.toggle("govuk-textarea--error", show);
  questionBox.setAttribute("aria-describedby", show ? "question-hint question-error" : "question-hint");
}

// Put the answer and its sources on the page.
function showAnswer(data, question) {
   result.replaceChildren(); // clear any previous answer

  const heading = element("h2", "govuk-heading-m", data.answered ? "Answer" : "Not covered by the course material");
  heading.tabIndex = -1; // lets us move keyboard focus to it
  result.append(heading, element("p", "govuk-body", data.answer));

  if (data.cited_paragraphs.length > 0) {
    result.append(element("h3", "govuk-heading-s", "Sources"));
    for (const number of data.cited_paragraphs) {
      const source = element("div", "govuk-inset-text");
      source.append(
        element("strong", "", `Paragraph ${number}`),
        element("p", "govuk-body govuk-!-margin-top-1 govuk-!-margin-bottom-0", paragraphs[number] || "")
      );
      result.append(source);
    }
  } 
  
  // "Was this answer helpful?" with Yes / No buttons.
  const feedbackBox = element("div", "govuk-!-margin-top-6");
  feedbackBox.append(element("p", "govuk-body", "Was this answer helpful?"));
  const group = element("div", "govuk-button-group");

  for (const [label, helpful] of [["Yes", true], ["No", false]]) {
    const button = element("button", "govuk-button govuk-button--secondary", label);
    button.type = "button";
    // Extra words only screen readers hear, so "Yes" isn't ambiguous out of context.
    button.append(element("span", "govuk-visually-hidden",
      helpful ? ", this answer was helpful" : ", this answer was not helpful"));

    button.addEventListener("click", async () => {
      try {
        await fetch("/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: question, answer: data.answer, helpful: helpful }),
        });
        feedbackBox.replaceChildren(element("p", "govuk-body", "Thank you for your feedback."));
      } catch {
        feedbackBox.replaceChildren(element("p", "govuk-error-message", "Your feedback could not be saved."));
      }
    });
    group.append(button);
  }

  feedbackBox.append(group);
  result.append(feedbackBox);

  heading.focus(); // keyboard and screen-reader users land on the answer
}

// Show an error from the server (400, 502, 503) or a network problem.
function showProblem(message) {
  result.replaceChildren(element("p", "govuk-error-message", message));
}
// Show suggested questions as buttons. Clicking one asks it.
function showSuggestions(questions) {
  const box = document.getElementById("suggestions");
  box.replaceChildren();
  if (questions.length === 0) return;

  box.append(element("h2", "govuk-heading-s", "Try asking"));
  const group = element("div", "govuk-button-group");
  for (const question of questions) {
    const button = element("button", "govuk-button govuk-button--secondary", question);
    button.type = "button";
    button.addEventListener("click", () => {
      questionBox.value = question; // put the question in the box
      form.requestSubmit();         // then submit the form, as if Ask was clicked
    });
    group.append(button);
  }
  box.append(group);
}
// Runs when the Ask button is clicked (or Enter is pressed in the form).
form.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser reloading the page

  const question = questionBox.value.trim();
  if (!question) {
    showQuestionError(true);
    questionBox.focus();
    return;
  }
  showQuestionError(false);

  askButton.disabled = true; // stop double-clicks while waiting
  result.replaceChildren(element("p", "govuk-body", "Finding an answer…"));

  try {
    const response = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: question }),
    });
    const data = await response.json();
    if (response.ok) {
            showAnswer(data, question);
    } else {
      showProblem(data.detail || "Something went wrong. Please try again.");
    }
  } catch {
    showProblem("Could not reach the server. Check your connection and try again.");
  } finally {
    askButton.disabled = false;
  }
});

// ---------- END OF NEW PART ----------

loadDocument();
//showSuggestions(data.suggested_questions || []);