// Renders the math that arithmatex marks up and makes `.sortable` tables
// sortable. Without JavaScript the TeX source and the tables stay readable.
// Deferred, so it runs after KaTeX and mermaid and before the theme starts.
(() => {
  const renderMath = () => {
    if (typeof katex === "undefined") {
      return;
    }
    document.querySelectorAll(".arithmatex").forEach((element) => {
      // arithmatex wraps the source in \(...\) or \[...\].
      katex.render(element.textContent.trim().slice(2, -2), element, {
        displayMode: element.tagName === "DIV",
        output: "mathml",
        throwOnError: false,
      });
    });
  };

  const sortBy = (header, index) => {
    const ascending = header.getAttribute("aria-sort") !== "ascending";
    header.parentElement.querySelectorAll("th").forEach((other) => {
      other.removeAttribute("aria-sort");
    });
    header.setAttribute("aria-sort", ascending ? "ascending" : "descending");

    const body = header.closest("table").tBodies[0];
    const text = (row) => row.cells[index].textContent.trim();
    const compare = (a, b) =>
      parseFloat(text(a)) - parseFloat(text(b)) || text(a).localeCompare(text(b));
    const rows = [...body.rows].sort(compare);
    body.append(...(ascending ? rows : rows.reverse()));
  };

  const enableSorting = () => {
    document.querySelectorAll(".sortable th").forEach((header) => {
      const button = document.createElement("button");
      button.type = "button";
      button.append(...header.childNodes);
      button.addEventListener("click", () => sortBy(header, header.cellIndex));
      header.append(button);
    });
  };

  // The theme stops setting up code annotations when mermaid cannot be loaded,
  // so without it a diagram is left as plain source.
  if (typeof mermaid === "undefined") {
    document.querySelectorAll("pre.mermaid").forEach((diagram) => {
      diagram.classList.remove("mermaid");
    });
  }

  renderMath();
  enableSorting();
})();
