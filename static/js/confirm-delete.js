// Запитати підтвердження перед видаленням рядка у власному вікні сайту.
const dialog = document.getElementById("delete-dialog");
const rowText = document.getElementById("delete-row");
let pendingForm = null;

document.querySelectorAll(".js-delete").forEach((form) => {
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    pendingForm = form;
    rowText.textContent = form.dataset.row;
    dialog.showModal();
  });
});

document.getElementById("delete-no").addEventListener("click", () => dialog.close());
document.getElementById("delete-yes").addEventListener("click", () => {
  // submit() надсилає форму без повторної події submit, тому вікно не відкриється вдруге.
  pendingForm.submit();
});
