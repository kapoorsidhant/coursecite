// Find elements on the page by their id.
const form = document.getElementById("upload-form");
const fileInput = document.getElementById("file");
const fileGroup = document.getElementById("file-group");
const fileError = document.getElementById("file-error");
const fileErrorText = document.getElementById("file-error-text");
const uploadButton = document.getElementById("upload-button");
const result = document.getElementById("upload-result");

const MAX_BYTES = 2 * 1024 * 1024; // 2 MB, same limit as the server

// Helper: create a page element with a CSS class and some text.
function element(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text) el.textContent = text;
  return el;
}

// Show an error next to the file picker, or hide it (message = null).
function showFileError(message) {
  const show = message !== null;
  fileErrorText.textContent = message || "";
  fileError.style.display = show ? "block" : "none";
  fileGroup.classList.toggle("govuk-form-group--error", show);
  fileInput.classList.toggle("govuk-file-upload--error", show);
  fileInput.setAttribute("aria-describedby", show ? "file-hint file-error" : "file-hint");
  if (show) fileInput.focus();
}

// Show a green success panel with a link to the ask page.
function showSuccess(data) {
  const panel = element("div", "govuk-panel govuk-panel--confirmation");
  panel.append(
    element("h2", "govuk-panel__title", "Document uploaded"),
    element("div", "govuk-panel__body", `${data.paragraph_count} paragraphs are ready for questions.`)
  );
  const link = element("a", "govuk-link", "Go to the question page");
  link.href = "/";
  const linkParagraph = element("p", "govuk-body");
  linkParagraph.append(link);

  result.replaceChildren(panel, linkParagraph);
  panel.tabIndex = -1;
  panel.focus(); // screen-reader and keyboard users hear the result
}

form.addEventListener("submit", async (event) => {
  event.preventDefault(); // stop the browser reloading the page
  result.replaceChildren();

  // 1. Check a file was chosen, and that it isn't too big.
  const file = fileInput.files[0];
  if (!file) {
    showFileError("Select a file");
    return;
  }
  if (file.size > MAX_BYTES) {
    showFileError("The file must be smaller than 2 MB");
    return;
  }
  showFileError(null);

  // 2. Send the file to the server, the same way curl -F did.
  const formData = new FormData();
  formData.append("file", file);

  uploadButton.disabled = true;
  result.replaceChildren(element("p", "govuk-body", "Uploading…"));

  try {
    const response = await fetch("/upload", { method: "POST", body: formData });

    if (response.ok) {
      showSuccess(await response.json());
    } else if (response.status === 400) {
      const data = await response.json();
      result.replaceChildren();
      showFileError(data.detail); // e.g. "The file must be a PDF, Word (.docx) or text (.txt) file."
    } else {
      result.replaceChildren(element("p", "govuk-error-message", "The server hit an unexpected error. Please try again."));
    }
  } catch {
    result.replaceChildren(element("p", "govuk-error-message", "Could not reach the server. Check your connection and try again."));
  } finally {
    uploadButton.disabled = false;
  }
});