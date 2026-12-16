const filtros = document.querySelector("#filtros");
document.querySelector(".filtros-btn")?.addEventListener("click", (evento) => {
  filtros.hidden = !filtros.hidden;
  evento.currentTarget.setAttribute("aria-expanded", String(!filtros.hidden));
  if (!filtros.hidden) filtros.querySelector("select").focus();
});

// Acrescenta e remove linhas repetidas (referências e aplicações).
document.querySelectorAll("[data-modelo]").forEach((botao) => {
  const destino = document.getElementById(botao.dataset.destino);
  botao.addEventListener("click", () => {
    destino.append(document.getElementById(botao.dataset.modelo).content.cloneNode(true));
    destino.lastElementChild.querySelector("select, input").focus();
  });
  destino.addEventListener("click", (evento) => {
    const remover = evento.target.closest(".remover");
    if (remover) {
      remover.closest(".linha").remove();
      botao.focus();
    }
  });
});
