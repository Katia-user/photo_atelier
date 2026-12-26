// Відкрити або згорнути меню на вузькому екрані.
const menuButton = document.querySelector(".js-menu");
menuButton.addEventListener("click", () => {
  const isOpen = document.querySelector(".menu").classList.toggle("open");
  menuButton.setAttribute("aria-expanded", String(isOpen));
});
